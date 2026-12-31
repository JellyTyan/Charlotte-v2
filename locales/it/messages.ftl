msg-hello =
    Ciao, { $name }! Sono contenta di vederti.
    Scrivi _/help_ se qualcosa non è chiaro.
    Passa su @charlottesbasement, dove condivido novità e piccole curiosità. 👋

msg-help =
    Ecco cosa so fare:
      /start — Menu principale
      /help — Aiuto
      /settings — Impostazioni
      /saves — La mia libreria
      /playlists — Playlist che seguo
      /copy — Copia contenuti negli appunti
      /support — Sostieni il progetto
      /cancel — Annulla il download
    
    <b>Piattaforme supportate</b> <i>(tocca per espandere)</i>:
    <blockquote expandable>
    <b>Musica:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Ti troverò il brano, la copertina e tutti i tag.</i>
    
    <b>Video:</b>
      • YouTube (video, Shorts, audio fino a 100 MB, ⭐ 1 GB per i sostenitori)
      • TikTok (video e foto)
      • Douyin (video e foto)
      • Instagram (Reels e post)
      • Twitter / X (video e immagini)
      • Reddit (tutti i contenuti multimediali dei post)
    
    <b>Arte:</b>
      • Pixiv
      • Pinterest
    </blockquote>
    
    🔍 <b>Direttamente in qualsiasi chat:</b>
    { inline-rules }
    <i>Per salvare un contenuto che ti ho inviato nella libreria, rispondi con <code>/save &lt;nome&gt;</code>.</i>
    
    Mandami un link, al resto penso io.

processing = Un secondo, ci sto già lavorando... ⏳
added-to-queue = Ti ho messo in coda, ce ne sono ancora { $count } prima di te.
starting-download = Comincio a scaricare! 🚀
invalid-callback = Ops, questo pulsante non funziona più, scusa.
url-expired = Il link è scaduto nel frattempo. Me ne mandi uno nuovo?
setting-changed = Fatto! *{ $setting }*: { $status }
premium-granted = Evviva, hai ricevuto gratis i vantaggi da sostenitore! Scarica quanto vuoi. 🎉


# System & Payment
service-disabled = Questo servizio è disattivato per il momento, scusa. Riprova più tardi.
support-invoice-title = Dona { $amount } ⭐
support-invoice-desc = Sostieni lo sviluppo di Charlotte!
support-success = Grazie mille per il tuo sostegno. 🧡
support-invalid-amount = L'importo deve essere tra 1 e 100.000 Stelle. Riprova:
support-invalid-number = Scrivi un numero da 1 a 100.000, per favore:
payment-invalid-data = Ops, i dati del pagamento sembrano sbagliati.
payment-invalid-format = Ops, non riconosco il formato dei dati.
payment-link-expired = Il link è scaduto, scusa. Riprova.
payment-success-download = Grazie per il sostegno! Comincio a scaricare...
payment-error-refund = Non sono riuscita a gestire la richiesta, scusa. Ti ho rimborsato...
premium-expired = Il tuo periodo da sostenitore è scaduto. Puoi rinnovarlo quando vuoi. 🌟
bot-ad-disable-alert = Per disattivare la pubblicità del bot, ti serve un periodo di sostegno attivo (100 Stelle).
download-failed-refund = Non sono riuscita a scaricare, scusa. Ti ho restituito le Stelle.
not-your-request = Questa richiesta non è tua.
action-cancelled = Ho annullato tutto.
banned-global = Il tuo accesso è bloccato in tutte le chat.
banned-chat = Il tuo accesso è bloccato in questa chat.
too-many-requests = Troppe richieste di fila, aspetta un pochino.
menu-not-yours = Questo menu non è tuo, scusa.
general-error = Ops, qualcosa è andato storto. Riprovi più tardi?
btn-close = ✕ Chiudi

# YouTube Trim
yt-trim-sponsor-only = Il ritaglio dei video è disponibile solo per i sostenitori.
yt-trim-ask-range = Mandami l'intervallo da ritagliare, per esempio <code>1:20-2:45</code> o <code>90-165</code>. Se ti serve la precisione al millisecondo, usa una virgola: <code>1:20,250-1:22,5</code>
yt-trim-processing = Sto ritagliando il video, aspetta un pochino...
yt-trim-out-of-bounds = Questo intervallo supera la durata del video ({ $duration }). Riprovi?
yt-btn-full = 🎬 Video intero
yt-btn-trim-locked = ★ Ritaglia video
yt-btn-cancel = Annulla
yt-ask-quality = Scegli la qualità:
yt-btn-video = Scarica video
yt-btn-audio = Scarica audio
yt-btn-continue = Continua
yt-btn-advanced = Opzioni avanzate
yt-btn-trim = Ritaglia video
yt-btn-trim-active = ✓ Ritaglia video
yt-btn-back = Indietro
yt-label-channel = Canale: { $uploader }
yt-label-duration = Durata: { $duration }

