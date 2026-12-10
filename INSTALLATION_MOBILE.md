# 📱 Installation depuis ton téléphone — guide pas à pas

Tout se fait **dans le navigateur de ton téléphone**. Pas d'ordinateur, pas de terminal, pas de ligne de commande.

**Temps total : 20 à 30 minutes.** Prends ton temps, tu ne peux rien casser.

---

## Ce dont tu as besoin

- Ton téléphone, avec **Telegram** installé
- Un **compte GitHub** (gratuit) → [github.com](https://github.com)
- Un **compte Render** (gratuit) → [render.com](https://render.com)
- Le fichier **`bankroll_mines_av_237_bot.zip`** que je t'ai livré
- Une application pour décompresser un zip sur ton téléphone (voir étape 1)

---

## Étape 1 — Décompresser le zip sur ton téléphone

Le zip contient un dossier avec tous les fichiers du bot. GitHub a besoin des fichiers **séparés**, pas du zip.

**Sur Android :** ouvre l'application **Fichiers** (ou Files by Google) → trouve le zip dans *Téléchargements* → appuie dessus → **Extraire**. Un dossier `casino-bankroll-bot` apparaît.

**Sur iPhone :** ouvre l'application **Fichiers** → *Téléchargements* → appuie sur le zip → il se décompresse tout seul dans un dossier du même nom.

> 💡 Si ton téléphone refuse, installe **ZArchiver** (Android) ou **iZip** (iPhone) depuis le store. C'est gratuit.

Ouvre le dossier : tu dois voir `bot.py`, `requirements.txt`, `README.md`, un dossier `handlers`, etc.

---

## Étape 2 — Créer le bot avec @BotFather

1. Dans Telegram, cherche **@BotFather** (le compte avec la coche bleue ✔️)
2. Appuie sur **Démarrer**
3. Envoie : `/newbot`
4. Il demande un **nom** → tape par exemple : `Bankroll Mines Aviator`
5. Il demande un **nom d'utilisateur** → il doit finir par `bot` et être unique.
   Essaie : `bankroll_mines_av_237_bot`
   *(s'il est pris, ajoute des chiffres : `bankroll_mines_av_237_bot2`)*
6. BotFather répond avec un message contenant :

```
Use this token to access the HTTP API:
VOTRE_TOKEN_ICI
```

**🔑 Ce token est le mot de passe de ton bot.** Ne le montre à personne, ne le colle nulle part sauf dans Render (étape 5). Si tu le perds ou s'il fuite : `/revoke` dans BotFather → il t'en donne un nouveau.

**Copie-le** (appui long → Copier). Garde-le dans une note pendant 10 minutes.

---

## Étape 3 — Mettre le code sur GitHub

### 3.1 Créer le dépôt

1. Dans le navigateur de ton téléphone, va sur **[github.com](https://github.com)** et connecte-toi
2. Appuie sur le **`+`** en haut à droite → **New repository**
3. **Repository name** : `bankroll-bot`
4. Coche **Public** *(obligatoire pour le plan gratuit Render)*
5. **Ne coche rien d'autre** (pas de README, pas de .gitignore — on a déjà les nôtres)
6. Appuie sur **Create repository**

### 3.2 Envoyer les fichiers

Tu arrives sur une page avec des instructions. **Ignore-les.** Cherche le lien :

> **uploading an existing file**

*(sur mobile, il est parfois plus bas — fais défiler)*

1. Appuie dessus
2. Appuie sur **choose your files**
3. Le sélecteur de fichiers s'ouvre → navigue jusqu'au dossier décompressé de l'étape 1
4. **Sélectionne tous les fichiers** (appui long → Tout sélectionner, ou coche un par un) :
   - `bot.py`
   - `config.py`
   - `content.py`
   - `db.py`
   - `health.py`
   - `helpers.py`
   - `keyboards.py`
   - `states.py`
   - `utils.py`
   - `requirements.txt`
   - `render.yaml`
   - `README.md`
   - `GUIDE.md`
   - `INSTALLATION_MOBILE.md`
   - `.env.example`
   - `.gitignore`
   - `Dockerfile`
   - `docker-compose.yml`
   - `casino-bot.service`

5. **⚠️ Le dossier `handlers` ne peut pas être envoyé en même temps.** Envoie-le séparément :
   - Fais défiler la page d'upload jusqu'à **« or drag files here »**
   - Sur mobile, appuie sur **choose your files** → entre dans le dossier `handlers` → sélectionne les 12 fichiers (`__init__.py`, `admin.py`, `advice.py`, `budget.py`, `calc.py`, `journal.py`, `premium.py`, `settings.py`, `start.py`, `stats.py`, `timer.py`)
   - **Problème :** GitHub va les mettre à la racine, pas dans un dossier `handlers`.

**La solution simple :** GitHub permet de créer un dossier en tapant son nom dans le champ du nom de fichier.

1. Sur la page d'upload, appuie sur **« or drag files here »** → choisis **un** fichier de `handlers`, par exemple `start.py`
2. Dans le champ du nom, **remplace** `start.py` par : `handlers/start.py`
3. Répète pour chaque fichier de `handlers` en préfixant toujours par `handlers/`

> 💡 **Plus rapide :** sur la page du dépôt, appuie sur **Add file → Create new file**. Dans le champ du nom, tape `handlers/start.py` — GitHub crée le dossier automatiquement. Colle le contenu du fichier, puis **Commit changes**. Répète pour les 12 fichiers.
>
> C'est fastidieux mais infaillible. Compte 10 minutes.

4. Quand tout est envoyé, appuie sur le bouton vert **Commit changes**

### 3.3 Vérifier

Sur la page d'accueil de ton dépôt, tu dois voir :

```
📁 handlers
📄 bot.py
📄 requirements.txt
📄 render.yaml
...
```

Si `handlers` est là et contient 12 fichiers → **c'est bon, passe à l'étape 4.**

---

## Étape 4 — Déployer sur Render

1. Va sur **[render.com](https://render.com)** → **Get Started** → connecte-toi **avec GitHub** (bouton « GitHub »)
2. Autorise Render à voir tes dépôts (tu peux limiter à `bankroll-bot` uniquement)
3. Sur le tableau de bord, appuie sur **New +** → **Web Service**
4. Choisis ton dépôt **`bankroll-bot`** → **Connect**
5. Remplis le formulaire :

| Champ | Valeur |
|---|---|
| **Name** | `bankroll-mines-av-237-bot` |
| **Region** | la plus proche de toi (ex. *Frankfurt*) |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python bot.py` |
| **Instance Type** | **Free** |

6. **Ne clique pas encore sur Deploy.** Descends jusqu'à **Environment Variables**.

---

## Étape 5 — Mettre le token dans les variables d'environnement

C'est ici que ton token va, et **nulle part ailleurs**.

Appuie sur **+ Add Environment Variable** et crée ces deux variables :

| Key | Value |
|---|---|
| `BOT_TOKEN` | *(colle ici le token de l'étape 2)* |
| `ADMIN_IDS` | *(ton ID Telegram — voir ci-dessous)* |

### Trouver ton ID Telegram

1. Dans Telegram, cherche **@userinfobot**
2. Appuie sur **Démarrer**
3. Il répond : `Id: 123456789`
4. Copie ce nombre → c'est ta valeur `ADMIN_IDS`

> Sans cette variable, le panneau `/admin` te sera inaccessible.

### Variables optionnelles (tu peux les ajouter plus tard)

| Key | Value | Rôle |
|---|---|---|
| `CURRENCY` | `€` | Symbole affiché |
| `TZ_NAME` | `Africa/Lome` | Fuseau des récapitulatifs |
| `FREE_SESSION_LIMIT` | `10` | Sessions gratuites |
| `PREMIUM_7D_STARS` | `100` | Prix 7 jours |
| `PREMIUM_30D_STARS` | `300` | Prix 30 jours |

7. Appuie sur **Deploy Web Service**

---

## Étape 6 — Attendre le déploiement

Render affiche une page de logs qui défile. Tu vas voir :

```
==> Cloning from https://github.com/...
==> Running 'pip install -r requirements.txt'
==> Running 'python bot.py'
INFO | bot | Connecté en tant que @bankroll_mines_av_237_bot (id ...)
INFO | health | Serveur de santé à l'écoute sur 0.0.0.0:10000
INFO | bot | Bot démarré. Ctrl+C pour arrêter.
```

**Le déploiement est réussi quand tu vois `Bot démarré`.** Compte 2 à 5 minutes.

En haut de la page, un badge passe de *Deploying* à **Live** (vert).

### Si ça échoue

| Message dans les logs | Cause | Solution |
|---|---|---|
| `BOT_TOKEN manquant ou invalide` | Variable absente ou mal collée | Environment → vérifie `BOT_TOKEN`, pas d'espace avant/après |
| `ModuleNotFoundError: No module named 'handlers'` | Le dossier `handlers` n'a pas été envoyé | Refais l'étape 3.2 point 5 |
| `ModuleNotFoundError: No module named 'aiogram'` | Build échoué | Vérifie que `requirements.txt` est bien à la racine |
| `Impossible de contacter Telegram` | Token révoqué | `/revoke` dans BotFather → nouveau token → mets à jour la variable |
| `Unauthorized` | Token d'un autre bot | Recopie le token depuis BotFather |

Après avoir corrigé une variable : **Manual Deploy → Deploy latest commit**.

---

## Étape 7 — Vérifier que le bot répond

1. Dans Telegram, cherche **le nom d'utilisateur de ton bot** (celui de l'étape 2, ex. `@bankroll_mines_av_237_bot`)
2. Appuie sur **Démarrer** ou envoie `/start`
3. **Le bot doit répondre en 2 secondes** avec le menu principal

### Test complet (2 minutes)

| Test | Ce que tu envoies | Ce qui doit se passer |
|---|---|---|
| Menu | `/start` | Message de bienvenue + 9 boutons |
| Ton ID | `/id` | Le bot affiche ton ID — **vérifie qu'il correspond à `ADMIN_IDS`** |
| Admin | `/admin` | Panneau admin avec le nombre d'utilisateurs |
| Calculateur | `/calc` | Demande ta bankroll |
| Conseils | bouton 📚 | Liste des 7 fiches |

Si `/admin` répond « accès réservé », c'est que `ADMIN_IDS` ne correspond pas à ton ID → corrige la variable, redéploie.

---

## ⚠️ Limite importante du plan gratuit Render

**Render gratuit efface le disque à chaque redéploiement et à chaque redémarrage.** Ton fichier `data/bot.db` (utilisateurs, sessions, abonnements) **sera perdu** dans ces cas :

- tu redéploies après un changement de code
- Render redémarre le service (cela arrive)
- le service est inactif 15 minutes → il se met en veille → au réveil, la base est neuve

**Ce que ça implique concrètement :** le bot fonctionne, mais les données ne sont pas fiables sur le long terme. Pour un vrai usage public, trois options :

| Option | Coût | Effort |
|---|---|---|
| **Render + disque persistant** | ~7 $/mois | Facile : ajoute un Disk dans Render, monte-le sur `/data`, mets `DB_PATH=/data/bot.db` |
| **Railway** | ~5 $/mois | Similaire, disque persistant inclus |
| **VPS (Hetzner, Contabo)** | ~4 €/mois | Le plus solide, mais demande un terminal |

**Pour tester et montrer le bot à des gens : le plan gratuit suffit.** Pour encaisser des Stars et garder les abonnements, passe au disque persistant.

> 💡 **Astuce :** le bot crée la base automatiquement au premier démarrage. Tu n'as aucune migration à lancer.

---

## Étape 8 — Le proposer à des gens

1. **Le lien du bot** : `https://t.me/bankroll_mines_av_237_bot`
2. Envoie ce lien à qui tu veux, ou mets-le dans ta bio Telegram
3. Pour un groupe : ajoute le bot au groupe, puis `/start`

**Message prêt à copier :**

> 🎲 *Bankroll Mines & Aviator*
>
> Un bot pour garder le contrôle sur tes sessions.
>
> ✅ Calculateur de mise (bankroll + % de risque)
> ✅ Journal de sessions avec bilan, ROI et graphique
> ✅ Budget mensuel avec alerte
> ✅ Rappels de jeu responsable et limite de temps
> ✅ 7 fiches de conseils : stop-loss, stop-win, martingale…
>
> 👉 https://t.me/bankroll_mines_av_237_bot
>
> ⚠️ 18+. Le bot ne prédit aucun résultat et ne donne aucune case gagnante. Mines et Aviator sont aléatoires côté serveur : aucune astuce ne garantit un gain. Jouer comporte des risques.

---

## Récapitulatif des commandes du bot

| Commande | Rôle |
|---|---|
| `/start` | Menu principal |
| `/calc` | Calculateur de mise |
| `/journal` | Ajouter une session |
| `/stats` | Statistiques |
| `/budget` | Budget mensuel |
| `/premium` | Abonnement Stars |
| `/id` | Ton identifiant Telegram |
| `/admin` | Panneau admin *(toi uniquement)* |

---

## En cas de blocage

1. **Regarde les logs Render** — 90 % des problèmes y sont écrits en clair
2. **Vérifie les variables** — pas d'espace, pas de guillemets autour du token
3. **Redéploie** — Manual Deploy → Deploy latest commit
4. **Révoque et recommence** — `/revoke` dans BotFather, nouveau token, nouvelle variable

---

*Ce bot est un outil de suivi et de discipline. Il ne prédit aucun résultat et ne constitue pas une incitation à jouer. Mines et Aviator sont aléatoires côté serveur : aucune stratégie ne garantit un gain. Jouer comporte des risques — endettement, isolement, dépendance. 18+.*
