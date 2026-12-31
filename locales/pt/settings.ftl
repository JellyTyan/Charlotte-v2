settings-welcome = Oi! Aqui você pode deixar tudo do seu jeito, fica à vontade.
settings-back = 🔙 Voltar
settings-title = Configurações
settings-no-permission = Ops, você não tem permissão para mudar essas configurações.
settings-saved = Atualizei as configurações! ✨
settings-no-allowed-groups = Essa opção não está disponível em grupos, desculpa.
settings-no-allowed-dm = Essa opção não dá para mudar no chat privado.

btn-language = Idioma
btn-title-language = Descrições
btn-blocked-services = Bloquear serviços

btn-send-raw = { $is_enabled ->
    [true] 🟢 Enviar como arquivo
    *[false] ⚪ Enviar como arquivo
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Capas
    *[false] ⚪ Capas
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Reações
    *[false] ⚪ Reações
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Modo atrevido
    *[false] ⚪ Modo atrevido
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Tradução automática
    *[false] ⚪ Tradução automática
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Descrição
    *[false] ⚪ Descrição
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Notificações
    *[false] ⚪ Notificações
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlists
    *[false] ⚪ Playlists
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Vou enviar as mídias como arquivos, assim a qualidade fica melhor.
desc-send-music-covers = Vou incluir a capa de cada música.
desc-send-reactions = Vou reagir com emojis para você acompanhar o progresso.
desc-negativity-mode = Vou usar emojis um pouco mais atrevidos nas reações.
desc-send-notifications = Desativa se quiser receber mídias sem som.
desc-auto-caption = Vou conferir a mídia e adicionar uma descrição por conta própria.
desc-auto-translate-titles = Vou traduzir as descrições dos vídeos para o seu idioma.
desc-allow-playlists = Vou baixar playlists inteiras. Cuidado para não exagerar.
desc-allow-nsfw = Permitir conteúdo NSFW neste chat.
desc-lossless-mode = Vou tentar achar a versão sem perdas da música. Não prometo que vou conseguir. Se não tocar no Telegram para Mac, baixe o arquivo e abra em outro player.

setting-status-changed = { $is_enabled ->
        [true] Ativei *{ $setting_name }*!
        *[false] Desativei *{ $setting_name }*.
}

pick-language = Escolhe o idioma 🌍
pick-title-language = Escolhe o idioma das descrições
language-changed = Agora eu falo *{ $language }*!
language-updated = Atualizei o idioma.
title-language-changed = Agora as descrições vão ficar em *{ $language }*.
title-language-updated = Atualizei o idioma das descrições.
setting-updated = Prontinho, atualizei.
invalid-setting = Hmm, não conheço essa opção.
error-updating = Não consegui atualizar, desculpa. Vamos tentar de novo?
enabled = ativado
disabled = desativado
enable = Ativar
disable = Desativar
back = Voltar
service-status-changed = O serviço { $service } está { $status } agora.
blocked = bloqueado
unblocked = desbloqueado
settings-not-found = Não consigo achar essas configurações.
no-permission-service = Você não pode mudar essas configurações.
error-service-status = Não consegui mudar o status do serviço, desculpa.
current-status = Status atual: { $status }

btn-configure-services = ⚙️ Configurar serviços
settings-select-service = Escolhe um serviço para configurar:
settings-service-title = **Configurações de { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Sem perdas (LOSSLESS)
    *[false] ⚪ Sem perdas (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Serviço
    *[false] ⚪ Serviço
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Novidades
    *[false] ⚪ Novidades
}
desc-news-spam = Deixa eu te mandar notícias e novidades.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Assinatura do bot 🧡
    *[false] ⚪ Assinatura do bot 🧡
}
desc-bot-sign = Vou incluir a assinatura «Charlotte 🧡» nas mídias. Dá para desativar de graça.

btn-tips = { $is_enabled ->
    [true] 🟢 Dicas
    *[false] ⚪ Dicas
}
desc-tips = De vez em quando, após um download, mostrar uma dica curta sobre o que sei fazer. Ela some sozinha em um minuto.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Links no texto
    *[false] ⚪ Links no texto
}
desc-detect-links-anywhere = Vou reagir a links dentro das mensagens. Se desativar, só respondo quando a mensagem tiver apenas um link.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Modo simples
    *[false] ⚪ Modo simples
}
desc-simple =
    Interface simples do YouTube:
    Ativado — só dois botões (Vídeo ou Áudio), download na melhor qualidade até 100 MB (até 1 GB para apoiadores).
    Desativado — escolha da resolução e corte de vídeo (para apoiadores).

