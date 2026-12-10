# 📘 Guide d'utilisation

Tout ce qu'il faut pour **utiliser** le bot et le **proposer** à d'autres personnes.

---

## Partie 1 — Utiliser le bot (côté joueur)

### Première fois

1. Ouvre Telegram, cherche ton bot, appuie sur **Démarrer** (ou envoie `/start`).
2. Le bot t'inscrit automatiquement. Aucun formulaire, aucun mot de passe.
3. Tu arrives sur le **menu principal** avec 9 boutons.

### Le menu, bouton par bouton

| Bouton | À quoi ça sert |
|---|---|
| 📚 **Conseils & astuces** | 7 fiches : bankroll, stop-loss, discipline, erreurs, multiplicateurs, martingale, jeu responsable |
| 🧮 **Calculateur de mise** | Tu entres ta bankroll et ton % de risque → il te donne ta mise, ton stop-loss et ton stop-win |
| 📓 **Journal de sessions** | Tu enregistres chaque session jouée |
| 📊 **Mes statistiques** | Ton vrai résultat : bénéfice, ROI, taux de réussite, plus grosse perte |
| 💰 **Budget mensuel** | Tu fixes un plafond de mises, le bot t'alerte si tu le dépasses |
| ⏱️ **Limite de temps** | Un chrono qui te rappelle d'arrêter |
| ⚙️ **Réglages** | Ta bankroll, ton % de risque, ta durée de session |
| ⭐ **Passer Premium** | Abonnement en Telegram Stars |
| ❓ **Aide** | Récapitulatif des commandes |

### Parcours conseillé pour un débutant

```
1. 📚 Conseils → "Gestion de la bankroll"      (5 min de lecture)
2. 🧮 Calculateur → bankroll 100, risque 2 %   (tu obtiens ton plan)
3. ⚙️ Réglages → enregistre ta bankroll
4. 💰 Budget → fixe un plafond mensuel
5. ⏱️ Limite de temps → 60 min
6. 📓 Journal → enregistre ta première session
7. 📊 Statistiques → regarde la réalité
```

### Enregistrer une session

Menu → **📓 Journal** → **➕ Nouvelle session**. Le bot demande 5 choses :

1. **Jeu** : Mines / Aviator / Autre
2. **Mise de départ** : ce que tu as engagé (ex. `50`)
3. **Mise finale** : ce qu'il te restait à la fin (ex. `65`, ou `0` si tout perdu)
4. **Nombre de parties** : ex. `40`
5. **Date** : `aujourd'hui`, `hier`, ou `05/12`

Puis un récapitulatif s'affiche → **✅ Enregistrer**.

> 💡 **Enregistre même les mauvaises sessions.** C'est là que le bot est le plus utile :
> il montre la réalité, pas le souvenir qu'on en garde.

### Comprendre tes statistiques

