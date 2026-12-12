# Charlotte: контракт метрик core и gateway, v1

Дата: 2026-12-12. Это предлагаемый контракт для реализации в отдельных репозиториях, а не описание их текущего API. Из Charlotte известны HTTP enqueue/status/cancel, Redis-результаты и gateway API 8088/SOCKS 1088; внутренние очереди, движки, маршруты и устройство пулов не проверены. Если понятия в сервисе нет, опциональную метрику не экспортировать. Нельзя менять семантику существующих бизнес-операций ради метрик.

## 1. Транспорт и безопасность (MUST)

- В каждом сервисе `METRICS_ENABLED=false` по умолчанию, `METRICS_ADDR=0.0.0.0:9108` при включении. Отдельный HTTP listener `GET /metrics` (Prometheus text 0.0.4 или согласованный OpenMetrics), 200 при корректном scrape. Не вешать на proxy/SOCKS listener и не публиковать порт на хосте. Не выполнять внешних запросов при scrape; снимать состояние из локальных counters/gauges. Использовать стандартный клиент Prometheus (Go: client_golang/promhttp, GoCollector и ProcessCollector), отдельный mux, ReadHeaderTimeout, WriteTimeout, корректный Shutdown.
- В production core на charlotte-net, gateway подключается к отдельной внешней сети `charlotte-gateway-metrics` (только Prometheus и gateway; DNS alias `gateway-metrics`), не расширять доступ Prometheus к egress-proxy. Gateway listener должен быть доступен только доверенным сетям; привязать к IP metrics-сети либо ограничить доступ на сетевом уровне, если у gateway есть другие интерфейсы. Не выставлять /metrics наружу через reverse proxy. DEV без метрик по умолчанию.
- `job`, `instance` добавляет Prometheus. Не добавлять одноимённые labels. `*_total` монотонный counter до рестарта; `*_seconds` duration, `*_bytes` bytes. Histogram классический, bucket кумулятивный. Измерять monotonic time. Собирать данные независимо от логирования.
- Никаких URL, hostnames назначения, IP, task/user/chat/account IDs, cookies, токенов, сырых ошибок, произвольных названий движков/прокси, файловых путей или request/trace ID в labels/HELP. Только фиксированные перечисления ниже. Не известное значение -> `other` (ошибка -> `unknown`). Не использовать labels `platform`+`route`+`engine`+`error` одновременно. Не экспортировать секреты даже в debug-build. Цель <= 5 000 samples/service, жёсткий scrape limit Charlotte 12 000. При необходимости — сокращать labels, а не поднимать лимит вслепую.
- Инициализировать нулём обязательные gauge и базовые counters для реально поддерживаемых платформ и конечного числа label combinations. Отсутствие серии не равно нулю. Не обнулять кумулятивные счётчики между scrape; после рестарта rate/increase учитывают reset. Если источник недоступен, не подставлять фиктивные нули.

## 2. Media-core и lossless-core

Один контракт, разные namespace: `media_core_` и `lossless_core_`. В таблице `P` означает соответствующий namespace без последнего `_`. Пример: `media_core_tasks_finished_total`.

### 2.1 Обязательные метрики

| Имя | Тип | Labels | Когда обновлять |
|---|---|---|---|
| `P_build_info` | Gauge=1 | `version` | Один релизный semver или `unknown`, не SHA на каждый запрос |
| `P_tasks_accepted_total` | Counter | `platform` | Только после успешного принятия новой задачи; повторный enqueue с тем же ID не увеличивает |
| `P_tasks_rejected_total` | Counter | `reason` | Отказ до принятия (`capacity`, `invalid`, `unavailable`, `other`) |
| `P_tasks_finished_total` | Counter | `platform,outcome` | Ровно один раз при переходе логической задачи в терминальное состояние |
| `P_tasks_in_flight` | Gauge | `state` | `queued`, `running`, `retry_wait` (взаимоисключающие состояния, если реализованы); gauges локальных задач |
| `P_workers_capacity` | Gauge | — | Текущая конфигурация максимального числа одновременно выполняемых worker jobs |
| `P_queue_wait_duration_seconds` | Histogram | `platform` | От принятия до первого начала выполнения; повторное ожидание после retry сюда не записывать. Отмена до старта не наблюдается в этой histogram |
| `P_task_duration_seconds` | Histogram | `platform` | От принятия до терминального состояния, включает очередь и все retries; один Observe на принятую завершённую задачу |
| `P_task_errors_total` | Counter | `platform,error` | Только финальные outcome=error/timeout, один канонический код ошибки |
| `P_retry_attempts_total` | Counter | `platform,reason` | При фактическом старте повторной попытки, не при одном лишь планировании |
| `P_stage_duration_seconds` | Histogram | `stage` | Каждое выполнение этапа, включая неудачные попытки; без platform и outcome |
| `P_output_bytes_total` | Counter | `platform` | Фактический размер готовых выдаваемых медиа успешных задач, включая все файлы альбома; без промежуточных файлов, не считать кешированный файл как новые байты скачивания |
| `P_http_requests_total` | Counter | `operation,status_class` | Каждый HTTP ответ сервиса, включая ошибки до enqueue |
| `P_http_request_duration_seconds` | Histogram | `operation` | Время обработки HTTP запроса; не путать с временем задачи |

