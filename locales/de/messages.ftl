msg-hello =
    Hallo! 👋
    Schön dich zu sehen, { $name }.
    Schreib _/help_, wenn du Fragen hast.
    Schau mal bei @charlottesbasement vorbei — da teile ich Neuigkeiten und Kleinigkeiten.

msg-help =
    Das kann ich alles:
      /start — Hauptmenü
      /help — Hilfe & Info
      /settings — Einstellungen
      /saves — Meine Mediathek
      /playlists — Playlists, denen ich folge
      /copy — Medien in Zwischenablage kopieren
      /support — Projekt unterstützen
      /cancel — Download abbrechen

    <b>Unterstützte Plattformen</b> <i>(zum Ausklappen tippen)</i>:
    <blockquote expandable>
    <b>Musik:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Ich finde den Track, das Albumcover und alle Tags.</i>

    <b>Video:</b>
      • YouTube (Videos, Shorts, Audio bis 100 MB, ⭐ 1 GB für Sponsoren)
      • TikTok (Videos und Fotos)
      • Douyin (Videos und Fotos)
      • Instagram (Reels und Beiträge)
      • Twitter / X (Videos und Bilder)
      • Reddit (alle Medien aus Beiträgen)

    <b>Kunst:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Direkt in jedem Chat:</b>
    { inline-rules }
    <i>Um Medien von mir in deiner Bibliothek zu speichern, antworte darauf mit <code>/save &lt;Name&gt;</code>.</i>

    Schick mir einfach einen Link und ich kümmere mich darum.

processing = Sekunde, bin schon dran... ⏳
added-to-queue = Du bist in der Warteschlange, vor dir sind noch { $count }.
starting-download = Download startet! 🚀
invalid-callback = Huch, dieser Button funktioniert nicht mehr, tut mir leid.
url-expired = Der Link ist abgelaufen — schickst du mir einen neuen?
setting-changed = Fertig! *{ $setting }*: { $status }
premium-granted = Juhu, du hast ein kostenloses Sponsoring bekommen! Lade so viel du willst 🎉


# System & Payment
service-disabled = Dieser Dienst ist gerade vorübergehend deaktiviert, tut mir leid. Versuch es etwas später.
support-invoice-title = { $amount } ⭐ spenden
support-invoice-desc = Unterstütze Charlottes Entwicklung!
support-success = Vielen Dank für deine Unterstützung 🧡
support-invalid-amount = Betrag muss zwischen 1 und 100.000 Sternen liegen. Bitte versuche es erneut:
support-invalid-number = Bitte gib eine Zahl zwischen 1 und 100.000 ein:
payment-invalid-data = Fehler: ungültige Zahlungsdaten.
payment-invalid-format = Fehler: ungültiges Datenformat.
payment-link-expired = Fehler: Link abgelaufen. Bitte versuche es erneut.
payment-success-download = Danke für deine Unterstützung! Download startet...
payment-error-refund = Beim Verarbeiten ist ein Fehler aufgetreten. Sterne erstattet...
premium-expired = Dein Sponsoring ist abgelaufen. Du kannst es jederzeit verlängern 🌟
bot-ad-disable-alert = Das Deaktivieren der Bot-Werbung erfordert ein aktives Sponsoring (100 Sterne).
download-failed-refund = Konnte das leider nicht herunterladen, tut mir leid. Sterne erstattet.
not-your-request = Das ist nicht deine Anfrage.
action-cancelled = Abgebrochen.
banned-global = Du bist global gesperrt.
banned-chat = Du bist in diesem Chat gesperrt.
too-many-requests = Zu viele Anfragen hintereinander, bitte warte einen Moment.
menu-not-yours = Dieses Menü ist nicht für dich, tut mir leid.
general-error = Huch, da ist etwas schiefgelaufen. Magst du es später nochmal versuchen?
btn-close = ✕ Schließen

# YouTube Trim
yt-trim-sponsor-only = Videos zuschneiden ist nur für Sponsoren verfügbar.
yt-trim-ask-range = Sende den Zeitbereich zum Zuschneiden, z. B. <code>1:20-2:45</code> oder <code>90-165</code>. Millisekundengenau? Hänge sie mit Komma an: <code>1:20,250-1:22,5</code>
yt-trim-processing = Schneide Clip zu, warte bitte einen Moment...
yt-trim-out-of-bounds = Dieser Bereich liegt außerhalb der Videodauer ({ $duration }). Nochmal versuchen?
yt-btn-full = 🎬 Ganzes Video
yt-btn-trim-locked = ★ Zuschneiden
yt-btn-cancel = Abbrechen
yt-ask-quality = Qualität wählen:
yt-btn-video = Video herunterladen
yt-btn-audio = Audio herunterladen
yt-btn-continue = Weiter
yt-btn-advanced = Erweiterte Einstellungen
yt-btn-trim = Zuschneiden
yt-btn-trim-active = ✓ Zuschneiden
yt-btn-back = Zurück
yt-label-channel = Kanal: { $uploader }
yt-label-duration = Dauer: { $duration }

