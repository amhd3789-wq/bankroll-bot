"""Couche base de données (SQLite via aiosqlite) + calculs statistiques."""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone
from typing import Any, Iterable

import aiosqlite

from config import DB_PATH

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS users (
    user_id        INTEGER PRIMARY KEY,
    username       TEXT,
    first_name     TEXT,
    created_at     TEXT NOT NULL,
    last_seen      TEXT,
    premium_until  TEXT,
    is_blocked     INTEGER NOT NULL DEFAULT 0,
    bankroll       REAL,
    risk_pct       REAL NOT NULL DEFAULT 2.0,
    monthly_budget REAL,
    session_limit  INTEGER NOT NULL DEFAULT 60,
    budget_alert_month TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    game        TEXT NOT NULL,
    start_stake REAL NOT NULL,
    end_stake   REAL NOT NULL,
    rounds      INTEGER NOT NULL DEFAULT 0,
    played_at   TEXT NOT NULL,
    note        TEXT,
    created_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_user_date ON sessions(user_id, played_at);

CREATE TABLE IF NOT EXISTS payments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    charge_id  TEXT UNIQUE NOT NULL,
    stars      INTEGER NOT NULL,
    days       INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS texts (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    kind       TEXT NOT NULL,
    detail     TEXT,
    created_at TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def today_iso() -> str:
    return date.today().isoformat()


class Database:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    # ── Cycle de vie ──────────────────────────────────────────────
    async def connect(self) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(SCHEMA)
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Base non connectée : appelle await db.connect()")
        return self._conn

    async def _fetchone(self, sql: str, params: Iterable = ()) -> aiosqlite.Row | None:
        async with self.conn.execute(sql, tuple(params)) as cur:
            return await cur.fetchone()

    async def _fetchall(self, sql: str, params: Iterable = ()) -> list[aiosqlite.Row]:
        async with self.conn.execute(sql, tuple(params)) as cur:
            return list(await cur.fetchall())

    async def _exec(self, sql: str, params: Iterable = ()) -> int:
        cur = await self.conn.execute(sql, tuple(params))
        await self.conn.commit()
        return cur.lastrowid or 0

    # ── Utilisateurs ──────────────────────────────────────────────
    async def get_user(self, user_id: int) -> aiosqlite.Row | None:
        return await self._fetchone("SELECT * FROM users WHERE user_id = ?", (user_id,))

    async def ensure_user(self, user_id: int, username: str | None, first_name: str | None) -> tuple[aiosqlite.Row, bool]:
        """Crée l'utilisateur s'il n'existe pas. Retourne (row, created)."""
        row = await self.get_user(user_id)
        created = False
        if row is None:
            await self._exec(
                "INSERT INTO users (user_id, username, first_name, created_at, last_seen) VALUES (?,?,?,?,?)",
                (user_id, username, first_name, now_iso(), now_iso()),
            )
            created = True
            row = await self.get_user(user_id)
        else:
            await self._exec(
                "UPDATE users SET username = ?, first_name = ?, last_seen = ? WHERE user_id = ?",
                (username, first_name, now_iso(), user_id),
            )
            row = await self.get_user(user_id)
        assert row is not None
        return row, created

    async def update_user(self, uid: int, **fields: Any) -> None:
        """Met à jour les champs autorisés. `user_id` n'est jamais modifiable."""
        allowed = {
            "bankroll", "risk_pct", "monthly_budget", "session_limit",
            "premium_until", "is_blocked", "budget_alert_month", "username", "first_name",
        }
        clean = {k: v for k, v in fields.items() if k in allowed}
        if not clean:
            return
        sets = ", ".join(f"{k} = ?" for k in clean)
        await self._exec(f"UPDATE users SET {sets} WHERE user_id = ?", (*clean.values(), uid))

    async def all_user_ids(self) -> list[int]:
        rows = await self._fetchall("SELECT user_id FROM users WHERE is_blocked = 0")
        return [r["user_id"] for r in rows]

    # ── Premium ───────────────────────────────────────────────────
    @staticmethod
    def is_premium(row: aiosqlite.Row | None) -> bool:
        if row is None:
            return False
        until = row["premium_until"]
        if not until:
            return False
        try:
            return datetime.fromisoformat(until) > datetime.now(timezone.utc)
        except ValueError:
            return False

    async def grant_premium(self, user_id: int, days: int) -> datetime:
        """Prolonge l'abonnement (cumul si encore actif). Retourne la nouvelle échéance."""
        row = await self.get_user(user_id)
        base = datetime.now(timezone.utc)
        if row and row["premium_until"]:
            try:
                current = datetime.fromisoformat(row["premium_until"])
                if current > base:
                    base = current
            except ValueError:
                pass
        new_until = base + timedelta(days=days)
        await self.update_user(user_id, premium_until=new_until.isoformat(timespec="seconds"))
        return new_until

    async def revoke_premium(self, user_id: int) -> None:
        await self.update_user(user_id, premium_until=None)

    async def active_subscribers(self) -> list[aiosqlite.Row]:
        rows = await self._fetchall(
            "SELECT * FROM users WHERE premium_until IS NOT NULL AND premium_until > ? ORDER BY premium_until",
            (now_iso(),),
        )
        return rows

    # ── Paiements ─────────────────────────────────────────────────
    async def record_payment(self, user_id: int, charge_id: str, stars: int, days: int) -> bool:
        """Enregistre un paiement. False si le charge_id existe déjà (anti-doublon)."""
        try:
            await self._exec(
                "INSERT INTO payments (user_id, charge_id, stars, days, created_at) VALUES (?,?,?,?,?)",
                (user_id, charge_id, stars, days, now_iso()),
            )
            return True
        except aiosqlite.IntegrityError:
            return False

    async def payment_exists(self, charge_id: str) -> bool:
        return await self._fetchone("SELECT 1 FROM payments WHERE charge_id = ?", (charge_id,)) is not None

    async def total_stars(self) -> int:
        row = await self._fetchone("SELECT COALESCE(SUM(stars),0) AS s FROM payments")
        return int(row["s"]) if row else 0

    # ── Sessions de jeu ───────────────────────────────────────────
    async def add_session(
        self, user_id: int, game: str, start_stake: float, end_stake: float,
        rounds: int, played_at: str, note: str | None = None,
    ) -> int:
        return await self._exec(
            "INSERT INTO sessions (user_id, game, start_stake, end_stake, rounds, played_at, note, created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (user_id, game, start_stake, end_stake, rounds, played_at, note, now_iso()),
        )

    async def count_sessions(self, user_id: int) -> int:
        row = await self._fetchone("SELECT COUNT(*) AS c FROM sessions WHERE user_id = ?", (user_id,))
        return int(row["c"]) if row else 0

    async def get_sessions(self, user_id: int, limit: int | None = None, offset: int = 0) -> list[aiosqlite.Row]:
        sql = "SELECT * FROM sessions WHERE user_id = ? ORDER BY played_at DESC, id DESC"
        params: list[Any] = [user_id]
        if limit is not None:
            sql += " LIMIT ? OFFSET ?"
            params += [limit, offset]
        return await self._fetchall(sql, params)

    async def sessions_between(self, user_id: int, start: date, end: date) -> list[aiosqlite.Row]:
        return await self._fetchall(
            "SELECT * FROM sessions WHERE user_id = ? AND played_at >= ? AND played_at <= ?"
            " ORDER BY played_at ASC, id ASC",
            (user_id, start.isoformat(), end.isoformat()),
        )

    async def delete_session(self, user_id: int, session_id: int) -> bool:
        row = await self._fetchone(
            "SELECT 1 FROM sessions WHERE id = ? AND user_id = ?", (session_id, user_id)
        )
        if row is None:
            return False
        await self._exec("DELETE FROM sessions WHERE id = ? AND user_id = ?", (session_id, user_id))
        return True

    async def last_session(self, user_id: int) -> aiosqlite.Row | None:
        return await self._fetchone(
            "SELECT * FROM sessions WHERE user_id = ? ORDER BY played_at DESC, id DESC LIMIT 1", (user_id,)
        )

    # ── Textes éditables ──────────────────────────────────────────
    async def get_text(self, key: str, default: str = "") -> str:
        row = await self._fetchone("SELECT value FROM texts WHERE key = ?", (key,))
        return row["value"] if row else default

    async def set_text(self, key: str, value: str) -> None:
        await self._exec(
            "INSERT INTO texts (key, value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    async def all_texts(self) -> dict[str, str]:
        rows = await self._fetchall("SELECT key, value FROM texts")
        return {r["key"]: r["value"] for r in rows}

    # ── Journal d'événements ──────────────────────────────────────
    async def log_event(self, kind: str, user_id: int | None = None, detail: str | None = None) -> None:
        await self._exec(
            "INSERT INTO events (user_id, kind, detail, created_at) VALUES (?,?,?,?)",
            (user_id, kind, detail, now_iso()),
        )

    # ── Statistiques globales (admin) ─────────────────────────────
    async def global_stats(self) -> dict[str, Any]:
        total = await self._fetchone("SELECT COUNT(*) AS c FROM users")
        blocked = await self._fetchone("SELECT COUNT(*) AS c FROM users WHERE is_blocked = 1")
        new_week = await self._fetchone(
            "SELECT COUNT(*) AS c FROM users WHERE created_at >= ?",
            ((datetime.now(timezone.utc) - timedelta(days=7)).isoformat(timespec="seconds"),),
        )
        sessions = await self._fetchone("SELECT COUNT(*) AS c FROM sessions")
        return {
            "users": int(total["c"]) if total else 0,
            "blocked": int(blocked["c"]) if blocked else 0,
            "new_week": int(new_week["c"]) if new_week else 0,
            "sessions": int(sessions["c"]) if sessions else 0,
            "subscribers": len(await self.active_subscribers()),
            "stars": await self.total_stars(),
        }


# ── Calculs statistiques (fonctions pures, testables) ─────────────


def session_delta(row: Any) -> float:
    """Gain/perte net d'une session."""
    return round(float(row["end_stake"]) - float(row["start_stake"]), 2)


def compute_stats(rows: list[Any]) -> dict[str, Any]:
    """Calcule les statistiques d'une liste de sessions."""
    n = len(rows)
    if n == 0:
        return {
            "count": 0, "net": 0.0, "staked": 0.0, "roi": None, "win_rate": None,
            "avg_stake": None, "avg_rounds": None, "best": None, "worst": None,
            "wins": 0, "losses": 0, "breakeven": 0, "rounds": 0,
            "max_drawdown": 0.0, "streak_win": 0, "streak_loss": 0,
            "current_streak": 0, "equity": [], "avg_delta": None,
        }

    deltas = [session_delta(r) for r in rows]
    staked = sum(float(r["start_stake"]) for r in rows)
    net = round(sum(deltas), 2)
    wins = sum(1 for d in deltas if d > 0)
    losses = sum(1 for d in deltas if d < 0)
    breakeven = n - wins - losses
    rounds = sum(int(r["rounds"] or 0) for r in rows)

    # Courbe d'équité (capital cumulé à partir de 0)
    equity, running = [], 0.0
    for d in deltas:
        running = round(running + d, 2)
        equity.append(running)

    # Drawdown maximal
    peak, max_dd = 0.0, 0.0
    for value in equity:
        peak = max(peak, value)
        max_dd = max(max_dd, peak - value)

    # Séries
    best_streak = cur_win = cur_loss = 0
    for d in deltas:
        if d > 0:
            cur_win += 1
            cur_loss = 0
        elif d < 0:
            cur_loss += 1
            cur_win = 0
        else:
            cur_win = cur_loss = 0
        best_streak = max(best_streak, cur_win)
    worst_streak = 0
    cur_win = cur_loss = 0
    for d in deltas:
        if d < 0:
            cur_loss += 1
            cur_win = 0
        elif d > 0:
            cur_win += 1
            cur_loss = 0
        else:
            cur_win = cur_loss = 0
        worst_streak = max(worst_streak, cur_loss)

    # Série en cours
    current = 0
    for d in reversed(deltas):
        if d > 0 and current >= 0:
            current += 1
        elif d < 0 and current <= 0:
            current -= 1
        else:
            break

    return {
        "count": n,
        "net": net,
        "staked": round(staked, 2),
        "roi": round(net / staked * 100, 2) if staked > 0 else None,
        "win_rate": round(wins / n * 100, 2),
        "avg_stake": round(staked / n, 2),
        "avg_rounds": round(rounds / n, 1) if n else None,
        "best": max(deltas),
        "worst": min(deltas),
        "wins": wins,
        "losses": losses,
        "breakeven": breakeven,
        "rounds": rounds,
        "max_drawdown": round(max_dd, 2),
        "streak_win": best_streak,
        "streak_loss": worst_streak,
        "current_streak": current,
        "equity": equity,
        "avg_delta": round(net / n, 2),
    }


def group_by_game(rows: list[Any]) -> dict[str, dict[str, Any]]:
    buckets: dict[str, list[Any]] = {}
    for r in rows:
        buckets.setdefault(r["game"], []).append(r)
    return {game: compute_stats(items) for game, items in buckets.items()}


def monthly_breakdown(rows: list[Any]) -> list[tuple[str, dict[str, Any]]]:
    buckets: dict[str, list[Any]] = {}
    for r in rows:
        key = str(r["played_at"])[:7]  # YYYY-MM
        buckets.setdefault(key, []).append(r)
    return [(k, compute_stats(v)) for k, v in sorted(buckets.items(), reverse=True)]


def weekly_breakdown(rows: list[Any]) -> list[tuple[str, dict[str, Any]]]:
    buckets: dict[str, list[Any]] = {}
    for r in rows:
        try:
            d = date.fromisoformat(str(r["played_at"])[:10])
        except ValueError:
            continue
        iso = d.isocalendar()
        key = f"{iso[0]}-S{iso[1]:02d}"
        buckets.setdefault(key, []).append(r)
    return [(k, compute_stats(v)) for k, v in sorted(buckets.items(), reverse=True)]


def month_bounds(ref: date | None = None) -> tuple[date, date]:
    ref = ref or date.today()
    start = ref.replace(day=1)
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1) - timedelta(days=1)
    else:
        end = start.replace(month=start.month + 1) - timedelta(days=1)
    return start, end


def week_bounds(ref: date | None = None) -> tuple[date, date]:
    ref = ref or date.today()
    start = ref - timedelta(days=ref.weekday())
    return start, start + timedelta(days=6)


def month_staked(rows: list[Any]) -> float:
    return round(sum(float(r["start_stake"]) for r in rows), 2)


def month_net(rows: list[Any]) -> float:
    return round(sum(session_delta(r) for r in rows), 2)


db = Database()
