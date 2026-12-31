msg-hello =
    Oi, { $name }! Que bom te ver.
    Se tiver alguma dúvida, manda _/help_.
    Passa lá no @charlottesbasement, onde compartilho notícias e outras coisinhas. 👋

msg-help =
    Olha só o que sei fazer:
      /start — Menu principal
      /help — Ajuda
      /settings — Configurações
      /saves — Minha biblioteca
      /playlists — Playlists que eu sigo
      /copy — Copiar mídia para a área de transferência
      /support — Apoiar o projeto
      /cancel — Cancelar download
    
    <b>Plataformas compatíveis</b> <i>(toca para expandir)</i>:
    <blockquote expandable>
    <b>Música:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Vou achar a música, a capa e todas as tags.</i>
    
    <b>Vídeo:</b>
      • YouTube (vídeos, Shorts, áudio até 100 MB, ⭐ 1 GB para apoiadores)
      • TikTok (vídeos e fotos)
      • Douyin (vídeos e fotos)
      • Instagram (Reels e posts)
      • Twitter / X (vídeos e imagens)
      • Reddit (todas as mídias dos posts)
    
    <b>Arte:</b>
      • Pixiv
      • Pinterest
    </blockquote>
    
    🔍 <b>Direto em qualquer chat:</b>
    { inline-rules }
    <i>Para salvar uma mídia que enviei na biblioteca, responde a ela com <code>/save &lt;nome&gt;</code>.</i>
    
    É só me mandar um link que eu cuido do resto.

processing = Só um segundinho, já estou cuidando disso... ⏳
added-to-queue = Coloquei você na fila, ainda tem { $count } na frente.
starting-download = Já vou começar a baixar! 🚀
invalid-callback = Ops, esse botão não funciona mais, desculpa.
url-expired = O link acabou expirando. Me manda um novo?
setting-changed = Prontinho! *{ $setting }*: { $status }
premium-granted = Oba, você virou apoiador de graça! Pode baixar à vontade. 🎉


# System & Payment
service-disabled = Esse serviço está desativado por enquanto, desculpa. Tenta mais tarde.
support-invoice-title = Doar { $amount } ⭐
support-invoice-desc = Apoia o desenvolvimento da Charlotte!
support-success = Muito obrigada pelo apoio. 🧡
support-invalid-amount = O valor precisa ficar entre 1 e 100.000 Estrelas. Tenta de novo:
support-invalid-number = Digita um número de 1 a 100.000, por favor:
payment-invalid-data = Ops, os dados do pagamento parecem estar errados.
payment-invalid-format = Ops, os dados vieram num formato que não reconheço.
payment-link-expired = O link expirou, desculpa. Tenta de novo.
payment-success-download = Obrigada pelo apoio! Já vou começar a baixar...
payment-error-refund = Não consegui processar o pedido, desculpa. Devolvi o valor...
premium-expired = Seu período de apoiador acabou. Você pode renovar quando quiser. 🌟
bot-ad-disable-alert = Para desativar a publicidade do bot, você precisa ter os benefícios de apoiador ativos (100 Estrelas).
download-failed-refund = Não consegui baixar, desculpa. Devolvi suas Estrelas.
not-your-request = Esse pedido não é seu.
action-cancelled = Cancelei.
banned-global = Seu acesso está bloqueado em todos os chats.
banned-chat = Seu acesso está bloqueado neste chat.
too-many-requests = São muitos pedidos seguidos. Espera só um pouquinho.
menu-not-yours = Esse menu não é seu, desculpa.
general-error = Ops, alguma coisa deu errado. Tenta mais tarde?
btn-close = ✕ Fechar

# YouTube Trim
yt-trim-sponsor-only = Só apoiadores podem cortar vídeos.
yt-trim-ask-range = Me manda o intervalo que quer cortar, por exemplo <code>1:20-2:45</code> ou <code>90-165</code>. Se precisar de precisão de milissegundos, usa uma vírgula: <code>1:20,250-1:22,5</code>
yt-trim-processing = Estou cortando o vídeo, espera só um pouquinho...
yt-trim-out-of-bounds = Esse intervalo passa da duração do vídeo ({ $duration }). Tenta de novo?
yt-btn-full = 🎬 Vídeo completo
yt-btn-trim-locked = ★ Cortar vídeo
yt-btn-cancel = Cancelar
yt-ask-quality = Escolhe a qualidade:
yt-btn-video = Baixar vídeo
yt-btn-audio = Baixar áudio
yt-btn-continue = Continuar
yt-btn-advanced = Opções avançadas
yt-btn-trim = Cortar vídeo
yt-btn-trim-active = ✓ Cortar vídeo
yt-btn-back = Voltar
yt-label-channel = Canal: { $uploader }
yt-label-duration = Duração: { $duration }

