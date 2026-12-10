"""Contenu pédagogique : conseils, astuces, gestion de bankroll.

Aucun de ces textes ne prédit un résultat ni ne promet un gain.
"""
from __future__ import annotations

from config import CURRENCY

DISCLAIMER = (
    "⚠️ <b>Rappel important</b>\n"
    "Mines et Aviator sont des jeux de hasard à <b>résultat aléatoire généré côté serveur</b>. "
    "Aucune astuce, aucun pattern et aucune stratégie ne peut garantir un gain ni prédire la "
    "prochaine case ou le prochain multiplicateur. Ce bot t'aide à <b>gérer ton argent et ton temps</b>, "
    "pas à gagner. Ne mise jamais ce que tu ne peux pas perdre."
)

# ── Sections de conseils ──────────────────────────────────────────
# (clé, titre, corps)

ADVICE_SECTIONS: list[tuple[str, str, str]] = [
    (
        "bankroll",
        "💰 Gestion de la bankroll",
        f"""<b>La bankroll</b>, c'est l'argent que tu as décidé de consacrer au jeu — et que tu peux perdre entièrement sans que ça change ta vie.

<b>Règle n°1 : sépare-la.</b>
Elle doit être distincte de ton argent du quotidien, du loyer, des courses. Si tu dois « emprunter » à ta bankroll pour payer quelque chose, c'est que le montant est trop élevé.

<b>Règle n°2 : la mise fixe en pourcentage.</b>
Ne mise jamais un montant fixe en euros, mais un <b>pourcentage constant de ta bankroll</b> :
• 1 % → très prudent, la bankroll dure longtemps
• 2 % → équilibré, le standard recommandé
• 5 % → agressif, la bankroll peut disparaître en une mauvaise soirée
• au-delà de 5 % → tu joues à la loterie, pas avec une stratégie

<b>Pourquoi un pourcentage ?</b>
Parce que ta mise diminue quand ta bankroll baisse. C'est ce qui t'empêche de tout perdre d'un coup : tu ne peux pas perdre plus de 2 % par partie, donc il faudrait 50 pertes d'affilée pour être à zéro.

<b>Règle n°3 : recalcule régulièrement.</b>
Toutes les 10 sessions environ, recalcule ta mise avec ta bankroll actuelle. Si elle a baissé, ta mise baisse aussi.

👉 Utilise le <b>Calculateur de mise</b> du menu : il fait ce calcul pour toi.""",
    ),
    (
        "stops",
        "🛑 Stop-loss et stop-win",
        f"""<b>Le stop-loss</b> est la limite de perte que tu t'autorises sur une session. Quand tu l'atteins, <b>tu arrêtes</b>. Sans exception.

<b>Le stop-win</b> est la limite de gain au-delà de laquelle tu arrêtes aussi. Ça paraît bizarre d'arrêter quand on gagne — c'est pourtant essentiel : c'est exactement quand tu gagnes que tu as tendance à augmenter tes mises et à tout rendre.

<b>Valeurs de départ conseillées :</b>
• Stop-loss : <b>10 à 20 %</b> de la bankroll de session
• Stop-win : <b>20 à 30 %</b> de la bankroll de session
• Nombre de parties : <b>30 à 50 maximum</b> par session

<b>Exemple concret</b>
Bankroll de session : 100 {CURRENCY}
→ Stop-loss à 15 {CURRENCY} : à −15 {CURRENCY}, tu fermes.
→ Stop-win à 25 {CURRENCY} : à +25 {CURRENCY}, tu encaisses et tu pars.
→ 40 parties maximum, puis tu arrêtes quoi qu'il arrive.

<b>Pourquoi c'est non négociable ?</b>
Parce que la décision est prise <b>à froid</b>, avant de jouer. Une fois dans le jeu, ton cerveau cherche à « se refaire » et prend de mauvaises décisions. Le stop-loss est ta seule protection contre toi-même.

👉 Le calculateur te donne ces trois chiffres automatiquement.""",
    ),
    (
        "discipline",
        "🧠 Discipline et mental",
        """<b>Le vrai adversaire, c'est toi.</b> Les jeux sont aléatoires : la seule variable que tu contrôles, c'est ton comportement.

<b>Les 6 règles de discipline :</b>
1. <b>Décide avant, pas pendant.</b> Fixe mise, stop-loss, stop-win et durée avant de commencer.
2. <b>Jamais de « une dernière partie ».</b> C'est la phrase qui coûte le plus cher.
3. <b>Ne joue pas pour te refaire.</b> Après une grosse perte, la tentation est maximale et le jugement minimal.
4. <b>Ne joue pas fatigué, énervé, ou sous l'effet de l'alcool.</b> Aucune décision financière dans ces états.
5. <b>Note tout.</b> Ce que tu ne mesures pas, tu ne peux pas corriger. Le journal de sessions est là pour ça.
6. <b>Fais des pauses.</b> Toutes les 30 minutes, lève-toi, bois de l'eau, regarde ailleurs.

<b>Le piège du « je suis chaud »</b>
Gagner trois parties d'affilée ne rend pas la quatrième plus probable. Chaque partie est indépendante. La sensation de « série chaude » est un biais cognitif, pas une information.

<b>Le piège du « je suis dû »</b>
Après 10 pertes, la 11ᵉ n'a pas plus de chances de gagner. Le hasard n'a pas de mémoire.

👉 Le bot peut te rappeler de faire une pause : active la limite de temps de session.""",
    ),
    (
        "errors",
        "❌ Les erreurs classiques",
        f"""<b>1. La martingale (doubler après une perte)</b>
Voir la section dédiée — c'est l'erreur la plus coûteuse et la plus répandue.

<b>2. Augmenter la mise après un gain</b>
« Je suis en forme, je monte. » Non : ta mise doit dépendre de ta bankroll, pas de ton humeur.

<b>3. Jouer sans bankroll définie</b>
Si tu ne sais pas combien tu peux perdre, tu peux perdre tout ce que tu as.

<b>4. Chasser ses pertes</b>
Rejouer immédiatement pour récupérer. C'est le comportement qui transforme une petite perte en grosse perte.

<b>5. Ne rien noter</b>
Sans données, tu ne sais pas si tu es réellement en positif ou si tu te racontes une histoire. La mémoire est sélective : on retient les gains, on oublie les pertes.

<b>6. Confondre chance et compétence</b>
Une bonne soirée n'est pas une preuve de maîtrise. Sur 100 sessions, la réalité apparaît.

<b>7. Jouer pour gagner sa vie</b>
Sur des jeux à avantage maison, l'espérance mathématique est négative sur le long terme. Ce n'est pas une source de revenus.

<b>8. Ignorer le temps</b>
Le temps passé est aussi une perte : fatigue, isolement, décisions dégradées.""",
    ),
    (
        "multipliers",
        "📈 Multiplicateurs et volatilité",
        """<b>Comment lire un multiplicateur</b>
Un multiplicateur de 2,00x signifie que ta mise est doublée. 10,00x : multipliée par 10. Mais attention : <b>plus le multiplicateur est élevé, plus il est rare</b>.

<b>La volatilité, c'est quoi ?</b>
C'est l'ampleur des variations. Un jeu très volatil donne beaucoup de petits résultats et, rarement, un très gros. Un jeu peu volatil donne des résultats réguliers mais faibles.

<b>Mines</b>
Tu choisis un nombre de mines. Plus il y a de mines, plus les multiplicateurs grimpent vite… et plus la probabilité de tomber sur une mine augmente. Le multiplicateur affiché <b>compense exactement</b> ce risque — c'est pour ça qu'aucune configuration n'est « meilleure » qu'une autre sur le long terme.

<b>Aviator</b>
Le multiplicateur monte en temps réel et peut s'écraser à tout moment. Retirer tôt = petit gain fréquent. Retirer tard = gros gain rare, mais risque d'écrasement élevé. Là encore, le hasard décide.

<b>Ce qu'il faut retenir</b>
• Un multiplicateur élevé n'est pas « plus rentable », il est « plus rare ».
• La volatilité change la <b>forme</b> de tes résultats, pas leur <b>espérance</b>.
• Il n'existe pas de « bon moment » pour retirer : le résultat est généré côté serveur, indépendamment de ton historique.

<b>Conséquence pratique</b>
Sur un jeu volatil, ta bankroll doit être plus grande et tes mises plus petites, sinon tu es éliminé avant même d'avoir joué assez de parties.""",
    ),
    (
        "martingale",
        "🎲 Pourquoi la martingale échoue",
        f"""<b>Le principe</b>
Tu mises 1. Tu perds → tu mises 2. Tu perds → 4. Puis 8, 16, 32… Dès que tu gagnes, tu récupères tout + 1.

<b>Ça a l'air infaillible. Voici pourquoi ça ne l'est pas.</b>

<b>1. La progression est exponentielle</b>
Après 10 pertes d'affilée, tu dois miser 1 024 fois ta mise initiale. Après 15 pertes : 32 768 fois. Avec une mise de 1 {CURRENCY}, il te faudrait 32 768 {CURRENCY} en poche.

<b>2. Les séries perdantes arrivent plus souvent qu'on croit</b>
Sur 1 000 parties, une série de 10 pertes consécutives est <b>statistiquement normale</b>, pas exceptionnelle. Ce n'est pas de la malchance : c'est le hasard.

<b>3. Les tables ont des limites</b>
Mise maximale, bankroll finie : la martingale suppose une bankroll infinie et aucune limite. Aucune des deux n'existe.

<b>4. Le gain final est minuscule face au risque</b>
Tu risques des centaines d'euros pour gagner 1 {CURRENCY}. Une seule série perdante efface des dizaines de sessions gagnantes.

<b>5. L'espérance reste négative</b>
Aucune progression de mises ne change l'espérance mathématique d'un jeu à avantage maison. Tu ne fais que <b>redistribuer</b> le risque : beaucoup de petits gains, et une ruine rare mais totale.

<b>En résumé</b>
La martingale ne fait pas gagner. Elle transforme des pertes fréquentes et petites en une perte unique et définitive. C'est la définition d'un mauvais pari.""",
    ),
    (
        "responsible",
        "🛡️ Jeu responsable",
        """<b>Le jeu doit rester un loisir.</b> S'il devient une nécessité, un refuge ou une source de stress, ce n'est plus un jeu.

<b>Les signaux d'alerte :</b>
• Tu joues plus que prévu, régulièrement
• Tu joues pour oublier des problèmes
• Tu empruntes ou tu vends des choses pour jouer
• Tu mens sur le temps ou l'argent que tu y passes
• Tu ressens de l'irritation quand tu ne peux pas jouer
• Tu chasses tes pertes de façon systématique

<b>Si tu te reconnais dans 2 signaux ou plus :</b> parle-en à quelqu'un de confiance, et envisage de faire une pause. Ce n'est pas une faiblesse, c'est de la lucidité.

<b>Les outils que ce bot met à ta disposition :</b>
• <b>Budget mensuel</b> avec alerte de dépassement
• <b>Limite de temps de session</b> avec rappel
• <b>Journal de sessions</b> pour voir la réalité en face
• <b>Statistiques</b> qui montrent ton résultat réel, pas celui dont tu te souviens

<b>Ressources d'aide</b>
Si le jeu devient un problème, cherche une ligne d'écoute spécialisée dans ton pays. En France : Joueurs Info Service — 09 74 75 13 13 (appel non surtaxé). Dans d'autres pays, renseigne-toi auprès de ton autorité sanitaire locale.

<b>Règle simple :</b> si tu dois emprunter pour jouer, arrête. Aujourd'hui.""",
    ),
]