`platform`: `youtube`, `ytmusic`, `instagram`, `tiktok`, `twitter`, `reddit`, `pinterest`, `pixiv`, `douyin`, `spotify`, `apple_music`, `deezer`, `soundcloud`, `other`; aliases `x`->`twitter`, `applemusic`->`apple_music`. Использовать платформу исходного запроса, даже если lossless-core ищет альтернативный источник. Это общий список из Charlotte; каждый сервис поддерживает только свои платформы. `outcome`: `success`, `error`, `cancelled`, `timeout`. Успех — валидный финальный результат с доступными артефактами опубликован в предусмотренном контрактом хранилище; не просто окончание ffmpeg. Ошибка публикации, которую нельзя восстановить, — `error`. Переход в терминальное состояние CAS/under lock в том же механизме, что уже отвечает за жизненный цикл; метрика не является источником истины. Если процессы перезапускаются и восстановление незавершённых задач реализовано, не генерировать задним числом фиктивных наблюдений без исходного времени.

`error` (согласовано с TaskManager Charlotte): `not_found`, `login_required`, `private_media`, `nsfw_not_allowed`, `media_too_large`, `country_blocked`, `members_only`, `invalid_url`, `not_supported`, `preview_only`, `track_not_found`, `download_failed`, `rate_limited`, `internal_error`, `auth_expired`, `timeout`, `gateway_unavailable`, `result_publish_failed`, `unknown`. Не менять существующие API error codes; преобразовать в metric classifier. `reason` retry: `rate_limit`, `network`, `upstream`, `auth`, `gateway`, `other`. `stage`: `resolve`, `metadata`, `download`, `transcode`, `postprocess`, `publish`, `other`. Если pipeline содержит разные этапы, отобразить их на это перечисление, не выдумывать отсутствующие этапы. `operation`: `enqueue`, `status`, `cancel`, `metadata`, `health`, `other`; `/metrics` исключить. `status_class`: `2xx`, `3xx`, `4xx`, `5xx`, `other`.

Buckets (seconds; +Inf добавляет client library):
- `queue_wait_duration_seconds`, `task_duration_seconds`, `stage_duration_seconds`: 0.1, 0.5, 1, 2, 5, 10, 20, 30, 60, 120, 300, 600, 1200, 1800.
- `http_request_duration_seconds`: 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10.

Для `output_bytes_total` считать итоговые артефакты только при новой успешной публикации; если задача возвращает уже готовый cached result, не увеличивать. Это не число wire bytes. Не суммировать с gateway bytes. Если есть многопроцессная/персистентная очередь, `tasks_in_flight` — только задачи данной реплики; общую длину очереди публиковать отдельно единственным владельцем, иначе сумма по instance завышает значение. Если невозможно измерить локально, документировать это до интеграции.

### 2.2 Диагностические метрики (SHOULD, при наличии подсистемы)

