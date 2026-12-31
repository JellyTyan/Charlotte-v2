msg-hello =
    ¡Hola! 👋
    Me alegra verte, { $name }.
    Escribe _/help_ si tienes dudas sobre algo.
    Date una vuelta por @charlottesbasement — ahí comparto novedades y detallitos.

msg-help =
    Esto es todo lo que sé hacer:
      /start — Menú principal
      /help — Ayuda e información
      /settings — Ajustes
      /saves — Mi biblioteca
      /playlists — Listas que sigo
      /copy — Copiar multimedia al portapapeles
      /support — Apoyar el proyecto
      /cancel — Cancelar descarga

    <b>Plataformas compatibles</b> <i>(toca para desplegar)</i>:
    <blockquote expandable>
    <b>Música:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Encontraré la pista, la portada y todas las etiquetas.</i>

    <b>Vídeo:</b>
      • YouTube (vídeos, shorts, audio de hasta 100 MB, ⭐ 1 GB para Patrocinadores)
      • TikTok (vídeos y fotos)
      • Douyin (vídeos y fotos)
      • Instagram (reels y publicaciones)
      • Twitter / X (vídeos e imágenes)
      • Reddit (todo el contenido multimedia de las publicaciones)

    <b>Arte:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Directamente en cualquier chat:</b>
    { inline-rules }
    <i>Para guardar contenido que te envié en tu biblioteca, respóndele con <code>/save &lt;nombre&gt;</code>.</i>

    Solo mándame un enlace y me encargo de todo.

processing = Un segundo, ya me pongo a ello... ⏳
added-to-queue = Te añadí a la cola, tienes a { $count } por delante.
starting-download = ¡Empiezo a descargar! 🚀
invalid-callback = Vaya, este botón ya no funciona, lo siento.
url-expired = Ese enlace ya caducó — ¿me mandas uno nuevo?
setting-changed = ¡Listo! *{ $setting }*: { $status }
premium-granted = ¡Genial, te dieron un patrocinio gratis! Descarga cuanto quieras 🎉


# System & Payment
service-disabled = Este servicio está desactivado temporalmente, perdona. Prueba un poco más tarde.
support-invoice-title = Donar { $amount } ⭐
support-invoice-desc = ¡Apoya el desarrollo de Charlotte!
support-success = Muchísimas gracias por tu apoyo 🧡
support-invalid-amount = La cantidad debe ser entre 1 y 100 000 Estrellas. Prueba otra vez:
support-invalid-number = Introduce un número entre 1 y 100 000, por favor:
payment-invalid-data = Error: datos de pago no válidos.
payment-invalid-format = Error: formato de datos incorrecto.
payment-link-expired = Error: el enlace caducó. Inténtalo de nuevo.
payment-success-download = ¡Gracias por tu apoyo! Empiezo a descargar...
payment-error-refund = Algo salió mal al procesar. Te reembolsé las Estrellas...
premium-expired = Tu patrocinio terminó. Puedes renovarlo cuando quieras 🌟
bot-ad-disable-alert = Desactivar los anuncios del bot requiere Patrocinio activo (100 Estrellas).
download-failed-refund = No pude descargarlo, lo siento. Te devolví las Estrellas.
not-your-request = Esta solicitud no es tuya.
action-cancelled = Cancelado.
banned-global = Tienes un bloqueo global.
banned-chat = Tienes un bloqueo en este chat.
too-many-requests = Demasiadas peticiones seguidas, espera un poquito.
menu-not-yours = Este menú no es para ti, lo siento.
general-error = Vaya, algo salió mal. ¿Lo intentas más tarde?
btn-close = ✕ Cerrar

# YouTube Trim
yt-trim-sponsor-only = El recorte de vídeo solo está disponible para Patrocinadores.
yt-trim-ask-range = Envía el rango de tiempo a recortar, por ejemplo <code>1:20-2:45</code> o <code>90-165</code>. ¿Necesitas precisión de milisegundos? Añádelos tras una coma: <code>1:20,250-1:22,5</code>
yt-trim-processing = Recortando el clip, espera un momentito...
yt-trim-out-of-bounds = Ese rango se pasa de la duración del vídeo ({ $duration }). ¿Pruebas otra vez?
yt-btn-full = 🎬 Vídeo completo
yt-btn-trim-locked = ★ Recorte
yt-btn-cancel = Cancelar
yt-ask-quality = Elige la calidad:
yt-btn-video = Descargar vídeo
yt-btn-audio = Descargar audio
yt-btn-continue = Siguiente
yt-btn-advanced = Ajustes avanzados
yt-btn-trim = Recorte
yt-btn-trim-active = ✓ Recorte
yt-btn-back = Atrás
yt-label-channel = Canal: { $uploader }
yt-label-duration = Duración: { $duration }