btn-add-group = ➕ Zu Gruppe hinzufügen
btn-my-settings = ⚙️ Meine Einstellungen
already-downloading = Ich lade schon etwas für dich herunter, warte kurz 🐾


# Errors
error-invalid-url = Huch, mit diesem Link stimmt etwas nicht 🥺
error-private-content = Tut mir leid, das ist privat — da komme ich nicht ran.
error-login-required = Das sieht man nur mit einem Konto, und ich bin ohne unterwegs, sorry.
error-nsfw-sponsor-only = Das ist Inhalt ab 18, so etwas schicke ich nur Sponsoren.
error-nsfw-disabled = In diesem Chat sind Inhalte ab 18 ausgeschaltet. Einschalten kannst du sie in /settings.
error-large-file = Die Datei ist zu groß: Ich schaffe bis 100 MB, für Sponsoren bis 1 GB 😔
error-not-allowed = Tut mir leid, diese Funktion ist in den Chateinstellungen deaktiviert.
error-internal = Huch, in mir ist etwas kaputtgegangen... Magst du es gleich nochmal versuchen?
error-not-found = Ich habe überall gesucht, aber unter diesem Link nichts gefunden. Sicher nicht gelöscht?
error-track-not-found = Den Track habe ich gefunden, aber ich kann ihn nirgends herunterladen, sorry 🥺
error-region-restricted = Tut mir leid, dieser Inhalt ist in meiner Region gesperrt — kann ihn nicht abrufen.
error-age-restricted = Das ist Inhalt ab 18, da habe ich leider keinen Zugriff, sorry 🙈
error-download-canceled = Alles klar, Download abgebrochen.
error-generic = Huch, da ist etwas schiefgelaufen, tut mir leid.
error-not-supported = Diesen Link kann ich noch nicht herunterladen, tut mir leid. Vielleicht ist es eine Seite und nicht die Datei selbst?
error-rate-limited = Der Dienst bittet mich, kurz zu warten. Probierst du es in einer Minute nochmal?
error-queue-full = Bei mir warten schon zu viele Links. Schickst du mir diesen etwas später nochmal?
error-preview-only = Konnte nur eine 30-Sekunden-Vorschau herunterladen, nicht den ganzen Track, sorry.

download-cancel = Breche ab! Schon gestoppt.
download-no-found = Hmm, hier gibt es nichts abzubrechen.
downloading-tracks = Sammle Tracks...
download-stats = Fertig: { $success } heruntergeladen, { $failed } fehlgeschlagen.
all-tracks-success = Alle Tracks heruntergeladen, juhu! 🎉
total-tracks = Tracks insgesamt: { $count }
release-date = Veröffentlicht: { $date }
year = Jahr: { $year }
playlist-stopped = Playlist-Download gestoppt.
skipped-track = Track übersprungen: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Diese Funktion ist nur für Sponsoren, tut mir leid!

# Sponsor & Support
support-text =
    Charlotte ist ein Herzensprojekt, das mit Liebe gepflegt wird. Ich helfe dir, Medien ohne Werbung und Einschränkungen zu speichern.

    Die Server kosten etwa 12€ im Monat, die aus eigener Tasche bezahlt werden. Der Bot bleibt immer kostenlos und offen für alle.

    <b>Sponsoren-Vorteile:</b>
    • YouTube: Videos bis 1 GB statt 100 MB
    • YouTube: TOPICH, maximale Qualität als Originaldatei
    • YouTube: Videos vor dem Senden zuschneiden
    • Instagram und TikTok in bester Qualität
    • NSFW-Medien von Twitter, Reddit und Pixiv
    • Bis zu 1000 gespeicherte Medien statt 200

    <b>So sammeln sich Sterne:</b>
    Alle Sterne, die du schickst, landen in deiner Spardose, auch 10 oder 50 auf einmal. Je 100 ⭐ gibt es 30 Tage Sponsoring, und wenn es schon aktiv ist, werden die Tage einfach angehängt. Bei jeder Spende kommt dein Name auf die Dankestafel.{ $status }

    Jede Unterstützung bedeutet mir unglaublich viel, danke, dass du da bist ⭐

support-status-lifetime =
    ⭐ <b>Dein Status:</b> Sponsor (dauerhaft) 🌟

support-status-active =
    ⭐ <b>Dein Status:</b> Sponsor (bis { $date })
    In der Spardose: { $progress }/100 ⭐ bis zur nächsten Verlängerung

support-status-progress =
    ⭐ In der Spardose: { $progress }/100 ⭐ bis zum Sponsoring

support-btn-sponsor = ⭐ 30 Tage Sponsoring (100 ⭐)
support-btn-coffee = ☕ Kaffee spendieren
support-btn-stars = ⭐ Sterne senden
support-btn-supporters = 🤍 Dankestafel
support-btn-back = 🔙 Zurück

support-wall-empty =
    <b>Dankestafel</b>

    Hier ist noch niemand eingetragen. Aber du kannst der Erste sein, der mich unterstützt und hier erscheint ⭐

