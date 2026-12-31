settings-welcome = Ciao! Qui puoi sistemare tutto come piace a te, fai pure.
settings-back = 🔙 Indietro
settings-title = Impostazioni
settings-no-permission = Ops, non hai il permesso di cambiare queste impostazioni.
settings-saved = Ho aggiornato le impostazioni! ✨
settings-no-allowed-groups = Questa opzione non è disponibile nei gruppi, scusa.
settings-no-allowed-dm = Questa opzione non si può cambiare in chat privata.

btn-language = Lingua
btn-title-language = Descrizioni
btn-blocked-services = Blocca servizi

btn-send-raw = { $is_enabled ->
    [true] 🟢 Invia come file
    *[false] ⚪ Invia come file
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Copertine
    *[false] ⚪ Copertine
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Reazioni
    *[false] ⚪ Reazioni
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Modalità pungente
    *[false] ⚪ Modalità pungente
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Traduzione automatica
    *[false] ⚪ Traduzione automatica
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Descrizione
    *[false] ⚪ Descrizione
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Notifiche
    *[false] ⚪ Notifiche
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlist
    *[false] ⚪ Playlist
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Ti manderò i contenuti come file, così la qualità sarà migliore.
desc-send-music-covers = Aggiungerò la copertina a ogni brano.
desc-send-reactions = Userò le reazioni con emoji per farti seguire i progressi.
desc-negativity-mode = Userò emoji un po' più pungenti nelle reazioni.
desc-send-notifications = Disattiva l'opzione se vuoi ricevere i contenuti senza suono.
desc-auto-caption = Controllerò il contenuto e aggiungerò una descrizione da sola.
desc-auto-translate-titles = Tradurrò le descrizioni dei video nella tua lingua.
desc-allow-playlists = Scaricherò intere playlist. Occhio a non esagerare.
desc-allow-nsfw = Consenti i contenuti NSFW in questa chat.
desc-lossless-mode = Proverò a trovare la versione lossless del brano. Non prometto di riuscirci. Se in Telegram su Mac non parte, scarica il file e aprilo in un altro lettore.

setting-status-changed = { $is_enabled ->
        [true] Ho attivato *{ $setting_name }*!
        *[false] Ho disattivato *{ $setting_name }*.
}

pick-language = Scegli la lingua 🌍
pick-title-language = Scegli la lingua delle descrizioni
language-changed = Ora parlo in *{ $language }*!
language-updated = Ho aggiornato la lingua.
title-language-changed = Da ora le descrizioni saranno in *{ $language }*.
title-language-updated = Ho aggiornato la lingua delle descrizioni.
setting-updated = Fatto, ho aggiornato tutto.
invalid-setting = Mmh, non conosco questa impostazione.
error-updating = Non sono riuscita ad aggiornare, scusa. Riproviamo?
enabled = attivo
disabled = disattivato
enable = Attiva
disable = Disattiva
back = Indietro
service-status-changed = Il servizio { $service } ora è { $status }.
blocked = bloccato
unblocked = sbloccato
settings-not-found = Non riesco a trovare queste impostazioni.
no-permission-service = Non puoi cambiare queste impostazioni.
error-service-status = Non sono riuscita a cambiare lo stato del servizio, scusa.
current-status = Stato attuale: { $status }

btn-configure-services = ⚙️ Configura servizi
settings-select-service = Scegli il servizio da configurare:
settings-service-title = **Impostazioni di { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Senza perdita (LOSSLESS)
    *[false] ⚪ Senza perdita (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Servizio
    *[false] ⚪ Servizio
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Novità
    *[false] ⚪ Novità
}
desc-news-spam = Permettimi di mandarti notizie e aggiornamenti.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Firma del bot 🧡
    *[false] ⚪ Firma del bot 🧡
}
desc-bot-sign = Aggiungerò la firma «Charlotte 🧡» ai contenuti. Puoi disattivarla gratis.

btn-tips = { $is_enabled ->
    [true] 🟢 Suggerimenti
    *[false] ⚪ Suggerimenti
}
desc-tips = Ogni tanto, dopo un download, mostrare un breve suggerimento su cosa so fare. Sparisce da solo dopo un minuto.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Link nel testo
    *[false] ⚪ Link nel testo
}
desc-detect-links-anywhere = Reagirò anche ai link dentro i messaggi. Se disattivi l'opzione, risponderò solo ai messaggi che contengono un unico link e nient'altro.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Modalità semplice
    *[false] ⚪ Modalità semplice
}
desc-simple =
    Interfaccia semplice di YouTube:
    Attiva — solo due pulsanti (Video o Audio), download alla massima qualità fino a 100 MB (1 GB per i sostenitori).
    Disattiva — scelta della risoluzione e ritaglio video (per i sostenitori).

