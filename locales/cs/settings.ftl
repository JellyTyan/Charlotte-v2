settings-welcome = Ahoj! Tady si můžeš všechno nastavit podle sebe, udělej si pohodlí.
settings-back = 🔙 Zpět
settings-title = Nastavení
settings-no-permission = Jejda, nemáš oprávnění měnit toto nastavení.
settings-saved = Nastavení aktualizováno! ✨
settings-no-allowed-groups = Toto nastavení není dostupné ve skupinách, promiň.
settings-no-allowed-dm = Toto nastavení nelze měnit v soukromých zprávách.

btn-language = Jazyk
btn-title-language = Popisky
btn-blocked-services = Blokování služeb

btn-send-raw = { $is_enabled ->
    [true] 🟢 Jako soubor
    *[false] ⚪ Jako soubor
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Přebaly
    *[false] ⚪ Přebaly
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Reakce
    *[false] ⚪ Reakce
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Drzejší režim
    *[false] ⚪ Drzejší režim
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Překlad
    *[false] ⚪ Překlad
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Popisky
    *[false] ⚪ Popisky
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Upozornění
    *[false] ⚪ Upozornění
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlisty
    *[false] ⚪ Playlisty
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Budu posílat média jako soubory — to zachová nejvyšší kvalitu.
desc-send-music-covers = Připojím přebal alba ke každé skladbě.
desc-send-reactions = Budu dávat emoji reakce, abys viděl(a) postup.
desc-negativity-mode = V reakcích budu používat o něco drzejší emoji.
desc-send-notifications = Vypni, pokud chceš dostávat média potichu.
desc-auto-caption = Sama zkontroluji a přidám popis k médiím.
desc-auto-translate-titles = Přeložím popisy videí do tvého jazyka.
desc-allow-playlists = Stáhnu celé playlisty — opatrně s tím.
desc-allow-nsfw = Povolit NSFW obsah v tomto chatu.
desc-lossless-mode = Pokusím se najít bezztrátovou verzi skladby. Neslibuji však, že to vyjde. Pokud se v Telegramu na Macu nepřehraje, stáhni si soubor a otevři ho v jiném přehrávači.

setting-status-changed = { $is_enabled ->
    [true] Zapnula jsem *{ $setting_name }*!
    *[false] Vypnula jsem *{ $setting_name }*.
}

pick-language = Vyber jazyk 🌍
pick-title-language = Vyber jazyk pro popisky
language-changed = Teď mluvím v jazyce *{ $language }*!
language-updated = Jazyk aktualizován.
title-language-changed = Popisy teď budou v jazyce *{ $language }*.
title-language-updated = Jazyk popisků aktualizován.
setting-updated = Hotovo, aktualizováno.
invalid-setting = Hmm, toto nastavení neznám.
error-updating = Nepodařilo se aktualizovat, promiň. Zkusíme to znovu?
enabled = zapnuto
disabled = vypnuto
enable = Zapnout
disable = Vypnout
back = Zpět
service-status-changed = Služba { $service } je teď { $status }.
blocked = zablokována
unblocked = odblokována
settings-not-found = Tato nastavení nemohu najít.
no-permission-service = Nemáš oprávnění měnit tato nastavení.
error-service-status = Nepodařilo se aktualizovat stav služby, promiň.
current-status = Současný stav: { $status }

btn-configure-services = ⚙️ Nastavení služeb
settings-select-service = Vyber službu k nastavení:
settings-service-title = **Nastavení { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Bezztrátově (LOSSLESS)
    *[false] ⚪ Bezztrátově (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Služba
    *[false] ⚪ Služba
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Odběr zpráv
    *[false] ⚪ Odběr zpráv
}
desc-news-spam = Povolit zasílání novinek a aktualizací.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Podpis bota 🧡
    *[false] ⚪ Podpis bota 🧡
}
desc-bot-sign = Přidávat podpis „Charlotte 🧡“ k médiím. Vypnutí je zcela zdarma.

btn-tips = { $is_enabled ->
    [true] 🟢 Tipy
    *[false] ⚪ Tipy
}
desc-tips = Občas po stažení ukázat krátký tip, co umím. Za minutu sám zmizí.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Odkazy v textu
    *[false] ⚪ Odkazy v textu
}
desc-detect-links-anywhere = Reagovat na odkazy uvnitř zprávy. Pokud to vypneš, odpovím jen na zprávy, které jsou samotným odkazem.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Jednoduchý režim
    *[false] ⚪ Jednoduchý režim
}
desc-simple =
    Jednoduché rozhraní YouTube:
    Zapnuto — pouze dvě tlačítka (Video nebo Audio), stahování v nejvyšší kvalitě do 100 MB (až 1 GB pro Sponzory).
    Vypnuto — výběr rozlišení, ořezání videa (pro Sponzory).