support-wall-text =
    <b>Dankestafel</b>

    Vielen Dank an alle, die mir helfen zu laufen und zu wachsen:

    { $supporters }

    Eure Unterstützung bedeutet mir sehr viel ⭐

support-choose-stars = Wähle, wie viele Sterne du zur Unterstützung senden möchtest:
support-stars-ten = ⭐ 10 Sterne
support-stars-fifty = ⭐ 50 Sterne
support-stars-hundred = ⭐ 100 Sterne
support-stars-custom = ✏️ Eigener Betrag

support-custom-prompt = Schreibe, wie viele Sterne du senden möchtest (1 bis 100.000):

support-success-sponsor =
    Vielen lieben Dank für { $stars } ⭐!
    Sponsoring aktiviert für { $days } Tage (bis { $date })! Dein Name steht jetzt auf der Dankestafel ⭐

support-success-tip =
    Vielen lieben Dank für { $stars } ⭐!
    Deine Unterstützung bedeutet mir viel! In der Spardose: { $progress }/100 ⭐ bis zum Sponsoring ⭐

# Report command
report-reply-required = Antworte mit <code>/report</code> auf meine Nachricht, bei der etwas nicht geklappt hat.
report-not-bot-message = Dieser Befehl funktioniert nur als Antwort auf meine Nachrichten 🐾
report-success = Danke fürs Melden! Ich habe alles an den Entwickler weitergeleitet, wir kümmern uns darum 🧡
error-send-failed = Oh, Telegram hat diese Datei nicht angenommen. Versuchst du es noch mal?
error-no-media-rights = Oh, ich darf hier keine Medien senden. Bitte die Admins, mir die Rechte zu geben, bis dahin kann ich es dir privat schicken.
btn-get-in-dm = 📩 Per PN erhalten
dm-expired = Oh, ich weiß nicht mehr, was das war, es ist zu lange her. Schickst du mir den Link noch mal?
yt-trim-invalid-format = Konnte das Format leider nicht erkennen. Verwende START-ENDE, z. B. <code>1:30-2:45</code>, Millisekunden mit Komma: <code>1:30,250-2:45</code>. Noch einmal versuchen?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Ich stehe in der Warteschlange, gleich ist dein Link dran...
status-retrying-1 = Beim ersten Mal hat es nicht geklappt, ich versuche es nochmal...
status-retrying-access-denied-1 = Der Dienst lässt mich nicht rein. Ich beschwere mich gleich, aber erst probiere ich es noch einmal...
status-retrying-access-denied-2 = Der Zugang wurde gesperrt, ich suche einen Umweg...
status-retrying-rate-limited-1 = Der Dienst bittet mich zu warten, ich bin kurz still und probiere es dann wieder...
status-downloading-1 = Ich lade es herunter, das dauert einen Moment...
status-processing-1 = Heruntergeladen, ich setze nur noch die Datei zusammen...

# Tips after a download, see utils/tips.py
tip-share = Neuere Fotos und Videos von mir kannst du in jeden Chat senden: Beginne eine Nachricht mit <code>@{ $bot_username }</code> und wähle eine Datei.
tip-save = Willst du eine Datei griffbereit haben? Antworte darauf mit <code>/save Name</code> und finde sie später in /saves.
tip-groups = Du kannst mich in eine Gruppe einladen: Schickt dort Links, und ich sende die Dateien an alle.
tip-playlist = Du kannst auch einen Link zu einem ganzen Album oder einer Playlist schicken, nicht nur zu einem Titel.
tip-caption = Ich kann bei Posts den Text des Autors mitschicken und sogar übersetzen. Einschalten kannst du das pro Dienst in /settings.
tip-raw = Bilder von X, Pinterest und Pixiv kann ich als Datei ohne Komprimierung senden. Einschalten in /settings.
tip-yt-audio = Von YouTube kannst du auch nur den Ton holen: Wähle Audio im Menü unter dem Link.
tip-yt-quality = Willst du die Qualität von YouTube-Videos selbst wählen? Ändere die Menüansicht in /settings unter YouTube.
tip-yt-trim = Als Sponsor kannst du YouTube-Videos zuschneiden. Schalte die erweiterte Menüansicht in /settings ein.
tip-lossless = Ich kann nach einer verlustfreien Version eines Songs suchen. Einschalten in /settings, ich finde aber nicht immer eine.
tip-covers = Ich kann das Cover eines Titels als eigene Datei senden. Einschalten in /settings.
tip-cancel = Playlist doch zu lang? <code>/cancel</code> stoppt den Download.
tip-report = Stimmt etwas mit einer Datei nicht? Antworte darauf mit <code>/report</code>, und ich gebe es dem Entwickler weiter.
tip-silent = Ich kann Dateien ohne Benachrichtigungston senden. Schalte die Benachrichtigungen in /settings aus.
tips-btn-share = 📤 In anderen Chat senden
tips-btn-off = 🔕 Nicht mehr zeigen
tips-off = Tipps sind aus. In /settings kannst du sie wieder einschalten