btn-add-group = ➕ Adicionar a um grupo
btn-my-settings = ⚙️ Minhas configurações
already-downloading = Já estou baixando para você, espera só um pouquinho. 🐾


# Errors
error-invalid-url = Ops, tem algo errado com esse link. 🥺
error-private-content = Desculpa, esse conteúdo está privado e não consigo acessar.
error-login-required = Isso só aparece para quem entra na conta, e eu acesso sem conta, desculpa.
error-nsfw-sponsor-only = Isso é +18, só envio para apoiadores.
error-nsfw-disabled = O conteúdo +18 está desativado neste chat. Dá para ativar em /settings.
error-large-file = O arquivo é grande demais: consigo até 100 MB, ou até 1 GB para apoiadores. 😔
error-not-allowed = Desculpa, essa função está desativada neste chat.
error-internal = Ops, alguma coisa quebrou por aqui... Tenta mais tarde?
error-not-found = Procurei por todo lado, mas não achei nada nesse link. Será que apagaram?
error-track-not-found = Achei a música, mas não tem de onde baixar, desculpa 🥺
error-region-restricted = Desculpa, esse conteúdo está bloqueado na minha região. Não consigo pegar.
error-age-restricted = Esse conteúdo é para maiores de 18 anos e não consigo acessar, desculpa. 🙈
error-download-canceled = Tudo bem, parei o download.
error-generic = Ops, alguma coisa deu errado, desculpa.
error-not-supported = Ainda não sei baixar por esse link, desculpa. Será que é o link de uma página, e não do arquivo?
error-rate-limited = O serviço me pediu para esperar um pouco. Tenta daqui a um minutinho?
error-queue-full = Já tenho links demais na fila. Você me manda este de novo um pouco mais tarde?
error-preview-only = Só consegui baixar a prévia de 30 segundos, não a música inteira, desculpa.

download-cancel = Cancelando! Já parei.
download-no-found = Hmm, não tem nada para cancelar.
downloading-tracks = Estou juntando as músicas...
download-stats = Prontinho: baixei { $success }, não consegui baixar { $failed }.
all-tracks-success = Consegui baixar todas as músicas, oba! 🎉
total-tracks = Total de músicas: { $count }
release-date = Lançamento: { $date }
year = Ano: { $year }
playlist-stopped = Parei o download da playlist.
skipped-track = Pulei a música: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Essa função é só para apoiadores, desculpa!

# Sponsor & Support
support-text =
    A Charlotte é um projeto sem fins lucrativos que existe graças ao entusiasmo de quem o mantém. Eu ajudo a salvar e baixar mídias sem anúncios nem limites.
    
    Os servidores custam cerca de 12 € por mês, pagos do próprio bolso de quem me desenvolve. Vou continuar sempre gratuita e aberta a todo mundo.
    
    <b>Vantagens de apoiar o projeto:</b>
    • YouTube: vídeos de até 1 GB em vez de 100 MB
    • YouTube: TOPICH, qualidade máxima no arquivo original
    • YouTube: cortar vídeos antes de enviar
    • Instagram e TikTok com qualidade melhor
    • Mídias NSFW do Twitter, Reddit e Pixiv
    • Até 1.000 mídias salvas em vez de 200
    
    <b>Como acumular Estrelas:</b>
    Todas as Estrelas que você envia vão para o seu cofrinho, mesmo que sejam só 10 ou 50. A cada 100 ⭐ você ganha 30 dias de apoio, e se ele já estiver ativo, os dias são somados ao prazo atual. Com qualquer doação, seu nome aparece no mural de agradecimentos.{ $status }
    
    Todo apoio faz muita diferença. Obrigada por estar comigo. ⭐

support-status-lifetime =
    ⭐ <b>Seu status:</b> Apoiador (para sempre)

support-status-active =
    ⭐ <b>Seu status:</b> Apoiador (até { $date })
    No cofrinho: { $progress }/100 ⭐ até a próxima renovação

support-status-progress =
    No cofrinho: { $progress }/100 ⭐ para ativar o apoio

support-btn-sponsor = ⭐ Apoiar por 30 dias (100 ⭐)
support-btn-coffee = ☕ Pagar um café
support-btn-stars = ⭐ Enviar Estrelas
support-btn-supporters = 🤍 Mural de agradecimentos
support-btn-back = 🔙 Voltar