btn-youtube-ui-mode = Rozhraní YouTube
yt-ui-mode-simple = Jednoduché
yt-ui-mode-balance = Vyvážené
yt-ui-mode-advanced = Pokročilé
desc-youtube-ui-mode =
    Vyber styl rozhraní pro stahování z YouTube:

    • Jednoduché — 2 tlačítka (Video / Audio), stahování jedním kliknutím.
    • Vyvážené — tlačítka nejlepších kvalit na jedno kliknutí + přístup k pokročilému nastavení.
    • Pokročilé — výběr libovolné kvality, zvukové stopy a ořezání videa (Trim).

btn-experimental = 🧪 Nové funkce
desc-experimental-features =
    Experimentální funkce fungují pouze v novějších oficiálních aplikacích Telegramu a ve starších nebo alternativních klientech se mohou chovat nestabilně.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Vidíš jen ty
    *[false] ⚪ Vidíš jen ty
}
desc-ephemeral-messages = Servisní zprávy ve skupinách uvidíš jen ty. Při vypnutí posílám běžné automaticky mazané zprávy.
btn-chat-banned-users = 🚫 Seznam blokovaných
desc-chat-banned-users = Správa uživatelů blokovaných v tomto chatu.
cban-usage = Zadej ID uživatele nebo odpověz na jeho zprávu: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Nemůžeš zablokovat sám sebe.
cban-cannot-ban-admin = Správce chatu nelze zablokovat.
cban-cannot-ban-bot = Bota nelze zablokovat.
cban-success = Uživatel <code>{ $user_id }</code> byl v tomto chatu zablokován.
cban-already-banned = Uživatel <code>{ $user_id }</code> je v tomto chatu již zablokován.
cunban-usage = Zadej ID uživatele nebo odpověz na jeho zprávu: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = Uživatel <code>{ $user_id }</code> není v tomto chatu zablokován.
cunban-success = Uživatel <code>{ $user_id }</code> byl v tomto chatu odblokován.
cbanlist-empty = V tomto chatu nejsou žádní zablokovaní uživatelé.
cbanlist-title = <b>Seznam blokovaných v chatu:</b>
btn-unban-user = ❌ Odblokovat { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlisty
watch-btn-on = 🔔 Sledovat playlist
watch-btn-off = 🔕 Nesledovat
watch-btn-all = ⬇️ Stáhnout vše
watch-on = Sleduji! Jakmile se objeví nová skladba, pošlu ji sem. Kontroluji několikrát denně.
watch-off = Tento playlist už nesleduji.
watch-limit = Počet sledovaných playlistů je už { $limit }, to je maximum. Nepotřebné můžeš odebrat v /settings
watch-limit-free = Počet sledovaných playlistů je už { $limit }. Sponzoři jich mohou mít { $sponsor }. Nepotřebné můžeš odebrat v /settings
watch-expired = Tohle tlačítko je už zastaralé. Pošli mi odkaz na playlist znovu.
watch-new = 🔔 Novinka v playlistu { $title }
watch-many = 🔔 Nové skladby v playlistu { $title }: { $count }. Stáhnout je?
watch-gone = Playlist { $title } už se neotevírá: byl smazán nebo skryt. Přestala jsem ho sledovat.
watch-nothing = Tyto skladby už jsou stažené, nebo už v playlistu nejsou.
watch-list =
    🔔 Sledované playlisty: { $count } z { $limit }. Nové skladby posílám sem.

    Klepnutím na playlist ho přestaneš sledovat.
watch-list-empty =
    🔔 Zatím nesleduji žádný playlist.

    Přidej playlist tlačítkem níže: stahovat ho nebudu, pošlu jen nové skladby. Limit playlistů: { $limit }.
watch-btn-add = ➕ Přidat playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Odpověz na tuto zprávu odkazem na playlist.
watch-added = 🔔 Sleduji playlist { $title }! Počet skladeb teď: { $count }.
watch-not-playlist = Tohle není odkaz na playlist. Umím sledovat playlisty z Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