| Имя | Тип | Labels | Семантика |
|---|---|---|---|
| `P_cache_requests_total` | Counter | `kind,outcome` | `kind=metadata,result,other`; `outcome=hit,miss,error` |
| `P_upstream_attempts_total` | Counter | `platform,outcome` | Фактическая внешняя попытка, включая retry (`success,error,timeout,rate_limited,auth_expired,cancelled`) |
| `P_upstream_duration_seconds` | Histogram | `platform` | Длительность каждой внешней попытки; длинные buckets выше |
| `P_route_attempts_total` | Counter | `route,outcome` | Попытка через `primary,ipv4,ipv6,gateway,direct,other`; не дублировать одну попытку из-за вложенных вызовов |
| `P_route_fallbacks_total` | Counter | `from_route,to_route` | Фактическое переключение на другую категорию маршрута |
| `P_engine_attempts_total` | Counter | `engine,outcome` | `native,yt_dlp,ffmpeg,other`; нормализовать реальные имена, не копировать командную строку |
| `P_auth_accounts` | Gauge | `platform,state` | `available,cooldown,expired,unknown`, только если есть реальный пул; агрегированные количества без ID |
| `P_auth_attempts_total` | Counter | `platform,mode,outcome` | `mode=anonymous,account,other`; `outcome=success,expired,rate_limited,error` |
| `P_result_publish_total` | Counter | `outcome` | `success,error`, каждая попытка публикации результата |
| `P_download_bytes_total` | Counter | `platform` | Байты, реально прочитанные из upstream при download (включая неудачные/повторные попытки); агрегировать порциями/в конце, не на каждый байт |

Для lossless-core отдельно, если применимо: `lossless_core_resolution_total{source,outcome}` (counter, `source=apple_music,deezer,spotify,youtube,ytmusic,soundcloud,other`; `outcome=matched,not_found,error`), `lossless_core_tracks_output_total{quality}` (counter, `quality=lossless,lossy,unknown` по реально полученному файлу, не запросу), `lossless_core_quality_fallbacks_total{reason}` (counter, `unavailable,provider_error,other`). Не выдавать FLAC-контейнер за подтверждённое lossless происхождение: если происхождение неизвестно, `unknown`.

Для media-core дополнительно `media_core_output_items_total{kind}` (`video,photo,audio,other`), `media_core_ffmpeg_jobs_total{outcome}` (`success,error,cancelled,timeout`), `media_core_ffmpeg_active` (gauge). Не считать элементы альбома отдельными core tasks, если исходная очередь считает альбом одной задачей.

## 3. Egress gateway

Gateway обслуживает маршрутизацию и трафик, не скачивание как бизнес-задачу. `client` берётся исключительно из подтверждённой сервером личности (`media-core`, `lossless-core`, `other`); до успешной аутентификации `unknown`. `route` — заранее определённая стабильная категория из конфигурации `primary,ipv4,ipv6,direct,other`; конкретные провайдеры/выходы можно добавить согласованным фиксированным allowlist (без IP). Не доверять полям, присланным неаутентифицированным клиентом.

| Имя | Тип | Labels | Семантика |
|---|---|---|---|
| `egress_gateway_build_info` | Gauge=1 | `version` | Версия релиза |
| `egress_gateway_requests_total` | Counter | `client,operation,outcome` | Control-plane requests (`lease`, `release`, `status`, `other`; `success,denied,error,timeout`); если lease API отличается, адаптировать категорию |
| `egress_gateway_request_duration_seconds` | Histogram | `operation` | Время API-операции, не длительность туннеля |
| `egress_gateway_auth_total` | Counter | `protocol,outcome` | `protocol=api,socks,other`; `outcome=success,denied,error`; без клиентского ID до проверки |
| `egress_gateway_connections_opened_total` | Counter | `client,route,outcome` | Одна фактическая попытка установления upstream соединения (`success,error,timeout,cancelled`) |
| `egress_gateway_connect_duration_seconds` | Histogram | `route` | От старта dial до результата (успешного или нет) |
| `egress_gateway_connections_active` | Gauge | `client,route` | Установленные живые туннели; +1 после успешного dial, -1 при окончательном закрытии |
| `egress_gateway_connections_closed_total` | Counter | `reason` | `normal,client_closed,upstream_closed,timeout,error,shutdown,other`, один финал на туннель |
| `egress_gateway_connection_duration_seconds` | Histogram | `route` | От установления до закрытия, один Observe |
| `egress_gateway_bytes_total` | Counter | `client,route,direction` | `direction=upstream,downstream` (от клиента к upstream и обратно), фактически переданные байты, включая частичную передачу |
| `egress_gateway_route_errors_total` | Counter | `route,error` | Ошибка dial/relay (`dns,connect,timeout,tls,io,unavailable,other`); не логировать адрес |
| `egress_gateway_route_health` | Gauge | `route` | 1=прошла последняя реальная проверка; 0=не прошла; без проверки отсутствует |
| `egress_gateway_route_last_check_timestamp_seconds` | Gauge | `route` | Unix timestamp последней завершённой проверки здоровья, 0 до первой |