| Indicateur | Signification |
|---|---|
| **Résultat net** | Somme de tous tes gains et pertes |
| **ROI** | Résultat net ÷ total misé. Négatif = tu perds de l'argent sur ce que tu engages |
| **Taux de réussite** | % de sessions gagnantes (attention : gagner souvent ne veut pas dire gagner de l'argent) |
| **Mise moyenne** | Ce que tu engages en moyenne par session |
| **Plus grosse perte** | Ta pire session — c'est ton risque réel |
| **Drawdown max** | La pire chute depuis un sommet (Premium) |
| **Séries** | Combien de gains ou pertes d'affilée (Premium) |

### Le budget mensuel

Menu → **💰 Budget** → **✏️ Définir**. Entre un montant, par exemple `100`.

Le bot compte **toutes tes mises du mois**. À 80 % il t'avertit, à 100 % il t'alerte
(une seule fois par mois, pas de spam).

> Le budget compte les **mises**, pas les pertes. C'est volontaire : c'est le volume
> d'argent qui passe sur la table qui compte, pas seulement ce qui reste.

### La limite de temps

Menu → **⏱️ Limite de temps** → choisis une durée → **▶️ Démarrer**.

Le bot t'envoie un rappel à la fin. **Ce rappel n'est pas une suggestion.**

### Premium

Menu → **⭐ Passer Premium** :

- **7 jours** — 100 Stars
- **30 jours** — 300 Stars

Paiement en Telegram Stars, activation **immédiate**. Aucune carte bancaire.

Ce que ça débloque : sessions illimitées, stats par jeu, drawdown, séries, graphique
de bankroll, historique complet.

> ⚠️ Le Premium débloque des **statistiques**, pas des prédictions. Aucun abonnement ne
> peut rendre un jeu aléatoire rentable.

---

## Partie 2 — Proposer le bot à d'autres

### Avant de partager : la checklist

- [ ] Le bot tourne en continu (systemd ou Docker), pas sur ton PC portable
- [ ] `ADMIN_IDS` contient bien ton ID
- [ ] Tu as testé `/start`, l'ajout d'une session et les stats
- [ ] La description BotFather mentionne **18+** et l'absence de prédiction
- [ ] Tu as une sauvegarde automatique de `data/bot.db`
- [ ] Tu connais la réglementation de ton pays sur la promotion des jeux d'argent

### Message de présentation (à copier-coller)

```
🎲 Mon bot de gestion de bankroll pour Mines & Aviator

Ce n'est PAS un bot de prédiction. Il ne te dira jamais quelle case jouer
ni quand retirer — parce que c'est impossible : le résultat est généré
côté serveur et aucune astuce ne peut le deviner.

Ce qu'il fait vraiment :
✅ Te calcule ta mise selon ta bankroll (1-2 % recommandé)
✅ Te donne ton stop-loss et ton stop-win avant de jouer
✅ Tient un journal de tes sessions
✅ Affiche ton VRAI résultat : ROI, taux de réussite, plus grosse perte
✅ T'alerte quand tu dépasses ton budget mensuel
✅ Te rappelle d'arrêter après X minutes

Gratuit : 10 sessions + tous les conseils + le calculateur.
Premium : historique illimité et stats avancées (Telegram Stars).

👉 [ton lien]

18+. Jouer comporte des risques : endettement, isolement, dépendance.
```

### Où le partager

- Groupes Telegram de joueurs (⚠️ vérifie les règles du groupe)
- Ton propre canal Telegram
- Reddit / forums spécialisés (souvent restrictifs sur la promotion)
- Bouche à oreille

> ⚠️ **Ne promets jamais de gains.** C'est illégal dans de nombreux pays, et c'est
> malhonnête. Positionne le bot comme un **outil de discipline**, pas comme une méthode
> pour gagner. C'est aussi ce qui le rend crédible.

### Répondre aux objections

**« Ça marche vraiment ? »**
> Non, et aucun bot ne peut. Mines et Aviator sont aléatoires côté serveur. Ce bot ne
> promet pas de gains : il t'empêche de perdre plus que prévu.

**« Tu as une technique pour Aviator ? »**
> Il n'y en a pas. Le multiplicateur s'écrase quand le serveur décide. Ce que je peux
> t'apprendre, c'est à ne pas tout perdre en une soirée.

**« Pourquoi payer si ça ne fait pas gagner ? »**
> Tu ne paies pas pour gagner, tu paies pour voir tes vrais chiffres. La plupart des
> joueurs croient être à l'équilibre alors qu'ils perdent. Le journal le prouve.

**« C'est légal ? »**
> Le bot ne prend pas de paris, ne se connecte à aucun casino et ne prédit rien. C'est
> un outil de suivi personnel. La promotion de jeux d'argent est en revanche encadrée :
> renseigne-toi pour ton pays.

### Faire grandir le bot

1. **Ajoute des textes** via `/admin` → ✏️ Textes (sans coder)
2. **Ajuste les prix** dans `.env` selon ce que ton audience accepte
3. **Envoie une annonce** via `/admin` → 📢 quand tu ajoutes quelque chose
4. **Regarde les stats** : combien d'utilisateurs, combien d'abonnés, combien de sessions

### Ce qu'il ne faut PAS faire

- ❌ Promettre des gains ou un « taux de réussite »
- ❌ Vendre des « signaux » ou des « prédictions »
- ❌ Cibler des personnes visiblement en difficulté
- ❌ Cacher que le bot ne prédit rien
- ❌ Oublier la mention 18+

---

## Partie 3 — Questions fréquentes

**Le bot voit-il mes comptes de casino ?**
Non. Il ne se connecte à rien. Tu saisis tes chiffres à la main.

**Mes données sont-elles partagées ?**
Non. Tout est dans une base SQLite sur ton serveur. Personne d'autre n'y a accès.

**Que se passe-t-il si je supprime le bot ?**
Tes données restent sur le serveur tant que la base existe. Fais des sauvegardes.

**Puis-je changer les prix ?**
Oui, dans `.env` (`PREMIUM_7D_STARS`, `PREMIUM_30D_STARS`), puis redémarre.

**Puis-je offrir un accès ?**
Oui : `/admin` → 🎁 Prolonger un accès → l'ID de la personne → +30 j.

**Combien d'utilisateurs peut-il gérer ?**
SQLite tient sans problème plusieurs milliers d'utilisateurs actifs. Au-delà de ~50 000
utilisateurs très actifs, migre vers PostgreSQL.

**Le bot fonctionne-t-il en groupe ?**
Il est conçu pour le chat privé. En groupe, les données seraient partagées entre membres,
ce qui n'a pas de sens ici.

---

## Avertissement final

Ce bot est un outil de **suivi et de discipline**. Il ne prédit aucun résultat, ne donne
aucune case gagnante et ne se connecte à aucun compte de casino.

Mines et Aviator sont des jeux à résultat aléatoire généré côté serveur. **Aucune stratégie
ne peut garantir un gain**, et l'espérance mathématique y est négative sur le long terme.

**Jouer comporte des risques : endettement, isolement, dépendance.**
Si le jeu devient un problème, parles-en et cherche une ligne d'écoute dans ton pays.