btn-add-group = ➕ Añadir al grupo
btn-my-settings = ⚙️ Mis ajustes
already-downloading = Ya estoy descargando algo para ti, espera un momento 🐾


# Errors
error-invalid-url = Vaya, hay algo raro con este enlace 🥺
error-private-content = Lo siento, esto es privado — no puedo llegar hasta ahí.
error-login-required = Esto solo se ve con una cuenta iniciada, y yo entro sin cuenta, lo siento.
error-nsfw-sponsor-only = Esto es +18, solo se lo envío a los Patrocinadores.
error-nsfw-disabled = En este chat el contenido +18 está desactivado. Se puede activar en /settings.
error-large-file = El archivo es demasiado grande: puedo enviar hasta 100 MB, o hasta 1 GB para Patrocinadores 😔
error-not-allowed = Lo siento, esta función está desactivada en los ajustes de este chat.
error-internal = Vaya, algo se rompió por dentro... ¿Podrías probar un poco más tarde?
error-not-found = Busqué por todos lados pero no encontré nada en este enlace. ¿Seguro que no se borró?
error-track-not-found = Encontré la canción, pero no hay de dónde descargarla, lo siento 🥺
error-region-restricted = Lo siento, este contenido está bloqueado en mi región — no puedo acceder a él.
error-age-restricted = Esto es contenido para mayores de 18 y no tengo acceso, perdón 🙈
error-download-canceled = De acuerdo, detuve la descarga.
error-generic = Vaya, algo salió mal, perdona.
error-not-supported = Todavía no sé descargar este tipo de enlace, perdona. ¿Quizá es una página y no el archivo en sí?
error-rate-limited = El servicio me pide que espere un poco. ¿Lo intentas en un minutito?
error-queue-full = Ya tengo demasiados enlaces en cola. ¿Me envías este otra vez un poco más tarde?
error-preview-only = Solo pude descargar una vista previa de 30 segundos, no la canción entera, lo siento.

download-cancel = ¡Cancelando! Ya lo detuve.
download-no-found = Mmm, aquí no hay nada que cancelar.
downloading-tracks = Recopilando pistas...
download-stats = Listo: { $success } descargadas, fallaron { $failed }.
all-tracks-success = ¡Se descargaron todas las pistas, qué bien! 🎉
total-tracks = Pistas en total: { $count }
release-date = Lanzamiento: { $date }
year = Año: { $year }
playlist-stopped = Descarga de lista de reproducción detenida.
skipped-track = Pista omitida: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Esta función es solo para Patrocinadores, ¡lo siento!

# Sponsor & Support
support-text =
    Charlotte es un proyecto hecho con mucho cariño y dedicación. Te ayudo a guardar y descargar multimedia sin anuncios ni limitaciones.

    Los servidores cuestan unos 12€ al mes y se pagan de mi propio bolsillo. El bot siempre será gratuito y abierto para todos.

    <b>Ventajas del patrocinio:</b>
    • YouTube: vídeos de hasta 1 GB en vez de 100 MB
    • YouTube: TOPICH, máxima calidad como archivo original
    • YouTube: recortar vídeos antes de enviarlos
    • Instagram y TikTok en la mejor calidad
    • Multimedia NSFW de Twitter, Reddit y Pixiv
    • Hasta 1000 guardados en vez de 200

    <b>Cómo se suman las Estrellas:</b>
    Todas las Estrellas que envías van a tu hucha, aunque sean 10 o 50. Cada 100 ⭐ dan 30 días de patrocinio, y si ya está activo, los días se suman a tu plazo actual. Con cualquier donación tu nombre aparece en el muro de agradecimientos.{ $status }

    Cualquier apoyo significa muchísimo para mí, gracias por estar aquí ⭐

support-status-lifetime =
    ⭐ <b>Tu estado:</b> Patrocinador (de por vida) 🌟

support-status-active =
    ⭐ <b>Tu estado:</b> Patrocinador (hasta { $date })
    En la hucha: { $progress }/100 ⭐ para la próxima renovación

support-status-progress =
    ⭐ En la hucha: { $progress }/100 ⭐ para el patrocinio

support-btn-sponsor = ⭐ Patrocinio de 30 días (100 ⭐)
support-btn-coffee = ☕ Invitar a un café
support-btn-stars = ⭐ Enviar Estrellas
support-btn-supporters = 🤍 Muro de agradecimientos
support-btn-back = 🔙 Atrás

support-wall-empty =
    <b>Muro de agradecimientos</b>

    Aún no hay nadie por aquí. Pero puedes ser la primera persona en apoyarme y salir en esta lista ⭐