ADVICE_BY_KEY = {key: (title, body) for key, title, body in ADVICE_SECTIONS}


def advice_text(key: str) -> str:
    title, body = ADVICE_BY_KEY.get(key, ("Conseil", "Section introuvable."))
    return f"<b>{title}</b>\n\n{body}"


# ── Textes par défaut éditables par l'admin ───────────────────────

DEFAULT_TEXTS: dict[str, str] = {
    "welcome": (
        "👋 <b>Bienvenue, {name} !</b>\n\n"
        "Je suis ton <b>assistant de gestion de bankroll</b> pour Mines et Aviator.\n\n"
        "Ce que je fais :\n"
        "• 📚 Des conseils concrets de gestion d'argent et de discipline\n"
        "• 🧮 Un calculateur de mise, stop-loss et stop-win\n"
        "• 📓 Un journal de sessions avec statistiques réelles\n"
        "• 💰 Un budget mensuel avec alerte\n"
        "• ⏱️ Une limite de temps de session\n\n"
        "Ce que je ne fais <b>pas</b> : prédire un résultat, donner une case gagnante, "
        "ou me connecter à un casino. Mines et Aviator sont aléatoires côté serveur — "
        "aucune astuce ne garantit un gain.\n\n"
        "Choisis une option dans le menu 👇"
    ),
    "premium_pitch": (
        "⭐ <b>Version Premium</b>\n\n"
        "<b>Gratuit :</b> {free} sessions enregistrées, stats de base, calculateur, conseils.\n\n"
        "<b>Premium :</b>\n"
        "• Sessions illimitées\n"
        "• Historique complet et paginé\n"
        "• Stats avancées : par jeu, drawdown, séries, moyennes\n"
        "• Récapitulatifs semaine / mois détaillés\n"
        "• Graphique d'évolution de la bankroll\n\n"
        "Paiement en <b>Telegram Stars</b>, activation immédiate."
    ),
    "budget_alert": (
        "🚨 <b>Alerte budget mensuel</b>\n\n"
        "Tu as dépassé ton budget de {budget} pour ce mois.\n"
        "Total misé : <b>{staked}</b> ({pct} du budget).\n\n"
        "C'est le moment de faire une pause. Le budget est là pour te protéger, pas pour être contourné.\n\n"
        "Tu peux le modifier dans ⚙️ Réglages."
    ),
    "session_reminder": (
        "⏱️ <b>Fin de session</b>\n\n"
        "Ta limite de {minutes} minutes est atteinte.\n\n"
        "Fais une vraie pause : lève-toi, bois de l'eau, éloigne-toi de l'écran. "
        "Les décisions prises après une longue session sont statistiquement les plus mauvaises."
    ),
    "help": (
        "❓ <b>Aide</b>\n\n"
        "<b>Commandes</b>\n"
        "/start — menu principal\n"
        "/menu — rouvrir le menu\n"
        "/stats — tes statistiques\n"
        "/calc — calculateur de mise\n"
        "/journal — ton journal de sessions\n"
        "/budget — ton budget mensuel\n"
        "/premium — abonnement\n"
        "/id — ton identifiant Telegram\n"
        "/stop — arrêter les rappels\n\n"
        "<b>Comment enregistrer une session ?</b>\n"
        "Menu → 📓 Journal → ➕ Nouvelle session. Le bot te demande le jeu, la mise de départ, "
        "la mise finale et le nombre de parties. C'est tout."
    ),
}