`requests_total` относится только к API, SOCKS dial учитывается в connections. Route errors могут включать relay после успешного dial и не совпадают с числом failed connection opens. `route_health` / last_check экспортировать только если действительно реализован health checker. Если есть маршруты с несколькими выходами, значение route_health определить явно (например, есть хотя бы один пригодный выход); не считать успешный HTTP запрос к control-plane проверкой внешнего интернета. Если есть пул lease: `egress_gateway_leases_active{client}`, `egress_gateway_route_slots{route,state}` (`available,in_use,cooldown` — только реальные состояния), `egress_gateway_route_switches_total{from_route,to_route}` опционально. Не создавать искусственную систему leases для метрик.

Buckets: API/dial — 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30, 60. Connection duration — 0.1, 1, 5, 10, 30, 60, 120, 300, 600, 1200, 1800, 3600. В relay суммировать `n` успешной передачи даже при `n>0 && err!=nil`; не складывать одновременно чтение и запись одного направления. Установить gauge lifecycle defer после успешного открытия; goroutines закрывают один туннель через общий once. Не выполнять новый dial при scrape.

## 4. PromQL и мониторинг

```
# 15m success fraction (только success/error/timeout; отмены исключены)
sum by (job) (rate({__name__=~"(media_core|lossless_core)_tasks_finished_total",outcome="success"}[15m]))
/ sum by (job) (rate({__name__=~"(media_core|lossless_core)_tasks_finished_total",outcome=~"success|error|timeout"}[15m]))
# p95, объединяем реплики одной платформы; только однородные buckets
histogram_quantile(0.95,sum by (job,platform,le) (rate({__name__=~"(media_core|lossless_core)_task_duration_seconds_bucket"}[15m])))
# gateway traffic bytes/sec
sum by (client,direction) (rate(egress_gateway_bytes_total[5m]))
```

При отсутствии трафика ratio = NaN, это не 100% и не 0% успеха. Для alert rate использовать min. число терминальных операций. Не считать пользовательские 404/приватные материалы инфраструктурными сбоями. Для core очередь сравнивать с capacity только при наличии наблюдений и отдельного лимита; рост очереди не всегда значит сбой. Начальные правила в Charlotte: configured target down >2m; >=5 технических финальных ошибок за 10m; >=5 ошибок/timeout gateway dial за 5m. Настроить после наблюдений.

## 5. Acceptance checklist (в каждом репозитории)

1. `METRICS_ENABLED=false`: listener не запущен; существующий API и gateway работают без изменений. True: запрос к внутреннему `:9108/metrics` возвращает HTTP 200 и проходит `promtool check metrics`. Shutdown освобождает listener.
2. Fake upstream / fake worker, без обращения к реальным аккаунтам: новая успешная задача, дубль enqueue, ошибка, retry→success, retry→error, queued cancel, running cancel, timeout, конкурентная отмена vs успешное завершение. Проверить ровно одно терминальное наблюдение на принятую задачу, нулевые gauges после drain, неотрицательные значения и суммарный histogram count. Проверить 2 параллельные задачи под `go test -race ./...` (если Go).
3. Проверка gateway: успешный SOCKS туннель через локальный тестовый сервер, отказ auth, отказ dial, тайм-аут, half-close, shutdown, частичная запись и многопоточное завершение. Сравнить wire bytes тестового payload с counters, gauge возвращается в 0. Не подключать реальные платные маршруты в CI.
4. Fuzz labels: неожиданный error/URL/IP/токен/имя аккаунта не появляется в exposition. Перечисления bounded, нагрузить повторными запросами с уникальными ID и убедиться, что число series не растёт вместе с ID. Проверить отсутствие секретов в логах метрик.
5. Проверка двух scrape до/после задачи; counters увеличились на ожидаемую величину, не сбрасываются после scrape. Health probes не выполняются при scrape, 95-й percentile не вычисляется внутри приложения.
6. Зафиксировать версии образов; перед активацией в Charlotte обновить core/gateway отдельно, проверить /metrics, затем включить scrape target. Проверить Grafana и реальную тестовую загрузку. Не менять существующие API, Redis namespace, gateway credentials или порядок fallback.

Источники по реализации: https://prometheus.io/docs/practices/instrumentation/ ; https://prometheus.io/docs/concepts/metric_types/ ; https://pkg.go.dev/github.com/prometheus/client_golang/prometheus/promhttp .
