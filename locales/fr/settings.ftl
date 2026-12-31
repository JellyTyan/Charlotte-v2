settings-welcome = Salut ! Ici, tu peux tout régler à ta façon.
settings-back = 🔙 Retour
settings-title = Paramètres
settings-no-permission = Oups, tu n'as pas le droit de changer ces paramètres.
settings-saved = J'ai mis à jour les paramètres ! ✨
settings-no-allowed-groups = Ce réglage n'est pas disponible dans les groupes, désolée.
settings-no-allowed-dm = Tu ne peux pas changer ce réglage en privé.

btn-language = Langue
btn-title-language = Descriptions
btn-blocked-services = Services bloqués

btn-send-raw = { $is_enabled ->
    [true] 🟢 En fichier
    *[false] ⚪ En fichier
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Pochettes
    *[false] ⚪ Pochettes
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Réactions
    *[false] ⚪ Réactions
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Réactions piquantes
    *[false] ⚪ Réactions piquantes
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Traduction auto
    *[false] ⚪ Traduction auto
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Description
    *[false] ⚪ Description
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Notifications
    *[false] ⚪ Notifications
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlists
    *[false] ⚪ Playlists
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = J'enverrai les médias sous forme de fichiers, la qualité est meilleure.
desc-send-music-covers = Je joindrai la pochette à chaque morceau.
desc-send-reactions = Je réagirai avec des emojis pour que tu voies où j'en suis.
desc-negativity-mode = J'utiliserai des emojis un peu plus piquants dans mes réactions.
desc-send-notifications = Désactive ça si tu veux recevoir les médias sans son.
desc-auto-caption = Je vérifierai et ajouterai moi-même une description aux médias.
desc-auto-translate-titles = Je traduirai les descriptions des vidéos dans ta langue.
desc-allow-playlists = Je téléchargerai des playlists entières, attention à ça.
desc-allow-nsfw = Autorise le contenu NSFW dans ce chat.
desc-lossless-mode = J'essaierai de trouver une version sans perte du morceau, sans garantie. S'il ne se lance pas dans Telegram sur Mac, télécharge le fichier et ouvre-le dans un autre lecteur.

setting-status-changed = { $is_enabled ->
    [true] J'ai activé *{ $setting_name }* !
    *[false] J'ai désactivé *{ $setting_name }*.
}

pick-language = Choisis ta langue 🌍
pick-title-language = Choisis la langue des descriptions
language-changed = Je parle maintenant en *{ $language }* !
language-updated = J'ai changé la langue.
title-language-changed = Les descriptions seront maintenant en *{ $language }*.
title-language-updated = J'ai changé la langue des descriptions.
setting-updated = C'est fait, j'ai mis à jour.
invalid-setting = Hmm, je ne connais pas ce réglage.
error-updating = Je n'ai pas réussi à mettre à jour, désolée. On réessaie ?
enabled = activé
disabled = désactivé
enable = Activer
disable = Désactiver
back = Retour
service-status-changed = Le service { $service } est maintenant { $status }.
blocked = bloqué
unblocked = débloqué
settings-not-found = Je ne trouve pas ces paramètres.
no-permission-service = Tu ne peux pas changer ces paramètres.
error-service-status = Je n'ai pas réussi à changer le statut du service, désolée.
current-status = Statut actuel : { $status }

btn-configure-services = ⚙️ Réglages des services
settings-select-service = Choisis le service à régler :
settings-service-title = **Paramètres de { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Sans perte (LOSSLESS)
    *[false] ⚪ Sans perte (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Service
    *[false] ⚪ Service
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Actualités
    *[false] ⚪ Actualités
}
desc-news-spam = Autorise-moi à t'envoyer des nouvelles et des mises à jour.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Signature du bot 🧡
    *[false] ⚪ Signature du bot 🧡
}
desc-bot-sign = Ajouter la signature « Charlotte 🧡 » aux médias. Tu peux la désactiver gratuitement.

btn-tips = { $is_enabled ->
    [true] 🟢 Astuces
    *[false] ⚪ Astuces
}
desc-tips = Afficher de temps en temps, après un téléchargement, une courte astuce sur ce que je sais faire. Elle disparaît toute seule au bout d'une minute.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Liens dans le texte
    *[false] ⚪ Liens dans le texte
}
desc-detect-links-anywhere = Réagir aux liens dans les messages. Si tu désactives ça, je répondrai seulement aux messages qui contiennent un lien et rien d'autre.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Mode simple
    *[false] ⚪ Mode simple
}
desc-simple =
    Interface YouTube simple :
    Activé — seulement deux boutons (Vidéo ou Audio), téléchargement en qualité maximale jusqu'à 100 Mo (1 Go pour les sponsors).
    Désactivé — choix de la résolution, découpage vidéo (pour les sponsors).

