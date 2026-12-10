saves-usage = Per salvare un contenuto nella libreria:
    Rispondi a un messaggio con video, foto, GIF o musica usando <code>/save &lt;nome&gt;</code>.

saves-no-name = Dai un nome al contenuto da salvare, per esempio <code>/save gattini</code>.

saves-name-too-long = Il nome è un po' troppo lungo, massimo 128 caratteri.

saves-no-media = Non ho trovato contenuti adatti in questo messaggio (video, foto, audio o GIF).

saves-bot-only = Puoi salvare solo quello che hai scaricato con me. Rispondi al mio messaggio con <code>/save &lt;nome&gt;</code>.

saves-limit-reached = Hai esaurito lo spazio per i contenuti salvati (<b>{ $current }/{ $limit }</b>). Ne cancelli qualcuno con /saves?

saves-saved = { $emoji } Salvato come «<b>{ $label }</b>»!
    
    { $status }
    
    Puoi inviarlo in qualsiasi chat:
    <code>@{ $bot_username } { $label }</code>
    
    Tutti i tuoi contenuti salvati: /saves

saves-status-private = 🔒 <i>Privato, visibile solo a te</i>
saves-status-public = 🌐 <i>Pubblico, visibile a tutti nella ricerca</i>
saves-status-pending = ⏳ <i>In attesa di approvazione per la libreria pubblica</i>

saves-btn-make-public = 🌐 Rendi pubblico
saves-btn-make-private = 🔒 Rendi privato
saves-toast-public = Ora tutti possono trovare il meme nella ricerca!
saves-toast-pending = L'ho mandato in revisione. Appena sarà approvato, comparirà nella ricerca pubblica.
saves-toast-private = L'ho nascosto, ora puoi vederlo solo tu.

saves-empty = La tua libreria è ancora vuota.
    
    Per aggiungere un contenuto, rispondi a un video, una foto o un brano scaricato con <code>/save &lt;nome&gt;</code>.

saves-header = <b>La tua libreria</b> ({ $count }):

saves-deleted-toast = L'ho rimosso dai tuoi contenuti salvati.
saves-missing-toast = Non l'ho trovato. Forse è già stato cancellato?

saves-mod-approved =
    <b>Il tuo contenuto è stato approvato!</b>
    
    Il meme «<b>{ $label }</b>» ha superato la revisione e ora tutti possono trovarlo nella ricerca pubblica. 🎉

saves-mod-rejected =
    <b>La richiesta di pubblicazione è stata respinta</b>
    
    Il meme «<b>{ $label }</b>» non ha superato la revisione, ma è rimasto nei tuoi contenuti privati. 🔒

copy-usage = Per copiare un contenuto negli appunti:
    Rispondi a un messaggio con video, foto, GIF o musica usando <code>/copy</code>.

copy-bot-only = Puoi copiare solo quello che ti ho inviato io. Rispondi al mio messaggio con <code>/copy</code>.

copy-no-media = Non ho trovato contenuti adatti in questo messaggio (video, foto, audio o GIF).

copy-copied = <b>Copiato negli appunti!</b>
    
    Per incollarlo in qualsiasi chat, scrivi:
    <code>@{ $bot_username } paste</code>
    
    <i>Gli appunti durano un'ora</i>

saves-banned-alert = Non puoi più pubblicare meme nella libreria della community.
saves-mod-banned =
    <b>Accesso limitato</b>
    
    L'amministratore non ti permette di proporre meme per la libreria pubblica. I tuoi contenuti privati restano con te. 🔒

saves-label-reserved = Il nome «<b>{ $label }</b>» è riservato ai miei comandi. Scegline un altro!
saves-label-trash = Il nome è troppo corto o contiene solo simboli. Scegli un nome chiaro.
saves-dupe-media = Questo file è già tra i tuoi contenuti salvati con il nome «<b>{ $existing_label }</b>».
saves-dupe-public = Questo file è già nella libreria pubblica dei meme!
saves-rename-remoderation = Ho cambiato il nome. Ho rimandato il meme in revisione prima di mostrarlo di nuovo nella ricerca pubblica.

saves-list-hint = Scegli un contenuto salvato per vederlo o modificarlo:
saves-card =
    { $emoji } <b>{ $label }</b>
    
    { $status }
    👁 Utilizzi: <b>{ $uses }</b>
    📅 Aggiunto il: <b>{ $date }</b>
    
    <i>Invia in qualsiasi chat:</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 Anteprima
saves-btn-send = 🚀 Invia in chat
saves-btn-rename = ✏️ Rinomina
saves-btn-delete = 🗑 Elimina
saves-btn-back = ◀️ Torna alla lista
saves-btn-close = ❌ Chiudi
saves-btn-cancel = ◀️ Annulla
saves-foreign-library = Questa libreria non è tua. ❌
saves-preview-failed = Non sono riuscita a inviare l'anteprima, scusa.
saves-rename-prompt =
    ✏️ <b>Rinomina</b> «{ $label }»
    
    Mandami il nuovo nome in un messaggio (fino a { $max } caratteri):
saves-renamed = Ho cambiato il nome in «<b>{ $label }</b>». ✅
saves-label-word-too-long = Una delle parole del nome è troppo lunga. Scegli un nome più corto.