btn-add-group = ➕ Aggiungi a un gruppo
btn-my-settings = ⚙️ Le mie impostazioni
already-downloading = Sto già scaricando per te, aspetta un pochino. 🐾


# Errors
error-invalid-url = Ops, qualcosa non va con questo link. 🥺
error-private-content = Scusa, questo contenuto è privato e non riesco ad accedervi.
error-login-required = Questo si vede solo dopo l'accesso a un account, e io entro senza, scusa.
error-nsfw-sponsor-only = È un contenuto 18+, lo mando solo ai sostenitori.
error-nsfw-disabled = In questa chat i contenuti 18+ sono disattivati. Si possono attivare in /settings.
error-large-file = Il file è troppo grande: arrivo a 100 MB, o a 1 GB per i sostenitori. 😔
error-not-allowed = Scusa, questa funzione è disattivata nelle impostazioni della chat.
error-internal = Ops, si è rotto qualcosa dentro di me... Riprovi tra un po'?
error-not-found = Ho cercato dappertutto, ma non ho trovato nulla a questo link. Non è che l'hanno cancellato?
error-track-not-found = Ho trovato il brano, ma non c'è nessun posto da cui scaricarlo, scusa 🥺
error-region-restricted = Scusa, questo contenuto è bloccato nella mia regione e non riesco a recuperarlo.
error-age-restricted = È un contenuto per maggiorenni e non riesco ad accedervi, scusa. 🙈
error-download-canceled = Va bene, ho fermato il download.
error-generic = Ops, qualcosa è andato storto, scusa.
error-not-supported = Non so ancora scaricare da questo link, scusa. Forse è una pagina e non il file vero e proprio?
error-rate-limited = Il servizio mi chiede di aspettare un po'. Riprovi tra un minutino?
error-queue-full = Ho già troppi link in coda. Mi rimandi questo un po' più tardi?
error-preview-only = Sono riuscita a scaricare solo l'anteprima di 30 secondi, non il brano intero, scusa.

download-cancel = Annullato! Ho già fermato tutto.
download-no-found = Mmh, qui non c'è nulla da annullare.
downloading-tracks = Sto raccogliendo i brani...
download-stats = Fatto: scaricati { $success }, non riusciti { $failed }.
all-tracks-success = Sono riuscita a scaricare tutti i brani, evviva! 🎉
total-tracks = Brani totali: { $count }
release-date = Data di uscita: { $date }
year = Anno: { $year }
playlist-stopped = Ho fermato il download della playlist.
skipped-track = Ho saltato il brano: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Questa funzione è solo per i sostenitori, scusa!

# Sponsor & Support
support-text =
    Charlotte è un progetto senza scopo di lucro che va avanti grazie all'entusiasmo di chi ci lavora. Ti aiuto a salvare e scaricare contenuti senza pubblicità né limiti.
    
    I server costano circa 12 € al mese, pagati di tasca propria da chi mi sviluppa. Rimarrò sempre gratuita e aperta a tutti.
    
    <b>Vantaggi per chi mi sostiene:</b>
    • YouTube: video fino a 1 GB invece di 100 MB
    • YouTube: TOPICH, massima qualità nel file originale
    • YouTube: ritaglio dei video prima dell'invio
    • Instagram e TikTok a qualità migliore
    • Contenuti NSFW da Twitter, Reddit e Pixiv
    • Fino a 1000 contenuti salvati invece di 200
    
    <b>Come si accumulano le Stelle:</b>
    Tutte le Stelle che mi mandi finiscono nel salvadanaio, anche 10 o 50 alla volta. Ogni 100 ⭐ ottieni 30 giorni da sostenitore; se il sostegno è già attivo, i giorni si aggiungono alla scadenza attuale. Con qualsiasi donazione, il tuo nome apparirà nella bacheca dei ringraziamenti.{ $status }
    
    Ogni aiuto conta davvero. Grazie per essere qui con me. ⭐

support-status-lifetime =
    ⭐ <b>Il tuo stato:</b> Sostenitore (per sempre)

support-status-active =
    ⭐ <b>Il tuo stato:</b> Sostenitore (fino al { $date })
    Nel salvadanaio: { $progress }/100 ⭐ al prossimo rinnovo

support-status-progress =
    Nel salvadanaio: { $progress }/100 ⭐ per diventare sostenitore

support-btn-sponsor = ⭐ Sostienimi per 30 giorni (100 ⭐)
support-btn-coffee = ☕ Offrimi un caffè
support-btn-stars = ⭐ Invia Stelle
support-btn-supporters = 🤍 Bacheca dei ringraziamenti
support-btn-back = 🔙 Indietro

