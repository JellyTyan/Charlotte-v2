settings-welcome = Cześć! Tutaj możesz dostosować wszystko pod siebie, rozgość się.
settings-back = 🔙 Wstecz
settings-title = Ustawienia
settings-no-permission = Ojej, nie masz uprawnień do zmiany tych ustawień.
settings-saved = Ustawienia zaktualizowane! ✨
settings-no-allowed-groups = To ustawienie nie jest dostępne w grupach, przepraszam.
settings-no-allowed-dm = Tego ustawienia nie można zmieniać w wiadomościach prywatnych.

btn-language = Język
btn-title-language = Podpisy
btn-blocked-services = Blokada serwisów

btn-send-raw = { $is_enabled ->
    [true] 🟢 Jako plik
    *[false] ⚪ Jako plik
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Okładki
    *[false] ⚪ Okładki
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Reakcje
    *[false] ⚪ Reakcje
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Z pazurem
    *[false] ⚪ Z pazurem
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Tłumaczenie
    *[false] ⚪ Tłumaczenie
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Podpisy
    *[false] ⚪ Podpisy
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Powiadomienia
    *[false] ⚪ Powiadomienia
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlisty
    *[false] ⚪ Playlisty
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Będę wysyłać multimedia jako pliki — to zachowuje najwyższą jakość.
desc-send-music-covers = Dołączę okładkę albumu do każdego utworu.
desc-send-reactions = Będę dodawać reakcje emoji, abyś widział(-a) postęp prac.
desc-negativity-mode = Będę używać nieco bardziej zadziornych reakcji emoji.
desc-send-notifications = Wyłącz, jeśli chcesz otrzymywać multimedia po cichu.
desc-auto-caption = Sama sprawdzę i dodam opisy do multimediów.
desc-auto-translate-titles = Przetłumaczę opisy wideo na twój język.
desc-allow-playlists = Pobiorę całe playlisty — ostrożnie z tym.
desc-allow-nsfw = Zezwól na treści NSFW na tym czacie.
desc-lossless-mode = Spróbuję znaleźć bezstratną wersję utworu. Nie obiecuję jednak, że się uda. Jeśli nie odtworzy się w Telegramie na Macu, pobierz plik i otwórz go w innym odtwarzaczu.

setting-status-changed = { $is_enabled ->
    [true] Włączyłam *{ $setting_name }*!
    *[false] Wyłączyłam *{ $setting_name }*.
}

pick-language = Wybierz język 🌍
pick-title-language = Wybierz język podpisów
language-changed = Teraz mówię w języku: *{ $language }*!
language-updated = Język zaktualizowany.
title-language-changed = Teraz opisy będą w języku: *{ $language }*.
title-language-updated = Język podpisów zaktualizowany.
setting-updated = Gotowe, zaktualizowałam.
invalid-setting = Hmm, nie znam takiego ustawienia.
error-updating = Nie udało się zaktualizować, przepraszam. Spróbujemy jeszcze raz?
enabled = włączone
disabled = wyłączone
enable = Włącz
disable = Wyłącz
back = Wstecz
service-status-changed = Serwis { $service } jest teraz { $status }.
blocked = zablokowany
unblocked = odblokowany
settings-not-found = Nie mogę znaleźć tych ustawień.
no-permission-service = Nie możesz zmieniać tych ustawień.
error-service-status = Nie udało się zaktualizować statusu serwisu, przepraszam.
current-status = Aktualny status: { $status }

btn-configure-services = ⚙️ Ustawienia serwisów
settings-select-service = Wybierz serwis do skonfigurowania:
settings-service-title = **Ustawienia { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Bezstratnie (LOSSLESS)
    *[false] ⚪ Bezstratnie (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Serwis
    *[false] ⚪ Serwis
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Newsletter
    *[false] ⚪ Newsletter
}
desc-news-spam = Pozwól na wysyłanie ci nowości i aktualizacji.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Podpis bota 🧡
    *[false] ⚪ Podpis bota 🧡
}
desc-bot-sign = Dodawaj podpis „Charlotte 🧡” do multimediów. Wyłączenie jest całkowicie darmowe.

btn-tips = { $is_enabled ->
    [true] 🟢 Podpowiedzi
    *[false] ⚪ Podpowiedzi
}
desc-tips = Czasem po pobraniu pokazywać krótką podpowiedź o tym, co potrafię. Sama zniknie po minucie.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Linki w tekście
    *[false] ⚪ Linki w tekście
}
desc-detect-links-anywhere = Reaguj na linki wewnątrz wiadomości. Po wyłączeniu odpowiem tylko na wiadomości, które są samym linkiem.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Tryb prosty
    *[false] ⚪ Tryb prosty
}
desc-simple =
    Prosty interfejs YouTube:
    Włączony — tylko dwa przyciski (Wideo lub Audio), pobieranie w najlepszej jakości do 100 MB (do 1 GB dla Sponsorów).
    Wyłączony — wybór rozdzielczości, przycinanie wideo (dla Sponsorów).

