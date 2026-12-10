# 🎲 Bot Telegram — Gestion de bankroll Mines & Aviator

Bot Telegram en français qui aide les joueurs de **Mines** et **Aviator** à gérer leur argent,
leur temps et leur discipline.

> ⚠️ **Ce bot ne prédit aucun résultat, ne donne aucune case gagnante et ne se connecte à aucun
> casino.** Mines et Aviator sont des jeux à résultat aléatoire généré côté serveur : aucune
> astuce ne peut garantir un gain. Ce bot est un outil de **suivi et de discipline**, pas une
> machine à gagner.

---

## Sommaire

1. [Ce que fait le bot](#1-ce-que-fait-le-bot)
2. [Structure du projet](#2-structure-du-projet)
3. [Créer le bot avec BotFather](#3-créer-le-bot-avec-botfather)
4. [Installation locale](#4-installation-locale)
5. [Configuration](#5-configuration)
6. [Lancer le bot](#6-lancer-le-bot)
7. [Déployer sur un serveur (24/7)](#7-déployer-sur-un-serveur-247)
8. [Déployer gratuitement sur Render (depuis un téléphone)](#8-déployer-gratuitement-sur-render-depuis-un-téléphone)
9. [Base de données](#9-base-de-données)
10. [Paiement Telegram Stars](#10-paiement-telegram-stars)
11. [Panneau admin](#11-panneau-admin)
12. [Tests](#12-tests)
13. [Dépannage](#13-dépannage)

---

## 1. Ce que fait le bot

### Pour l'utilisateur

| Fonction | Détail |
|---|---|
| **Inscription** | Automatique au `/start`, aucun formulaire. Menu clair à boutons. |
| **Conseils & astuces** | 7 sections : bankroll, stop-loss/stop-win, discipline, erreurs classiques, multiplicateurs & volatilité, martingale, jeu responsable. |
| **Calculateur de mise** | Bankroll + % de risque → mise par partie, stop-loss, stop-win, nombre de parties max. |
| **Journal de sessions** | Jeu, mise de départ, mise finale, nombre de parties, date. |
| **Statistiques** | Bénéfice/perte, ROI, taux de réussite, mise moyenne, plus grosse perte, meilleure session, séries, drawdown. |
| **Périodes** | Cette semaine / ce mois / tout l'historique + détail mois par mois. |
| **Graphique** | Évolution du capital cumulé en PNG (Premium). |
| **Budget mensuel** | Plafond de mises + alerte automatique au dépassement (une fois par mois). |
| **Limite de temps** | Chrono de session avec rappel de pause. |
| **Premium** | Sessions illimitées, stats avancées, historique complet. Payé en Telegram Stars. |

### Pour l'admin

- Nombre d'utilisateurs, nouveaux sur 7 jours, abonnés actifs, sessions, Stars encaissées
- Liste paginée des utilisateurs et des abonnés
- Prolonger un accès (+7 / +30 / +90 jours) ou le retirer
- **Modifier les textes du bot sans coder** (bienvenue, argumentaire Premium, alerte budget, rappel de pause, aide)
- Annonce de masse à tous les utilisateurs

### Limites de la version gratuite

- **10 sessions** enregistrées (configurable via `FREE_SESSION_LIMIT`)
- Statistiques de base, calculateur et conseils **inclus**
- Stats avancées, graphique et historique complet réservés au Premium

---

## 2. Structure du projet

```
casino-bankroll-bot/
├── bot.py                  # Point d'entrée
├── config.py               # Configuration (.env)
├── db.py                   # Base SQLite + calculs statistiques
├── content.py              # Textes pédagogiques + textes éditables
├── keyboards.py            # Claviers inline
├── states.py               # États FSM
├── helpers.py              # Fonctions partagées
├── utils.py                # Parsing et formatage
├── health.py               # Serveur HTTP de santé (requis par Render)
├── handlers/
│   ├── start.py            # /start, menu, aide
│   ├── advice.py           # Conseils
│   ├── calc.py             # Calculateur
│   ├── journal.py          # Journal de sessions
│   ├── stats.py            # Statistiques + graphique
│   ├── budget.py           # Budget mensuel
│   ├── timer.py            # Limite de temps
│   ├── settings.py         # Réglages
│   ├── premium.py          # Telegram Stars
│   └── admin.py            # Panneau admin
├── tests/test_all.py       # 160 tests automatisés
├── requirements.txt
├── .env.example
├── render.yaml             # Blueprint Render
├── Dockerfile
├── docker-compose.yml
├── casino-bot.service      # Service systemd
└── README.md / GUIDE.md / INSTALLATION_MOBILE.md
```

---

## 3. Créer le bot avec BotFather

1. Ouvre Telegram et cherche **@BotFather** (compte officiel, avec le badge bleu).
2. Envoie `/newbot`.
3. **Nom du bot** (affiché) : par exemple `Mon Bankroll Manager`.
4. **Username** : doit finir par `bot`, par exemple `monbankroll_bot`.
5. BotFather te renvoie un **token** de la forme :
   ```
   VOTRE_TOKEN_ICI
   ```
   ⚠️ **Garde-le secret.** Quiconque l'a contrôle ton bot.

### Réglages recommandés dans BotFather

| Commande | Usage |
|---|---|
| `/setdescription` | Description affichée avant `/start` |
| `/setabouttext` | Texte du profil |
| `/setuserpic` | Logo du bot |
| `/setcommands` | Liste des commandes (le bot les envoie déjà automatiquement au démarrage) |

**Description suggérée :**
```
Gestion de bankroll pour Mines & Aviator : calculateur de mise, journal de sessions,
statistiques réelles, budget et rappels. Aucune prédiction, aucun gain garanti. 18+.
```

### Activer les paiements en Stars

Les paiements en **Telegram Stars** ne nécessitent **aucun compte marchand** ni token de
paiement : il suffit que le bot soit créé et que la devise soit `XTR`. C'est déjà configuré
dans le code.

> Pour encaisser réellement les Stars, ton bot doit être ton bot personnel. Les Stars sont
> créditées sur le compte Telegram du propriétaire du bot (toi), retirables via Fragment
> selon les règles en vigueur de Telegram.

---

## 4. Installation locale

### Prérequis

- **Python 3.10+** (3.11 recommandé)
- `pip`

### Étapes

```bash
# 1. Décompresser l'archive
unzip casino-bankroll-bot.zip
cd casino-bankroll-bot

# 2. Environnement virtuel (recommandé)
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate

# 3. Dépendances
pip install -r requirements.txt

# 4. Configuration
cp .env.example .env
nano .env                       # colle ton BOT_TOKEN et ton ADMIN_IDS
```

---

## 5. Configuration

Toutes les options sont dans `.env` :

| Variable | Obligatoire | Défaut | Description |
|---|---|---|---|
| `BOT_TOKEN` | ✅ | — | Token de BotFather |
| `ADMIN_IDS` | ✅ | — | Ton ID Telegram (ou plusieurs, séparés par des virgules) |
| `DB_PATH` | — | `data/bot.db` | Chemin de la base SQLite |
| `FREE_SESSION_LIMIT` | — | `10` | Sessions offertes en gratuit |
| `PREMIUM_7D_STARS` | — | `100` | Prix 7 jours en Stars |
| `PREMIUM_30D_STARS` | — | `300` | Prix 30 jours en Stars |
| `DEFAULT_SESSION_LIMIT_MIN` | — | `60` | Durée par défaut du chrono |
| `CURRENCY` | — | `€` | Symbole monétaire affiché |
| `TZ_NAME` | — | `Africa/Lome` | Fuseau pour les récapitulatifs |

### Trouver ton ID Telegram

Lance le bot, puis envoie `/id`. Le bot te répond avec ton identifiant. Copie-le dans
`ADMIN_IDS`, redémarre, et `/admin` apparaît dans le menu.

---

## 6. Lancer le bot

```bash
python bot.py
```

Tu dois voir :

```
HH:MM:SS | INFO | bot | Base de données prête : .../data/bot.db
HH:MM:SS | INFO | bot | Connecté en tant que @monbankroll_bot (id 123456789)
HH:MM:SS | INFO | bot | Bot démarré. Ctrl+C pour arrêter.
```

Ouvre Telegram, cherche ton bot, envoie `/start`. 🎉

---

## 7. Déployer sur un serveur (24/7)

### Option A — VPS Linux avec systemd (recommandé)

```bash
# Sur le serveur (Ubuntu/Debian)
sudo apt update && sudo apt install -y python3 python3-venv python3-pip

# Créer un utilisateur dédié (bonne pratique)
sudo useradd -m -s /bin/bash botuser
sudo su - botuser

# Copier le projet puis :
cd ~/casino-bankroll-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env
```

Installer le service :

```bash
sudo cp casino-bot.service /etc/systemd/system/
sudo nano /etc/systemd/system/casino-bot.service   # ajuste User= et WorkingDirectory=
sudo systemctl daemon-reload
sudo systemctl enable --now casino-bot
```

Commandes utiles :

```bash
sudo systemctl status casino-bot     # état
sudo journalctl -u casino-bot -f     # logs en direct
sudo systemctl restart casino-bot    # redémarrer
```

### Option B — Docker

```bash
cp .env.example .env && nano .env
docker compose up -d --build
docker compose logs -f
```

Le volume `./data` est monté pour que la base survive aux redémarrages.

### Option C — Hébergement gratuit / PaaS

Le bot fonctionne sur toute plateforme supportant Python et un processus long :
Railway, Render, Fly.io, un Raspberry Pi, etc.
Il faut **un disque persistant** pour `data/bot.db`, sinon les données sont perdues à
chaque redéploiement.

> ⚠️ **Ne pas utiliser de service serverless** (Vercel, Netlify, Cloudflare Workers) :
> le bot a besoin d'un processus qui tourne en continu.

---

## 8. Déployer gratuitement sur Render (depuis un téléphone)

Guide complet, écrit pour quelqu'un **sans ordinateur** : voir
**[`INSTALLATION_MOBILE.md`](INSTALLATION_MOBILE.md)**.

Résumé des étapes :

1. Décompresser le zip sur le téléphone
2. Créer le bot avec @BotFather → récupérer le token
3. GitHub → **New repository** (Public) → **Add file → Upload files**
4. Render → **New + → Web Service** → connecter le dépôt
5. **Environment Variables** : `BOT_TOKEN` et `ADMIN_IDS`
6. **Deploy** → attendre `Bot démarré` dans les logs
7. Telegram → `/start` sur le bot

### Pourquoi `health.py` existe

Render exige qu'un service Web écoute sur le port fourni dans `PORT`. Le bot
fonctionne en *polling* et n'ouvre aucun port : `health.py` démarre un mini
serveur HTTP qui répond `200 OK` sur `/` et `/health`. Il ne s'active que si
`PORT` est défini, donc il ne gêne pas un déploiement VPS ou Docker.

### ⚠️ Limite du plan gratuit Render

Le disque est **éphémère** : `data/bot.db` est effacé à chaque redéploiement,
redémarrage, ou après 15 min d'inactivité (mise en veille). Le bot fonctionne,
mais les données ne sont pas fiables sur la durée.

Pour un usage réel, ajoute un **disque persistant** (Render → *Disks*, ~7 $/mois),
monte-le sur `/data` et mets `DB_PATH=/data/bot.db`.

---

## 9. Base de données

SQLite, créée automatiquement au premier lancement. Aucune installation de serveur SQL.

### Tables

| Table | Rôle |
|---|---|
| `users` | Profil, réglages, budget, échéance Premium |
| `sessions` | Sessions de jeu enregistrées |
| `payments` | Paiements Stars (anti-doublon sur `charge_id`) |
| `texts` | Textes modifiés par l'admin |
| `events` | Journal d'audit (inscriptions, paiements, alertes) |

### Sauvegarde

```bash
# Sauvegarde à chaud (SQLite WAL)
sqlite3 data/bot.db ".backup 'backup-$(date +%F).db'"
```

Automatise-la avec un cron quotidien :

```cron
0 4 * * * sqlite3 /home/botuser/casino-bankroll-bot/data/bot.db ".backup '/home/botuser/backups/bot-$(date +\%F).db'"
```

### Inspecter les données

```bash
sqlite3 data/bot.db "SELECT user_id, first_name, premium_until FROM users;"
sqlite3 data/bot.db "SELECT COUNT(*) FROM sessions;"
```

---

## 10. Paiement Telegram Stars

### Comment ça marche

1. L'utilisateur clique sur une offre → le bot envoie une facture `currency="XTR"`.
2. Telegram affiche la fenêtre de paiement en Stars.
3. `pre_checkout_query` valide la commande.
4. `successful_payment` crédite l'abonnement **immédiatement**.
5. Le `charge_id` est enregistré : un même paiement ne peut pas créditer deux fois.
6. Si Telegram rembourse, `refunded_payment` retire l'accès automatiquement.

### Modifier les prix

Dans `.env` :

```env
PREMIUM_7D_STARS=100
PREMIUM_30D_STARS=300
```

Redémarre le bot. Les boutons se mettent à jour automatiquement.

### Tester sans payer

Utilise le panneau admin : `/admin` → **Prolonger un accès** → ton ID → `+7 j`.
Tu verras immédiatement l'interface Premium.

> Les paiements de test réels ne sont pas disponibles pour les bots : le premier vrai
> paiement sera fait par un utilisateur. Vérifie que ton bot est bien le tien.

---

## 11. Panneau admin

Accessible via `/admin` (ou le bouton dans le menu) pour les IDs listés dans `ADMIN_IDS`.

| Section | Actions |
|---|---|
| 📊 Statistiques | Utilisateurs, nouveaux 7 j, abonnés, sessions, Stars |
| 👥 Utilisateurs | Liste paginée avec statut Premium |
| ⭐ Abonnés actifs | Liste avec échéances |
| 🎁 Prolonger | +7 / +30 / +90 jours |
| 🚫 Retirer | Retrait immédiat de l'accès |
| ✏️ Textes | Modifier les 5 textes clés sans coder |
| 📢 Annonce | Diffusion à tous les utilisateurs |

### Variables disponibles dans les textes

| Texte | Variables |
|---|---|
| `welcome` | `{name}` |
| `premium_pitch` | `{free}` |
| `budget_alert` | `{budget}`, `{staked}`, `{pct}` |
| `session_reminder` | `{minutes}` |

Le HTML Telegram est accepté : `<b>`, `<i>`, `<code>`, `<blockquote>`.

---

## 12. Tests

```bash
python tests/test_all.py
```

**160 tests** couvrent :

- Parsing des nombres (`10,5`, `1 000`, `1.234,56`, `2k`, rejets)
- Parsing des dates (`aujourd'hui`, `hier`, `05/12`, ISO, dates invalides)
- Formatage monétaire et barres de progression
- Calculateur (mise, stop-loss, stop-win, cas limites)
- Statistiques (ROI, taux de réussite, drawdown, séries, répartition par jeu et par mois)
- Base de données (CRUD, Premium, cumul de jours, anti-doublon de paiement, textes)
- Câblage du bot (10 routers, 27 handlers message, 42 handlers callback)
- Génération du graphique PNG
- Scénario de bout en bout (limite gratuite → Premium)

Sortie attendue :

```
════════════════════════════════════════════════════════
  RÉSULTAT : 160 réussis · 0 échoués
════════════════════════════════════════════════════════
```

---

## 13. Dépannage

| Problème | Cause | Solution |
|---|---|---|
| `BOT_TOKEN manquant ou invalide` | `.env` absent ou token mal copié | Vérifie `.env`, pas d'espace autour du `=` |
| `Impossible de contacter Telegram` | Token révoqué ou pas d'internet | Régénère le token via `/revoke` dans BotFather |
| `/admin` ne répond pas | Ton ID n'est pas dans `ADMIN_IDS` | Envoie `/id`, copie l'ID, redémarre |
| Le bot ne répond pas du tout | Un autre processus utilise le même token | Un seul bot = un seul processus (polling) |
| `Conflict: terminated by other getUpdates` | Deux instances tournent | `pkill -f bot.py` puis relance |
| Le graphique ne s'affiche pas | `matplotlib` absent | `pip install matplotlib` |
| Les données disparaissent | Base non persistante (PaaS) | Monte un volume sur `data/` |
| Les Stars ne s'affichent pas | Bot non officiel / devise incorrecte | Vérifie `currency="XTR"` et que le bot est le tien |

### Logs

```bash
# systemd
sudo journalctl -u casino-bot -n 100 --no-pager

# Docker
docker compose logs --tail=100
```

---

## Avertissement

Ce bot est un **outil de suivi et de discipline**. Il ne prédit aucun résultat, ne donne
aucune case gagnante et ne se connecte à aucun compte de casino. Mines et Aviator sont des
jeux à résultat aléatoire généré côté serveur : **aucune stratégie ne peut garantir un gain**,
et l'espérance mathématique y est négative sur le long terme.

Si tu proposes ce bot à d'autres personnes, affiche clairement la mention **18+**, ne promets
jamais de gains, et vérifie la réglementation sur la promotion des jeux d'argent dans ton pays.

**Jouer comporte des risques : endettement, isolement, dépendance.**