btn-youtube-ui-mode = Interface do YouTube
yt-ui-mode-simple = Simples
yt-ui-mode-balance = Equilibrada
yt-ui-mode-advanced = Avançada
desc-youtube-ui-mode =
    Escolhe o estilo da interface para baixar do YouTube:
    
    • Simples — 2 botões (Vídeo / Áudio), download com um toque.
    • Equilibrada — botões para baixar nas melhores qualidades com um toque e acesso às opções avançadas.
    • Avançada — escolha de qualquer qualidade, faixa de áudio e corte de vídeo (Trim).

btn-experimental = 🧪 Novas funções
desc-experimental-features =
    As funções experimentais só funcionam nas versões recentes dos apps oficiais do Telegram e podem falhar em versões antigas ou apps de terceiros.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Só você vê
    *[false] ⚪ Só você vê
}
desc-ephemeral-messages = Vou enviar avisos temporários nos grupos que só você consegue ver. Se desativar, envio mensagens comuns que se apagam sozinhas.

btn-chat-banned-users = 🚫 Bloqueados no chat
desc-chat-banned-users = Gerenciar as pessoas bloqueadas neste chat.
cban-usage = Informa o ID da pessoa ou responde à mensagem dela: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Você não pode se bloquear.
cban-cannot-ban-admin = Não dá para bloquear um administrador do chat.
cban-cannot-ban-bot = Não dá para bloquear o bot.
cban-success = Bloqueei o usuário <code>{ $user_id }</code> neste chat.
cban-already-banned = O usuário <code>{ $user_id }</code> já está bloqueado neste chat.
cunban-usage = Informa o ID da pessoa ou responde à mensagem dela: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = O usuário <code>{ $user_id }</code> não está bloqueado neste chat.
cunban-success = Desbloqueei o usuário <code>{ $user_id }</code> neste chat.
cbanlist-empty = Não tem ninguém bloqueado neste chat.
cbanlist-title = <b>Bloqueados no chat:</b>
btn-unban-user = ❌ Desbloquear { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlists
watch-btn-on = 🔔 Seguir a playlist
watch-btn-off = 🔕 Deixar de seguir
watch-btn-all = ⬇️ Baixar todas
watch-on = Estou seguindo! Quando aparecer uma música nova, mando aqui. Verifico algumas vezes por dia.
watch-off = Não sigo mais esta playlist.
watch-limit = Você já segue { $limit } playlists, é o máximo. Dá para remover alguma em /settings
watch-limit-free = Você já segue { $limit } playlists. Apoiadores podem seguir { $sponsor }. Dá para remover alguma em /settings
watch-expired = Este botão expirou. Me manda o link da playlist de novo.
watch-new = 🔔 Novidade na playlist { $title }
watch-many = 🔔 Músicas novas na playlist { $title }: { $count }. Quer baixar?
watch-gone = A playlist { $title } não abre mais: foi apagada ou ficou privada. Parei de seguir.
watch-nothing = Essas músicas já foram baixadas ou não estão mais na playlist.
watch-list =
    🔔 Playlists que eu sigo: { $count } de { $limit }. Mando as músicas novas aqui.

    Toque numa playlist para deixar de seguir.
watch-list-empty =
    🔔 Ainda não sigo nenhuma playlist.

    Adicione uma com o botão abaixo: não vou baixar, só mando as músicas novas. Dá para seguir até { $limit }.
watch-btn-add = ➕ Adicionar playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Responda a esta mensagem com o link de uma playlist.
watch-added = 🔔 Estou seguindo a playlist { $title }! Músicas no momento: { $count }.
watch-not-playlist = Isso não é um link de playlist. Consigo seguir playlists de Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