btn-youtube-ui-mode = Interfejs YouTube
yt-ui-mode-simple = Prosty
yt-ui-mode-balance = Zbalansowany
yt-ui-mode-advanced = Zaawansowany
desc-youtube-ui-mode =
    Wybierz styl interfejsu do pobierania z YouTube:

    • Prosty — 2 przyciski (Wideo / Audio), pobieranie jednym kliknięciem.
    • Zbalansowany — przyciski najlepszych jakości jednym kliknięciem + dostęp do zaawansowanych ustawień.
    • Zaawansowany — wybór dowolnej jakości, ścieżki dźwiękowej i przycinanie wideo (Trim).

btn-experimental = 🧪 Nowe funkcje
desc-experimental-features =
    Funkcje eksperymentalne działają tylko w nowszych oficjalnych aplikacjach Telegrama i mogą działać niestabilnie w starszych lub nieoficjalnych klientach.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Widoczne tylko dla ciebie
    *[false] ⚪ Widoczne tylko dla ciebie
}
desc-ephemeral-messages = Wiadomości serwisowe w grupach widzisz tylko ty. Gdy wyłączone — wysyłam zwykłe wiadomości z automatycznym usuwaniem.
btn-chat-banned-users = 🚫 Lista zablokowanych
desc-chat-banned-users = Zarządzaj użytkownikami zablokowanymi na tym czacie.
cban-usage = Podaj ID użytkownika lub odpowiedz na jego wiadomość: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Nie możesz zablokować samego siebie.
cban-cannot-ban-admin = Nie możesz zablokować administratora czatu.
cban-cannot-ban-bot = Nie możesz zablokować bota.
cban-success = Użytkownik <code>{ $user_id }</code> został zablokowany na tym czacie.
cban-already-banned = Użytkownik <code>{ $user_id }</code> jest już zablokowany na tym czacie.
cunban-usage = Podaj ID użytkownika lub odpowiedz na jego wiadomość: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = Użytkownik <code>{ $user_id }</code> nie jest zablokowany na tym czacie.
cunban-success = Użytkownik <code>{ $user_id }</code> został odblokowany na tym czacie.
cbanlist-empty = Brak zablokowanych użytkowników na tym czacie.
cbanlist-title = <b>Lista zablokowanych na czacie:</b>
btn-unban-user = ❌ Odblokuj { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlisty
watch-btn-on = 🔔 Obserwuj playlistę
watch-btn-off = 🔕 Nie obserwuj
watch-btn-all = ⬇️ Pobierz wszystkie
watch-on = Obserwuję! Gdy pojawi się nowy utwór, przyślę go tutaj. Sprawdzam kilka razy dziennie.
watch-off = Nie obserwuję już tej playlisty.
watch-limit = Liczba obserwowanych playlist to już { $limit }, więcej się nie da. Zbędne możesz usunąć w /settings
watch-limit-free = Liczba obserwowanych playlist to już { $limit }. Sponsorzy mogą mieć ich { $sponsor }. Zbędne możesz usunąć w /settings
watch-expired = Ten przycisk jest już nieaktualny. Wyślij mi link do playlisty jeszcze raz.
watch-new = 🔔 Nowość na playliście { $title }
watch-many = 🔔 Nowe utwory na playliście { $title }: { $count }. Pobrać je?
watch-gone = Playlista { $title } już się nie otwiera: została usunięta albo ukryta. Przestałam ją obserwować.
watch-nothing = Te utwory są już pobrane albo nie ma ich już na playliście.
watch-list =
    🔔 Obserwowane playlisty: { $count } z { $limit }. Nowe utwory przysyłam tutaj.

    Naciśnij playlistę, żeby przestać ją obserwować.
watch-list-empty =
    🔔 Na razie nie obserwuję żadnej playlisty.

    Dodaj playlistę przyciskiem poniżej: nie pobiorę jej, przyślę tylko nowe utwory. Limit playlist: { $limit }.
watch-btn-add = ➕ Dodaj playlistę
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Odpowiedz na tę wiadomość linkiem do playlisty.
watch-added = 🔔 Obserwuję playlistę { $title }! Liczba utworów teraz: { $count }.
watch-not-playlist = To nie jest link do playlisty. Umiem obserwować playlisty z Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