support-wall-empty =
    <b>Mural de agradecimentos</b>
    
    Ainda não tem ninguém aqui. Você pode ser a primeira pessoa a me apoiar e aparecer nesta lista. ⭐

support-wall-text =
    <b>Mural de agradecimentos</b>
    
    Obrigada a todo mundo que me ajuda a funcionar e crescer:
    
    { $supporters }
    
    O apoio de vocês significa muito para mim. ⭐

support-choose-stars = Escolhe quantas Estrelas quer enviar para me apoiar:
support-stars-ten = ⭐ 10 Estrelas
support-stars-fifty = ⭐ 50 Estrelas
support-stars-hundred = ⭐ 100 Estrelas
support-stars-custom = ✏️ Outro valor

support-custom-prompt = Digita quantas Estrelas quer enviar (de 1 a 100.000):

support-success-sponsor =
    Muito obrigada pelas { $stars } ⭐!
    Seu apoio está ativo por { $days } dias (até { $date }). Coloquei seu nome no mural de agradecimentos.

support-success-tip =
    Muito obrigada pelas { $stars } ⭐!
    Seu apoio faz muita diferença. Já tem { $progress }/100 Estrelas no cofrinho para ativar o apoio.

# Report command
report-reply-required = Responde com <code>/report</code> à minha mensagem em que algo deu errado.
report-not-bot-message = Esse comando só funciona em resposta às minhas mensagens. 🐾
report-success = Obrigada pelo aviso! Já contei tudo para quem me desenvolve, logo vamos dar uma olhada. 🧡
error-send-failed = Ops, o Telegram não aceitou esse arquivo. Tenta de novo?
error-no-media-rights = Ops, não tenho permissão para enviar mídias aqui. Pede aos administradores para me dar permissão. Por enquanto, posso mandar no privado.
btn-get-in-dm = 📩 Receber no privado
dm-expired = Ops, já não lembro o que tinha aqui, faz tempo demais. Me manda o link de novo?
yt-trim-invalid-format = Não consegui entender esse formato. Usa INÍCIO-FIM, por exemplo <code>1:30-2:45</code>, e separa os milissegundos com vírgula: <code>1:30,250-2:45</code>. Tenta de novo?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Estou na fila, já já chego ao seu link...
status-retrying-1 = Não consegui de primeira, estou tentando de novo...
status-retrying-access-denied-1 = O serviço não me deixa entrar. Dá vontade de reclamar, mas vou tentar de novo...
status-retrying-access-denied-2 = Bloquearam meu acesso, estou procurando outro caminho...
status-retrying-rate-limited-1 = O serviço pediu para esperar. Vou ficar quietinha um pouco e tentar de novo...
status-downloading-1 = Estou baixando, vai levar um pouquinho...
status-processing-1 = Já baixei, só falta montar o arquivo...

# Tips after a download, see utils/tips.py
tip-share = Você pode enviar minhas fotos e vídeos recentes para qualquer chat: comece uma mensagem com <code>@{ $bot_username }</code> e escolha um arquivo.
tip-save = Quer deixar um arquivo à mão? Responda a ele com <code>/save nome</code> e encontre depois em /saves.
tip-groups = Você pode me adicionar a um grupo: mandem links lá e eu envio os arquivos para todos.
tip-playlist = Você pode enviar o link de um álbum ou playlist inteira, não só de uma faixa.
tip-caption = Posso adicionar às publicações a legenda do autor e até traduzi-la. Ative para cada serviço em /settings.
tip-raw = Posso enviar imagens do X, Pinterest e Pixiv como arquivo, sem compressão. Ative em /settings.
tip-yt-audio = Do YouTube dá para pegar só o som: escolha áudio no menu abaixo do link.
tip-yt-quality = Quer escolher a qualidade dos vídeos do YouTube? Mude o estilo do menu em /settings, na seção YouTube.
tip-yt-trim = Como patrocinador, você pode cortar vídeos do YouTube. Ative o menu avançado em /settings.
tip-lossless = Posso procurar uma versão sem perdas de uma música. Ative em /settings, mas nem sempre encontro.
tip-covers = Posso enviar a capa da faixa em um arquivo separado. Ative em /settings.
tip-cancel = A playlist é longa demais? <code>/cancel</code> interrompe o download.
tip-report = Algo errado com um arquivo? Responda a ele com <code>/report</code> e eu aviso o desenvolvedor.
tip-silent = Posso enviar arquivos sem som de notificação. Desative as notificações em /settings.
tips-btn-share = 📤 Enviar para outro chat
tips-btn-off = 🔕 Não mostrar
tips-off = Dicas desativadas. Você pode reativá-las em /settings