support-wall-empty =
    <b>Bacheca dei ringraziamenti</b>
    
    Qui non c'è ancora nessuno. Puoi essere la prima persona a sostenermi e a comparire in questa lista. ⭐

support-wall-text =
    <b>Bacheca dei ringraziamenti</b>
    
    Grazie a tutti quelli che mi aiutano a funzionare e crescere:
    
    { $supporters }
    
    Il vostro sostegno significa molto per me. ⭐

support-choose-stars = Scegli quante Stelle vuoi mandarmi per sostenermi:
support-stars-ten = ⭐ 10 Stelle
support-stars-fifty = ⭐ 50 Stelle
support-stars-hundred = ⭐ 100 Stelle
support-stars-custom = ✏️ Altro importo

support-custom-prompt = Scrivi quante Stelle vuoi mandarmi (da 1 a 100.000):

support-success-sponsor =
    Grazie di cuore per le { $stars } ⭐!
    Il sostegno è attivo per { $days } giorni (fino al { $date }). Ho aggiunto il tuo nome alla bacheca dei ringraziamenti.

support-success-tip =
    Grazie di cuore per le { $stars } ⭐!
    Il tuo aiuto è davvero importante. Nel salvadanaio ci sono { $progress }/100 Stelle per diventare sostenitore.

# Report command
report-reply-required = Rispondi con <code>/report</code> al mio messaggio in cui qualcosa è andato storto.
report-not-bot-message = Questo comando funziona solo in risposta ai miei messaggi. 🐾
report-success = Grazie per la segnalazione! Ho raccontato tutto a chi mi sviluppa, presto ci daremo un'occhiata. 🧡
error-send-failed = Ops, Telegram non ha accettato questo file. Riprovi?
error-no-media-rights = Ops, qui non mi lasciano inviare contenuti multimediali. Chiedi agli amministratori di darmi il permesso, intanto posso mandarteli in privato.
btn-get-in-dm = 📩 Ricevi in privato
dm-expired = Ops, è passato troppo tempo e non mi ricordo più cosa c'era qui. Mi rimandi il link?
yt-trim-invalid-format = Non riesco a capire questo formato. Usa INIZIO-FINE, per esempio <code>1:30-2:45</code>, e separa i millisecondi con una virgola: <code>1:30,250-2:45</code>. Riprovi?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Sono in coda, tra poco arrivo al tuo link...
status-retrying-1 = Non ci sono riuscita al primo tentativo, ci riprovo...
status-retrying-access-denied-1 = Il servizio non mi fa entrare. Mi verrebbe da protestare, ma intanto ci riprovo...
status-retrying-access-denied-2 = Mi hanno bloccato l'accesso, cerco un'altra strada...
status-retrying-rate-limited-1 = Il servizio mi chiede di aspettare. Sto un pochino zitta e poi riprovo...
status-downloading-1 = Sto scaricando, ci vorrà un pochino...
status-processing-1 = Ho scaricato tutto, mi resta solo da assemblare il file...

# Tips after a download, see utils/tips.py
tip-share = Puoi inviare le mie foto e i miei video recenti in qualsiasi chat: inizia un messaggio con <code>@{ $bot_username }</code> e scegli un file.
tip-save = Vuoi tenere un file a portata di mano? Rispondi con <code>/save nome</code> e ritrovalo poi in /saves.
tip-groups = Puoi aggiungermi a un gruppo: mandate lì i link e invierò i file a tutti.
tip-playlist = Puoi inviare il link di un intero album o di una playlist, non solo di un brano.
tip-caption = Posso aggiungere ai post la didascalia dell'autore e persino tradurla. Si attiva per ogni servizio in /settings.
tip-raw = Posso inviare le immagini di X, Pinterest e Pixiv come file, senza compressione. Si attiva in /settings.
tip-yt-audio = Da YouTube puoi prendere solo l'audio: sceglilo nel menu sotto il link.
tip-yt-quality = Vuoi scegliere la qualità dei video di YouTube? Cambia lo stile del menu in /settings, sezione YouTube.
tip-yt-trim = Come sponsor puoi tagliare i video di YouTube. Attiva il menu avanzato in /settings.
tip-lossless = Posso cercare una versione lossless di un brano. Si attiva in /settings, ma non sempre la trovo.
tip-covers = Posso inviare la copertina del brano come file separato. Si attiva in /settings.
tip-cancel = La playlist è troppo lunga? <code>/cancel</code> ferma il download.
tip-report = Qualcosa non va con un file? Rispondi con <code>/report</code> e lo dirò allo sviluppatore.
tip-silent = Posso inviare i file senza suono di notifica. Disattiva le notifiche in /settings.
tips-btn-share = 📤 Invia in un'altra chat
tips-btn-off = 🔕 Non mostrare
tips-off = Suggerimenti disattivati. Puoi riattivarli in /settings
