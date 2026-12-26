# Развёртка

`compose.yml` поднимает всё: бота, движок (`engine`), его очередь
(`engine-queue`), шлюз (`gateway`), два туннеля (`wg-1`, `wg-2`), `bgutil`, базу
с бэкапом и локальный Telegram API. `compose.dev.yml` — отличия для тестового бота. Бот собирается
на месте из git, движок и Egress скачиваются готовыми образами. Старых `media-core`, `lossless-core` и отдельного
`egress-gateway` больше нет.

## Что сохраняется

| Что | Где лежит | Что сделать |
|---|---|---|
| Токены бота, база, Apple Music, Pixiv | `.env` | ничего |
| Cookies YouTube, Instagram, Reddit | `storage/cookies/<сервис>/` | ничего; сгоревшие заменить |
| База и кэш бота | тома `postgres-data`, `redis-data` | ничего, имена прежние |
| Туннели | `secrets/wireguard-1.conf`, `-2.conf` | один раз `scripts/setup-engine.sh` |
| Cookies TikTok и Douyin | `storage/cookies/` | движок их не использует |
| Сессия X (`AUTH_TOKEN`, `CSRF_TOKEN`) | `.env` | сейчас не используется, X работает как гость |

`APPLEMUSIC_DEV_TOKEN` обязателен: без него движок не запустится. Без Apple Music
поставь `"applemusic_enabled": false` в `engine/engine.json`.

Логи и графики выключены. Чтобы они продолжали работать на сервере, добавь в
`.env` строку `COMPOSE_PROFILES=monitoring`. Ещё есть `host-metrics`,
`database-metrics` и `alerting`, через запятую.

## Локально, с тестовым ботом

```sh
scripts/setup-engine.sh ~/Downloads/tun-baed-2.conf ~/Downloads/route64-tunnel-57493.conf
./scripts/dev-compose.sh up -d --build --remove-orphans
./scripts/dev-compose.sh logs -f charlotte engine
```

Пока образы не опубликованы, их надо собрать из соседних репозиториев
(`charlotte-engine`, `charlotte-engine/deploy/bgutil`, `charlotte-egress`,
`charlotte-egress/deploy/wireproxy`) под именами из `compose.yml`.

## VPS, первый раз

1. Опубликовать `charlotte-engine` и `charlotte-egress`: CI выложит образы.
2. На сервере войти в реестр: `docker login ghcr.io`.
3. Остановить туннели на Mac. Один ключ WireGuard нельзя держать на двух машинах.
4. Скопировать два файла туннелей на сервер и запустить `scripts/setup-engine.sh`.
5. Очистить `storage/temp` от файлов старых сервисов: новые версии их не трогают.
6. Запустить `scripts/deploy.sh`. Контейнеры старых сервисов он удалит сам, тома и
   `storage` не тронет.
7. Старый проект `egress` остановить отдельно, когда бот заработает.

Дальше обновления: `scripts/deploy.sh` на сервере (сам делает `git pull` и сборку) или
GitHub, Actions, «Deploy». Для второго нужны секреты `VPS_HOST`, `VPS_USER`,
`VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_APP_DIR`.

Откат бота: `git checkout <коммит>` и `docker compose up -d --build charlotte`.
Откат движка или Egress: закрепить `ENGINE_IMAGE` или `EGRESS_IMAGE` в `.env`.

Для скачивания через inline в BotFather нужны `/setinline` и `/setinlinefeedback` на 100%.

## Чеклист в Telegram

Ссылки
- [ ] YouTube: видео, Shorts, только звук, обрезка, «как документ», файл больше 50 МБ
- [ ] Instagram: фото, карусель целиком, Reels, ссылка `share/`
- [ ] Instagram: пост только для вошедших: спонсору приходит, обычному отказ
- [ ] TikTok: видео, фото с музыкой, короткая ссылка `vm.tiktok.com`
- [ ] Douyin: видео и короткая ссылка
- [ ] X: фото, несколько видео, цитата
- [ ] Pinterest: фото, видео, `pin.it`
- [ ] Reddit: картинка, видео, галерея (нужны cookies)
- [ ] Pixiv: обычная работа; 18+ спонсору в разрешённом чате; отказ остальным
- [ ] Spotify, Apple Music, Deezer, SoundCloud, YouTube Music: трек с обложкой
- [ ] Альбом и плейлист в каждом музыкальном сервисе, который их поддерживает

Поведение
- [ ] Повторная ссылка приходит сразу, из кэша
- [ ] Видео больше 50 МБ: скачать обычным, включить «без сжатия», прислать ту же ссылку: приходит документ. И наоборот. На сервере проверить первым: там свой Telegram API
- [ ] Пост из аккаунта Instagram второй раз скачивается заново, а не берётся из кэша
- [ ] Прислать 5 ссылок подряд: все скачаются по очереди
- [ ] `/cancel` посреди загрузки и посреди плейлиста: один ответ, а не два
- [ ] Остановить `engine` и прислать ссылку: человеку понятный ответ, админу одно уведомление
- [ ] Остановить `engine` посреди плейлиста: он прекращается после трёх ошибок подряд
- [ ] Удалённый пост: понятная ошибка, админу лишнего не приходит
- [ ] Ссылка в группе, запрет плейлистов и 18+ в настройках чата
- [ ] Инлайн со ссылкой: видео появляется на месте заготовки, повтор сразу из кэша, у карусели есть кнопка в личку
- [ ] Ссылка внутри текста: настройка включена и выключена, в личке и в группе
- [ ] Инлайн-поиск, `/save`, `/saves`, `/settings`, `/report`
- [ ] Платная загрузка YouTube: доставка и возврат при ошибке
- [ ] Перезапуск `engine` посреди загрузки: файл всё равно приходит
- [ ] После всего в `storage/temp` пусто
