"""Petit serveur HTTP de santé.

Render (et la plupart des hébergeurs) exige qu'un service Web écoute sur le
port fourni dans la variable d'environnement PORT. Le bot lui-même fonctionne
en polling et n'ouvre aucun port : ce module lui en donne un, uniquement pour
répondre 200 OK aux vérifications de l'hébergeur.

Aucune donnée n'est exposée : la page ne renvoie qu'un texte fixe.
"""
from __future__ import annotations

import asyncio
import logging
import os

from aiohttp import web

log = logging.getLogger("health")

_started_at: float = 0.0


async def _root(_request: web.Request) -> web.Response:
    return web.Response(
        text="OK - bot en ligne",
        content_type="text/plain",
        status=200,
    )


async def _health(_request: web.Request) -> web.Response:
    import time

    uptime = int(time.time() - _started_at) if _started_at else 0
    return web.json_response({"status": "ok", "uptime_seconds": uptime})


async def start_health_server() -> web.AppRunner | None:
    """Démarre le serveur de santé si PORT est défini. Sinon, ne fait rien."""
    global _started_at

    raw_port = os.getenv("PORT", "").strip()
    if not raw_port:
        log.info("PORT non défini : pas de serveur de santé (mode local/VPS).")
        return None

    try:
        port = int(raw_port)
    except ValueError:
        log.warning("PORT invalide (%r) : serveur de santé désactivé.", raw_port)
        return None

    import time

    _started_at = time.time()

    app = web.Application()
    app.router.add_get("/", _root)
    app.router.add_get("/health", _health)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    log.info("Serveur de santé à l'écoute sur 0.0.0.0:%s", port)
    return runner


async def stop_health_server(runner: web.AppRunner | None) -> None:
    if runner is not None:
        await runner.cleanup()
        log.info("Serveur de santé arrêté.")


if __name__ == "__main__":  # test manuel : python health.py
    logging.basicConfig(level=logging.INFO)
    os.environ.setdefault("PORT", "8080")
    asyncio.run(start_health_server())
    asyncio.get_event_loop().run_forever()