support-wall-text =
    <b>Muro de agradecimientos</b>

    Muchísimas gracias a todos los que me ayudan a seguir funcionando y mejorando:

    { $supporters }

    Vuestro apoyo significa muchísimo ⭐

support-choose-stars = Elige cuántas Estrellas quieres enviar para apoyar:
support-stars-ten = ⭐ 10 Estrellas
support-stars-fifty = ⭐ 50 Estrellas
support-stars-hundred = ⭐ 100 Estrellas
support-stars-custom = ✏️ Otra cantidad

support-custom-prompt = Escribe cuántas Estrellas quieres enviar (de 1 a 100 000):

support-success-sponsor =
    ¡Muchísimas gracias por las { $stars } ⭐!
    ¡Patrocinio activado por { $days } días (hasta { $date })! Se añadió tu nombre al muro de agradecimientos ⭐

support-success-tip =
    ¡Muchísimas gracias por las { $stars } ⭐!
    ¡Tu apoyo vale un montón! En la hucha: { $progress }/100 ⭐ para el patrocinio ⭐

# Report command
report-reply-required = Responde con <code>/report</code> al mensaje mío con el que hubo algún problema.
report-not-bot-message = Este comando solo funciona respondiendo a mis mensajes 🐾
report-success = ¡Gracias por avisarme! Le pasé todo al desarrollador y lo revisaremos pronto 🧡
error-send-failed = Uy, Telegram no aceptó este archivo. ¿Lo intentas otra vez?
error-no-media-rights = Uy, aquí no me dejan enviar archivos. Pide a los admins que me den permiso, y mientras tanto te lo puedo mandar por privado.
btn-get-in-dm = 📩 Recibir por privado
dm-expired = Uy, ya no recuerdo qué era esto, pasó demasiado tiempo. ¿Me mandas el enlace otra vez?
yt-trim-invalid-format = No reconocí ese formato. Usa INICIO-FIN, como <code>1:30-2:45</code>, y los milisegundos tras una coma: <code>1:30,250-2:45</code>. ¿Quieres intentarlo de nuevo?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Estoy en la cola, enseguida llego a tu enlace...
status-retrying-1 = A la primera no salió, lo intento otra vez...
status-retrying-access-denied-1 = El servicio no me deja pasar. Iré a quejarme, pero antes lo intento una vez más...
status-retrying-access-denied-2 = Cerraron el acceso, busco otra forma...
status-retrying-rate-limited-1 = El servicio me pide esperar, me callo un momento y vuelvo a intentarlo...
status-downloading-1 = Descargando, tardará un momento...
status-processing-1 = Descargado, solo falta armar el archivo...

# Tips after a download, see utils/tips.py
tip-share = Puedes enviar mis fotos y vídeos recientes a cualquier chat: empieza un mensaje con <code>@{ $bot_username }</code> y elige un archivo.
tip-save = ¿Quieres tener un archivo a mano? Respóndele con <code>/save nombre</code> y búscalo luego en /saves.
tip-groups = Puedes añadirme a un grupo: enviad enlaces allí y mandaré los archivos a todos.
tip-playlist = Puedes enviar el enlace de un álbum o una playlist entera, no solo de una canción.
tip-caption = Puedo añadir a las publicaciones el texto del autor e incluso traducirlo. Se activa para cada servicio en /settings.
tip-raw = Puedo enviar las imágenes de X, Pinterest y Pixiv como archivo, sin compresión. Se activa en /settings.
tip-yt-audio = De YouTube puedes llevarte solo el sonido: elige audio en el menú bajo el enlace.
tip-yt-quality = ¿Quieres elegir la calidad de los vídeos de YouTube? Cambia el estilo del menú en /settings, sección YouTube.
tip-yt-trim = Como patrocinador, puedes recortar vídeos de YouTube. Activa el menú avanzado en /settings.
tip-lossless = Puedo buscar una versión sin pérdida de una canción. Se activa en /settings, aunque no siempre la encuentro.
tip-covers = Puedo enviar la portada de la canción en un archivo aparte. Se activa en /settings.
tip-cancel = ¿La playlist es demasiado larga? <code>/cancel</code> detiene la descarga.
tip-report = ¿Algo va mal con un archivo? Respóndele con <code>/report</code> y avisaré al desarrollador.
tip-silent = Puedo enviar los archivos sin sonido de notificación. Desactiva las notificaciones en /settings.
tips-btn-share = 📤 Enviar a otro chat
tips-btn-off = 🔕 No mostrar
tips-off = Consejos desactivados. Puedes volver a activarlos en /settings