btn-youtube-ui-mode = Interfaccia YouTube
yt-ui-mode-simple = Semplice
yt-ui-mode-balance = Bilanciata
yt-ui-mode-advanced = Avanzata
desc-youtube-ui-mode =
    Scegli l'interfaccia per scaricare da YouTube:
    
    • Semplice — 2 pulsanti (Video / Audio), download con un tocco.
    • Bilanciata — pulsanti per scaricare alle qualità migliori con un tocco e accesso alle opzioni avanzate.
    • Avanzata — scelta di qualsiasi qualità, traccia audio e ritaglio video (Trim).

btn-experimental = 🧪 Nuove funzioni
desc-experimental-features =
    Le funzioni sperimentali funzionano solo con le versioni recenti delle app ufficiali di Telegram e potrebbero dare problemi con le versioni vecchie o le app di terze parti.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Visibile solo a te
    *[false] ⚪ Visibile solo a te
}
desc-ephemeral-messages = Nei gruppi i messaggi di servizio li vedi solo tu. Se disattivi l'opzione, manderò messaggi normali che si cancellano da soli.

btn-chat-banned-users = 🚫 Utenti bloccati nella chat
desc-chat-banned-users = Gestisci gli utenti bloccati in questa chat.
cban-usage = Indica l'ID dell'utente o rispondi al suo messaggio: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Non puoi bloccarti da solo.
cban-cannot-ban-admin = Non puoi bloccare un amministratore della chat.
cban-cannot-ban-bot = Non puoi bloccare il bot.
cban-success = Ho bloccato l'utente <code>{ $user_id }</code> in questa chat.
cban-already-banned = L'utente <code>{ $user_id }</code> è già bloccato in questa chat.
cunban-usage = Indica l'ID dell'utente o rispondi al suo messaggio: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = L'utente <code>{ $user_id }</code> non è bloccato in questa chat.
cunban-success = Ho sbloccato l'utente <code>{ $user_id }</code> in questa chat.
cbanlist-empty = Non ci sono utenti bloccati in questa chat.
cbanlist-title = <b>Utenti bloccati nella chat:</b>
btn-unban-user = ❌ Sblocca { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlist
watch-btn-on = 🔔 Segui la playlist
watch-btn-off = 🔕 Non seguire più
watch-btn-all = ⬇️ Scarica tutti
watch-on = La seguo! Appena esce un nuovo brano, lo mando qui. Controllo più volte al giorno.
watch-off = Non seguo più questa playlist.
watch-limit = Segui già { $limit } playlist, è il massimo. Puoi toglierne qualcuna in /settings
watch-limit-free = Segui già { $limit } playlist. I sostenitori possono seguirne { $sponsor }. Puoi toglierne qualcuna in /settings
watch-expired = Questo pulsante è scaduto. Mandami di nuovo il link della playlist.
watch-new = 🔔 Novità nella playlist { $title }
watch-many = 🔔 Nuovi brani nella playlist { $title }: { $count }. Li scarico?
watch-gone = La playlist { $title } non si apre più: è stata eliminata o resa privata. Ho smesso di seguirla.
watch-nothing = Questi brani sono già scaricati o non sono più nella playlist.
watch-list =
    🔔 Playlist che seguo: { $count } di { $limit }. Mando qui i nuovi brani.

    Tocca una playlist per non seguirla più.
watch-list-empty =
    🔔 Per ora non seguo nessuna playlist.

    Aggiungine una con il pulsante qui sotto: non la scarico, manderò solo i nuovi brani. Puoi seguirne fino a { $limit }.
watch-btn-add = ➕ Aggiungi una playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Rispondi a questo messaggio con il link di una playlist.
watch-added = 🔔 Seguo la playlist { $title }! Brani al momento: { $count }.
watch-not-playlist = Questo non è il link di una playlist. So seguire le playlist di Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
