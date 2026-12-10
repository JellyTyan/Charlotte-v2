saves-usage = Pour enregistrer dans ta médiathèque :
    Réponds à un message avec une vidéo, une photo, un GIF ou de la musique avec <code>/save &lt;nom&gt;</code>

saves-no-name = Donne un nom au média, par ex. <code>/save chats</code>.

saves-name-too-long = Le nom est trop long, 128 caractères maximum.

saves-no-media = Je n'ai pas trouvé de média compatible dans ce message (vidéo, photo, audio ou GIF).

saves-bot-only = Tu peux seulement enregistrer ce qui a été téléchargé avec moi. Réponds à mon message avec <code>/save &lt;nom&gt;</code>.

saves-limit-reached = Tu as atteint ta limite de médias (<b>{ $current }/{ $limit }</b>). Tu en supprimes quelques-uns avec /saves ?

saves-saved = { $emoji } J'ai enregistré sous « <b>{ $label }</b> » !

    { $status }

    Tu peux l'envoyer dans n'importe quel chat :
    <code>@{ $bot_username } { $label }</code>

    Tous tes médias : /saves

saves-status-private = 🔒 <i>Personnel, visible seulement par toi</i>
saves-status-public = 🌐 <i>Public, visible par tous dans la recherche</i>
saves-status-pending = ⏳ <i>Envoyé pour validation dans la bibliothèque publique</i>

saves-btn-make-public = 🌐 Rendre public
saves-btn-make-private = 🔒 Rendre personnel
saves-toast-public = Tout le monde peut maintenant trouver ton mème !
saves-toast-pending = Je l'ai envoyé pour validation. Une fois approuvé, il apparaîtra dans la recherche publique.
saves-toast-private = Je l'ai caché, toi seul peux le voir maintenant.

saves-empty = Ta médiathèque est encore vide.

    Pour ajouter un média, réponds à une vidéo, une photo ou de la musique téléchargée avec <code>/save &lt;nom&gt;</code>

saves-header = <b>Ta médiathèque</b> ({ $count }) :

saves-deleted-toast = Je l'ai supprimé de tes médias.
saves-missing-toast = Je ne le trouve pas, il a peut-être déjà été supprimé ?

saves-mod-approved =
    <b>Ton média a été approuvé !</b> 🎉

    Le mème « <b>{ $label }</b> » a été validé et tout le monde peut maintenant le trouver dans la recherche publique.

saves-mod-rejected =
    <b>La demande de publication a été refusée</b>

    Le mème « <b>{ $label }</b> » n'a pas été validé, mais il reste dans tes médias personnels 🔒

copy-usage = Pour copier un média dans le presse-papiers :
    Réponds à un message contenant une vidéo, une photo, un GIF ou de la musique avec <code>/copy</code>

copy-bot-only = Tu peux seulement copier ce que je t'ai envoyé. Réponds à mon message avec <code>/copy</code>.

copy-no-media = Je n'ai pas trouvé de média compatible dans ce message (vidéo, photo, audio ou GIF).

copy-copied = <b>Copié dans le presse-papiers !</b>

    Pour le coller dans n'importe quel chat, tape :
    <code>@{ $bot_username } paste</code>

    <i>Le presse-papiers est conservé une heure</i>

saves-banned-alert = Tu ne peux plus proposer de mèmes à la bibliothèque commune.
saves-mod-banned =
    <b>Accès limité</b>

    Un admin t'a interdit de proposer des mèmes à la bibliothèque publique. Tes médias personnels restent avec toi 🔒

saves-label-reserved = Le nom « <b>{ $label }</b> » est réservé aux commandes du bot. Choisis-en un autre !
saves-label-trash = Le nom est trop court ou ne contient que des symboles. Choisis un nom facile à comprendre.
saves-dupe-media = Ce fichier est déjà dans tes médias sous le nom « <b>{ $existing_label }</b> ».
saves-dupe-public = Ce fichier est déjà dans la bibliothèque publique de mèmes !
saves-rename-remoderation = J'ai changé le nom. Le mème doit être validé à nouveau avant d'apparaître dans la recherche publique.

saves-list-hint = Choisis un média pour le voir ou le gérer :
saves-card =
    { $emoji } <b>{ $label }</b>

    { $status }
    👁 Utilisations : <b>{ $uses }</b>
    📅 Ajouté le : <b>{ $date }</b>

    <i>Envoyer dans n'importe quel chat :</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 Aperçu
saves-btn-send = 🚀 Envoyer dans le chat
saves-btn-rename = ✏️ Renommer
saves-btn-delete = 🗑 Supprimer
saves-btn-back = ◀️ Retour à la liste
saves-btn-close = ❌ Fermer
saves-btn-cancel = ◀️ Annuler
saves-foreign-library = ❌ Ce n'est pas ta médiathèque
saves-preview-failed = Je n'ai pas réussi à envoyer l'aperçu.
saves-rename-prompt =
    ✏️ <b>Renommer</b> « { $label } »

    Envoie-moi le nouveau nom (maximum { $max } caractères) :
saves-renamed = ✅ Nom changé : « <b>{ $label }</b> »
saves-label-word-too-long = Un des mots du nom est trop long. Choisis un nom plus court.
