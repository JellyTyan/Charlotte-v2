msg-hello =
    Salut, { $name } ! Ravie de te voir 👋
    Écris _/help_ si tu as besoin d'aide.
    Passe sur @charlottesbasement, j'y partage des nouvelles et plein de petites choses.

msg-help =
    Voici ce que je sais faire :
      /start — Menu principal
      /help — Aide
      /settings — Paramètres
      /saves — Ma médiathèque
      /playlists — Les playlists que je suis
      /copy — Copier un média dans le presse-papiers
      /support — Soutenir le projet
      /cancel — Annuler le téléchargement

    <b>Plateformes prises en charge</b> <i>(appuie pour déplier)</i> :
    <blockquote expandable>
    <b>Musique :</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Je trouve le morceau, sa pochette et tous ses tags.</i>

    <b>Vidéo :</b>
      • YouTube (vidéos, Shorts, audio jusqu'à 100 Mo, ⭐ 1 Go pour les sponsors)
      • TikTok (vidéos et photos)
      • Douyin (vidéos et photos)
      • Instagram (Reels et publications)
      • Twitter / X (vidéos et images)
      • Reddit (tous les médias des publications)

    <b>Art :</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Directement dans n'importe quel chat :</b>
    { inline-rules }
    <i>Pour enregistrer un de mes médias, réponds-y avec <code>/save &lt;nom&gt;</code>.</i>

    Envoie-moi juste un lien, je m'occupe du reste.

processing = Une seconde, je m'en occupe… ⏳
added-to-queue = Ton lien est dans la file, il y en a encore { $count } devant toi.
starting-download = Je commence à télécharger ! 🚀
invalid-callback = Oups, ce bouton ne marche plus, désolée.
url-expired = Le lien a expiré. Tu m'en envoies un nouveau ?
setting-changed = C'est fait ! *{ $setting }* : { $status }
premium-granted = Youpi, tu as reçu le statut de sponsor gratuitement ! Télécharge autant que tu veux 🎉


# System & Payment
service-disabled = Ce service est désactivé pour le moment, désolée. Réessaie un peu plus tard.
support-invoice-title = Faire un don de { $amount } ⭐
support-invoice-desc = Soutiens le développement de Charlotte !
support-success = Merci beaucoup pour ton soutien 🧡
support-invalid-amount = Le montant doit être entre 1 et 100 000 Étoiles. Réessaie :
support-invalid-number = Entre un nombre entre 1 et 100 000, s'il te plaît :
payment-invalid-data = Oups, les infos de paiement ne sont pas valides.
payment-invalid-format = Oups, le format des données n'est pas bon.
payment-link-expired = Le lien a expiré, désolée. Réessaie.
payment-success-download = Merci pour ton soutien ! Je commence à télécharger…
payment-error-refund = Oups, je n'ai pas réussi à traiter la demande. Je t'ai remboursé…
premium-expired = Ton statut de sponsor a expiré. Tu peux le renouveler quand tu veux 🌟
bot-ad-disable-alert = Pour désactiver la pub du bot, il te faut un abonnement sponsor actif (100 Étoiles).
download-failed-refund = Je n'ai pas réussi à télécharger, désolée. Je t'ai rendu tes Étoiles.
not-your-request = Ce n'est pas ta demande.
action-cancelled = Annulé.
banned-global = Tu es bloqué partout.
banned-chat = Tu es bloqué dans ce chat.
too-many-requests = Trop de demandes d'affilée, attends un petit peu.
menu-not-yours = Ce menu n'est pas pour toi, désolée.
general-error = Oups, quelque chose a coincé. Tu réessaieras plus tard ?
btn-close = ✕ Fermer

# YouTube Trim
yt-trim-sponsor-only = Le découpage vidéo est réservé aux sponsors.
yt-trim-ask-range = Envoie-moi l'intervalle à découper, par ex. <code>1:20-2:45</code> ou <code>90-165</code>. Pour les millisecondes, ajoute-les après une virgule : <code>1:20,250-1:22,5</code>
yt-trim-processing = Je découpe le clip, encore un petit instant…
yt-trim-out-of-bounds = Cet intervalle dépasse la durée de la vidéo ({ $duration }). Tu réessaies ?
yt-btn-full = 🎬 Vidéo entière
yt-btn-trim-locked = ★ Découper
yt-btn-cancel = Annuler
yt-ask-quality = Choisis la qualité :
yt-btn-video = Télécharger la vidéo
yt-btn-audio = Télécharger l'audio
yt-btn-continue = Suivant
yt-btn-advanced = Paramètres avancés
yt-btn-trim = Découper
yt-btn-trim-active = ✓ Découper
yt-btn-back = Retour
yt-label-channel = Chaîne : { $uploader }
yt-label-duration = Durée : { $duration }

btn-add-group = ➕ Ajouter à un groupe
btn-my-settings = ⚙️ Mes paramètres
already-downloading = Je télécharge déjà pour toi, encore un petit instant 🐾


# Errors
error-invalid-url = Oups, ce lien a un petit souci 🥺
error-private-content = Désolée, c'est privé, je ne peux pas y accéder.
error-login-required = Il faut être connecté à un compte pour voir ça, et je n'en ai pas, désolée.
error-nsfw-sponsor-only = C'est du contenu 18+, je ne l'envoie qu'aux sponsors.
error-nsfw-disabled = Le contenu 18+ est désactivé dans ce chat. On peut l'activer dans /settings.
error-large-file = Ce fichier est trop gros : je peux envoyer jusqu'à 100 Mo, ou 1 Go pour les sponsors 😔
error-not-allowed = Désolée, cette fonction est désactivée dans ce chat.
error-internal = Oups, quelque chose s'est cassé chez moi… Tu réessaieras plus tard ?
error-not-found = J'ai cherché partout, mais je n'ai rien trouvé avec ce lien. Ça n'a pas été supprimé ?
error-track-not-found = J'ai trouvé ce morceau, mais je ne peux le télécharger nulle part, désolée 🥺
error-region-restricted = Désolée, ce contenu est bloqué dans ma région, je ne peux pas le récupérer.
error-age-restricted = C'est du contenu 18+ et je ne peux pas y accéder, désolée 🙈
error-download-canceled = D'accord, j'ai arrêté le téléchargement.
error-generic = Oups, quelque chose a coincé, désolée.
error-not-supported = Je ne sais pas encore télécharger depuis ce lien, désolée. C'est peut-être une page plutôt que le fichier lui-même ?
error-rate-limited = Le service me demande de patienter un peu. Tu réessaies dans une minute ?
error-queue-full = J'ai déjà trop de liens en attente. Tu me renvoies celui-ci un peu plus tard ?
error-preview-only = Je n'ai pu télécharger que l'extrait de 30 secondes, pas le morceau entier, désolée.

download-cancel = J'annule ! Tout est arrêté.
download-no-found = Hmm, il n'y a rien à annuler ici.
downloading-tracks = Je rassemble les morceaux…
download-stats = C'est fait : { $success } téléchargés, { $failed } ratés.
all-tracks-success = Tous les morceaux sont téléchargés, youpi ! 🎉
total-tracks = Nombre de morceaux : { $count }
release-date = Sortie : { $date }
year = Année : { $year }
playlist-stopped = J'ai arrêté le téléchargement de la playlist.
skipped-track = J'ai passé ce morceau : { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Cette fonction est réservée aux sponsors, désolée !

# Sponsor & Support
support-text =
    Charlotte est un projet à but non lucratif qui vit grâce à la passion. Je t'aide à enregistrer et télécharger des médias sans pub ni restrictions.

    Les serveurs coûtent environ 12 € par mois, payés de notre poche. Le bot restera gratuit et ouvert à tous.

    <b>Les avantages sponsor :</b>
    • YouTube : vidéos jusqu'à 1 Go au lieu de 100 Mo
    • YouTube : TOPICH, qualité maximale dans le fichier original
    • YouTube : découper les vidéos avant l'envoi
    • Instagram et TikTok en meilleure qualité
    • Médias NSFW de Twitter, Reddit et Pixiv
    • Jusqu'à 1 000 médias enregistrés au lieu de 200

    <b>Comment s'accumulent les Étoiles :</b>
    Toutes les Étoiles que tu envoies s'ajoutent à la cagnotte, même par 10 ou 50. Chaque tranche de 100 ⭐ donne 30 jours d'abonnement sponsor. S'il est déjà actif, ces jours s'ajoutent à sa durée. Avec n'importe quel don, ton nom apparaît sur le mur des remerciements.{ $status }

    Chaque soutien compte beaucoup, merci d'être là ⭐

support-status-lifetime =
    ⭐ <b>Ton statut :</b> Sponsor (à vie)

support-status-active =
    ⭐ <b>Ton statut :</b> Sponsor (jusqu'au { $date })
    Dans la cagnotte : { $progress }/100 ⭐ avant le prochain renouvellement

support-status-progress =
    Dans la cagnotte : { $progress }/100 ⭐ avant le statut sponsor

support-btn-sponsor = ⭐ Sponsor pour 30 jours (100 ⭐)
support-btn-coffee = ☕ Offrir un café
support-btn-stars = ⭐ Envoyer des Étoiles
support-btn-supporters = 🤍 Mur des remerciements
support-btn-back = 🔙 Retour

support-wall-empty =
    <b>Mur des remerciements</b>

    Il n'y a encore personne ici. Mais tu peux être la première personne à me soutenir et à apparaître sur cette liste ⭐

support-wall-text =
    <b>Mur des remerciements</b>

    Merci à toutes les personnes qui m'aident à continuer et à grandir :

    { $supporters }

    Votre soutien compte énormément ⭐

support-choose-stars = Choisis combien d'Étoiles tu veux envoyer pour me soutenir :
support-stars-ten = ⭐ 10 Étoiles
support-stars-fifty = ⭐ 50 Étoiles
support-stars-hundred = ⭐ 100 Étoiles
support-stars-custom = ✏️ Autre montant

support-custom-prompt = Écris combien d'Étoiles tu veux envoyer (de 1 à 100 000) :

support-success-sponsor =
    Merci infiniment pour tes { $stars } ⭐ !
    Ton abonnement sponsor est actif pour { $days } jours (jusqu'au { $date }). Ton nom a été ajouté au mur des remerciements.

support-success-tip =
    Merci infiniment pour tes { $stars } ⭐ !
    Ton soutien compte beaucoup. Dans la cagnotte : { $progress }/100 ⭐ avant le statut sponsor.

# Report command
report-reply-required = Réponds avec <code>/report</code> à mon message qui a posé problème.
report-not-bot-message = Cette commande marche seulement en réponse à mes messages 🐾
report-success = Merci pour le signalement ! J'ai tout transmis au développeur, on va regarder ça 🧡
error-send-failed = Oups, Telegram n'a pas accepté ce fichier. Tu réessaies ?
error-no-media-rights = Oups, je n'ai pas le droit d'envoyer des médias ici. Demande aux admins de me donner la permission. En attendant, je peux te l'envoyer en privé.
btn-get-in-dm = 📩 Recevoir en privé
dm-expired = Oups, je ne me souviens plus de ce que c'était, ça fait trop longtemps. Tu m'envoies le lien à nouveau ?
yt-trim-invalid-format = Je n'arrive pas à lire ce format. Indique DÉBUT-FIN, par ex. <code>1:30-2:45</code>, et les millisecondes après une virgule : <code>1:30,250-2:45</code>. Tu réessaies ?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Je suis dans la file, j'arrive bientôt à ton lien…
status-retrying-1 = Ça n'a pas marché du premier coup, je réessaie…
status-retrying-access-denied-1 = Le service ne me laisse pas entrer. Je vais râler un peu, mais je réessaie en attendant…
status-retrying-access-denied-2 = L'accès est bloqué, je cherche un autre chemin…
status-retrying-rate-limited-1 = Le service me demande de patienter, je me tais un peu puis je réessaie…
status-downloading-1 = Je télécharge, ça va prendre un petit moment…
status-processing-1 = J'ai téléchargé, il reste à assembler le fichier…

# Tips after a download, see utils/tips.py
tip-share = Tu peux envoyer mes photos et vidéos récentes dans n'importe quel chat : commence un message par <code>@{ $bot_username }</code> et choisis un fichier.
tip-save = Tu veux garder un fichier sous la main ? Réponds-y avec <code>/save nom</code>, puis retrouve-le dans /saves.
tip-groups = Tu peux m'ajouter à un groupe : envoyez-y des liens et j'enverrai les fichiers à tout le monde.
tip-playlist = Tu peux envoyer le lien d'un album ou d'une playlist entière, pas seulement d'un titre.
tip-caption = Je peux ajouter la légende de l'auteur aux publications et même la traduire. À activer pour chaque service dans /settings.
tip-raw = Je peux envoyer les images de X, Pinterest et Pixiv en fichier, sans compression. À activer dans /settings.
tip-yt-audio = Sur YouTube, tu peux prendre seulement le son : choisis l'audio dans le menu sous le lien.
tip-yt-quality = Tu veux choisir la qualité des vidéos YouTube ? Change le style du menu dans /settings, section YouTube.
tip-yt-trim = En tant que sponsor, tu peux découper les vidéos YouTube. Active le menu avancé dans /settings.
tip-lossless = Je peux chercher une version sans perte d'un morceau. À activer dans /settings, mais je n'en trouve pas toujours.
tip-covers = Je peux envoyer la pochette du morceau dans un fichier à part. À activer dans /settings.
tip-cancel = La playlist est trop longue ? <code>/cancel</code> arrête le téléchargement.
tip-report = Un problème avec un fichier ? Réponds-y avec <code>/report</code> et je préviendrai le développeur.
tip-silent = Je peux envoyer les fichiers sans son de notification. Désactive les notifications dans /settings.
tips-btn-share = 📤 Envoyer dans un autre chat
tips-btn-off = 🔕 Ne plus afficher
tips-off = Astuces désactivées. Tu peux les réactiver dans /settings