btn-youtube-ui-mode = Interface YouTube
yt-ui-mode-simple = Simple
yt-ui-mode-balance = Équilibrée
yt-ui-mode-advanced = Avancée
desc-youtube-ui-mode =
    Choisis le style d'interface pour télécharger depuis YouTube :

    • Simple — 2 boutons (Vidéo / Audio), téléchargement en un clic.
    • Équilibrée — boutons des meilleures qualités en un clic et accès aux réglages avancés.
    • Avancée — choix de toutes les qualités, de la piste audio et du découpage vidéo (Trim).

btn-experimental = 🧪 Nouvelles fonctions
desc-experimental-features =
    Les fonctions expérimentales marchent seulement dans les clients officiels récents de Telegram et peuvent mal fonctionner dans les anciens clients ou ceux de tiers.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Visible seulement par toi
    *[false] ⚪ Visible seulement par toi
}
desc-ephemeral-messages = Dans les groupes, les messages de service ne sont visibles que par toi. Sinon, j'enverrai des messages ordinaires qui s'effacent automatiquement.

btn-chat-banned-users = 🚫 Utilisateurs bloqués
desc-chat-banned-users = Gérer les personnes bloquées dans ce chat.
cban-usage = Indique l'ID de la personne ou réponds à son message : <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Tu ne peux pas te bloquer toi-même.
cban-cannot-ban-admin = Tu ne peux pas bloquer un admin du chat.
cban-cannot-ban-bot = Tu ne peux pas bloquer le bot.
cban-success = La personne <code>{ $user_id }</code> est bloquée dans ce chat.
cban-already-banned = La personne <code>{ $user_id }</code> est déjà bloquée dans ce chat.
cunban-usage = Indique l'ID de la personne ou réponds à son message : <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = La personne <code>{ $user_id }</code> n'est pas bloquée dans ce chat.
cunban-success = La personne <code>{ $user_id }</code> est débloquée dans ce chat.
cbanlist-empty = Personne n'est bloqué dans ce chat.
cbanlist-title = <b>Personnes bloquées dans ce chat :</b>
btn-unban-user = ❌ Débloquer { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlists
watch-btn-on = 🔔 Suivre la playlist
watch-btn-off = 🔕 Ne plus suivre
watch-btn-all = ⬇️ Tout télécharger
watch-on = Je la suis ! Dès qu'un nouveau morceau apparaît, je l'envoie ici. Je vérifie plusieurs fois par jour.
watch-off = Je ne suis plus cette playlist.
watch-limit = Tu suis déjà { $limit } playlists, c'est le maximum. Tu peux en retirer dans /settings
watch-limit-free = Tu suis déjà { $limit } playlists. Les sponsors peuvent en suivre { $sponsor }. Tu peux en retirer dans /settings
watch-expired = Ce bouton n'est plus valable. Renvoie-moi le lien de la playlist.
watch-new = 🔔 Du nouveau dans la playlist { $title }
watch-many = 🔔 Nouveaux morceaux dans la playlist { $title } : { $count }. Je les télécharge ?
watch-gone = La playlist { $title } ne s'ouvre plus : elle a été supprimée ou rendue privée. J'ai arrêté de la suivre.
watch-nothing = Ces morceaux sont déjà téléchargés ou ne sont plus dans la playlist.
watch-list =
    🔔 Playlists que je suis : { $count } sur { $limit }. J'envoie les nouveaux morceaux ici.

    Appuie sur une playlist pour ne plus la suivre.
watch-list-empty =
    🔔 Je ne suis aucune playlist pour l'instant.

    Ajoutes-en une avec le bouton ci-dessous : je ne la télécharge pas, j'enverrai seulement les nouveaux morceaux. Tu peux en suivre jusqu'à { $limit }.
watch-btn-add = ➕ Ajouter une playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Réponds à ce message avec un lien de playlist.
watch-added = 🔔 Je suis la playlist { $title } ! Morceaux pour l'instant : { $count }.
watch-not-playlist = Ce n'est pas un lien de playlist. Je peux suivre les playlists de Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
