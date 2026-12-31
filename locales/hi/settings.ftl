settings-welcome = हाय! यहाँ तुम अपनी पसंद के हिसाब से सारी सेटिंग्स बदल सकते हो।
settings-back = 🔙 वापस
settings-title = सेटिंग्स
settings-no-permission = ओह, तुम्हें ये सेटिंग्स बदलने की इजाज़त नहीं है।
settings-saved = सेटिंग्स अपडेट कर दी हैं! ✨
settings-no-allowed-groups = यह सेटिंग ग्रुप में उपलब्ध नहीं है, माफ़ करना।
settings-no-allowed-dm = यह सेटिंग निजी चैट में नहीं बदल सकते।

btn-language = भाषा
btn-title-language = डिस्क्रिप्शन
btn-blocked-services = सर्विस ब्लॉक करना

btn-send-raw = { $is_enabled ->
    [true] 🟢 फ़ाइल के रूप में
    *[false] ⚪ फ़ाइल के रूप में
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 कवर
    *[false] ⚪ कवर
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 रिएक्शन
    *[false] ⚪ रिएक्शन
}
btn-negativity = { $is_enabled ->
    [true] 🟢 तीखे रिएक्शन
    *[false] ⚪ तीखे रिएक्शन
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 ऑटो ट्रांसलेशन
    *[false] ⚪ ऑटो ट्रांसलेशन
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 डिस्क्रिप्शन
    *[false] ⚪ डिस्क्रिप्शन
}
btn-notifications = { $is_enabled ->
    [true] 🟢 नोटिफ़िकेशन
    *[false] ⚪ नोटिफ़िकेशन
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 प्लेलिस्ट
    *[false] ⚪ प्लेलिस्ट
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = मैं मीडिया फ़ाइल के रूप में भेजूँगी ताकि क्वालिटी बेहतर रहे।
desc-send-music-covers = मैं हर गाने के साथ उसका कवर भेजूँगी।
desc-send-reactions = मैं इमोजी रिएक्शन दूँगी ताकि तुम्हें पता रहे कि काम कहाँ तक पहुँचा।
desc-negativity-mode = मैं रिएक्शन में थोड़े ज़्यादा तीखे इमोजी इस्तेमाल करूँगी।
desc-send-notifications = अगर बिना आवाज़ के मीडिया पाना चाहते हो तो इसे बंद कर दो।
desc-auto-caption = मैं खुद जाँचकर मीडिया का डिस्क्रिप्शन जोड़ूँगी।
desc-auto-translate-titles = मैं वीडियो का डिस्क्रिप्शन तुम्हारी भाषा में ट्रांसलेट करूँगी।
desc-allow-playlists = मैं पूरी प्लेलिस्ट डाउनलोड करूँगी, इस फ़ीचर को ध्यान से इस्तेमाल करना।
desc-allow-nsfw = इस चैट में NSFW कंटेंट की इजाज़त दो।
desc-lossless-mode = मैं गाने का lossless वर्ज़न ढूँढ़ने की कोशिश करूँगी। मिलने की गारंटी नहीं है। अगर Mac के Telegram में न चले, तो फ़ाइल डाउनलोड करके किसी दूसरे प्लेयर में खोलें।

setting-status-changed = { $is_enabled ->
    [true] *{ $setting_name }* चालू कर दिया!
    *[false] *{ $setting_name }* बंद कर दिया।
}

pick-language = भाषा चुनो 🌍
pick-title-language = डिस्क्रिप्शन की भाषा चुनो
language-changed = अब मैं *{ $language }* में बात करूँगी!
language-updated = भाषा बदल दी है।
title-language-changed = अब डिस्क्रिप्शन *{ $language }* में होंगे।
title-language-updated = डिस्क्रिप्शन की भाषा बदल दी है।
setting-updated = हो गया, अपडेट कर दिया है।
invalid-setting = हम्म, यह सेटिंग मुझे नहीं पता।
error-updating = अपडेट नहीं कर पाई, माफ़ करना। फिर कोशिश करें?
enabled = चालू
disabled = बंद
enable = चालू करो
disable = बंद करो
back = वापस
service-status-changed = { $service } सर्विस अब { $status } है।
blocked = ब्लॉक की गई
unblocked = अनब्लॉक की गई
settings-not-found = मुझे ये सेटिंग्स नहीं मिल रही हैं।
no-permission-service = तुम ये सेटिंग्स नहीं बदल सकते।
error-service-status = सर्विस का स्टेटस अपडेट नहीं कर पाई, माफ़ करना।
current-status = मौजूदा स्टेटस: { $status }

btn-configure-services = ⚙️ सर्विस की सेटिंग्स
settings-select-service = जिस सर्विस की सेटिंग्स बदलनी हैं, उसे चुनो:
settings-service-title = **{ $name } की सेटिंग्स**
btn-lossless = { $is_enabled ->
    [true] 🟢 बिना क्वालिटी घटे (LOSSLESS)
    *[false] ⚪ बिना क्वालिटी घटे (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 सर्विस
    *[false] ⚪ सर्विस
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 नई खबरें
    *[false] ⚪ नई खबरें
}
desc-news-spam = मुझे तुम्हें खबरें और अपडेट भेजने की इजाज़त दो।

btn-bot-sign = { $is_enabled ->
    [true] 🟢 बॉट सिग्नेचर 🧡
    *[false] ⚪ बॉट सिग्नेचर 🧡
}
desc-bot-sign = मीडिया के साथ “Charlotte 🧡” सिग्नेचर जोड़ना। इसे मुफ़्त में बंद कर सकते हो।

btn-tips = { $is_enabled ->
    [true] 🟢 सुझाव
    *[false] ⚪ सुझाव
}
desc-tips = कभी-कभी डाउनलोड के बाद एक छोटा सुझाव दिखाओ कि मैं क्या-क्या कर सकती हूँ। वह एक मिनट में अपने आप हट जाता है।

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 मैसेज में लिंक
    *[false] ⚪ मैसेज में लिंक
}
desc-detect-links-anywhere = मैसेज के अंदर मौजूद लिंक पर भी जवाब दूँगी। अगर इसे बंद करोगे तो सिर्फ़ ऐसे मैसेज पर जवाब दूँगी जिसमें एक लिंक के अलावा कुछ न हो।

btn-simple-mode = { $is_enabled ->
    [true] 🟢 सरल मोड
    *[false] ⚪ सरल मोड
}
desc-simple =
    YouTube का सरल इंटरफ़ेस:
    चालू — सिर्फ़ दो बटन (वीडियो या ऑडियो), 100 MB तक सबसे अच्छी क्वालिटी में डाउनलोड (स्पॉन्सर्स के लिए 1 GB तक)।
    बंद — रिज़ॉल्यूशन चुनना, वीडियो काटना (स्पॉन्सर्स के लिए)।

btn-youtube-ui-mode = YouTube इंटरफ़ेस
yt-ui-mode-simple = सरल
yt-ui-mode-balance = संतुलित
yt-ui-mode-advanced = ऐडवांस्ड
desc-youtube-ui-mode =
    YouTube से डाउनलोड करने के लिए इंटरफ़ेस का तरीका चुनो:

    • सरल — दो बटन (वीडियो / ऑडियो), एक टैप में डाउनलोड।
    • संतुलित — सबसे अच्छी क्वालिटी के लिए एक टैप वाले बटन और ऐडवांस्ड सेटिंग्स।
    • ऐडवांस्ड — किसी भी क्वालिटी, ऑडियो ट्रैक और वीडियो काटने (Trim) का विकल्प।

btn-experimental = 🧪 नए फ़ीचर
desc-experimental-features =
    ये नए प्रयोगात्मक फ़ीचर सिर्फ़ Telegram के नए आधिकारिक ऐप में काम करते हैं। पुराने या थर्ड-पार्टी ऐप में शायद ठीक से काम न करें।

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 सिर्फ़ तुम्हें दिखेगा
    *[false] ⚪ सिर्फ़ तुम्हें दिखेगा
}
desc-ephemeral-messages = ग्रुप में काम से जुड़े मैसेज अस्थायी रूप में भेजूँगी, जो सिर्फ़ तुम्हें दिखेंगे। इसे बंद करने पर ऐसे सामान्य मैसेज भेजूँगी जो अपने आप डिलीट हो जाते हैं।

btn-chat-banned-users = 🚫 चैट की ब्लॉक लिस्ट
desc-chat-banned-users = इस चैट में ब्लॉक किए गए यूज़र्स को मैनेज करो।
cban-usage = यूज़र की ID लिखो या उसके मैसेज पर रिप्लाई करो: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = खुद को ब्लॉक नहीं कर सकते।
cban-cannot-ban-admin = चैट के ऐडमिन को ब्लॉक नहीं कर सकते।
cban-cannot-ban-bot = बॉट को ब्लॉक नहीं कर सकते।
cban-success = यूज़र <code>{ $user_id }</code> को इस चैट में ब्लॉक कर दिया है।
cban-already-banned = यूज़र <code>{ $user_id }</code> इस चैट में पहले से ब्लॉक है।
cunban-usage = यूज़र की ID लिखो या उसके मैसेज पर रिप्लाई करो: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = यूज़र <code>{ $user_id }</code> इस चैट में ब्लॉक नहीं है।
cunban-success = यूज़र <code>{ $user_id }</code> को इस चैट में अनब्लॉक कर दिया है।
cbanlist-empty = इस चैट में कोई यूज़र ब्लॉक नहीं है।
cbanlist-title = <b>चैट की ब्लॉक लिस्ट:</b>
btn-unban-user = ❌ { $user_id } को अनब्लॉक करो

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 प्लेलिस्ट
watch-btn-on = 🔔 प्लेलिस्ट फ़ॉलो करो
watch-btn-off = 🔕 फ़ॉलो करना बंद करो
watch-btn-all = ⬇️ सब डाउनलोड करो
watch-on = मैं इसे फ़ॉलो कर रही हूँ! नया गाना आते ही यहाँ भेज दूँगी। दिन में कई बार देखती हूँ।
watch-off = अब मैं इस प्लेलिस्ट को फ़ॉलो नहीं कर रही।
watch-limit = तुम पहले से { $limit } प्लेलिस्ट फ़ॉलो कर रहे हो, यही सीमा है। /settings में कुछ हटा सकते हो
watch-limit-free = तुम पहले से { $limit } प्लेलिस्ट फ़ॉलो कर रहे हो। स्पॉन्सर्स { $sponsor } तक फ़ॉलो कर सकते हैं। /settings में कुछ हटा सकते हो
watch-expired = यह बटन पुराना हो गया है। प्लेलिस्ट का लिंक फिर से भेजो।
watch-new = 🔔 प्लेलिस्ट { $title } में कुछ नया है
watch-many = 🔔 प्लेलिस्ट { $title } में नए गाने: { $count }। डाउनलोड करूँ?
watch-gone = प्लेलिस्ट { $title } अब नहीं खुलती: उसे हटा दिया गया या प्राइवेट कर दिया गया। मैंने उसे फ़ॉलो करना बंद कर दिया।
watch-nothing = ये गाने पहले ही डाउनलोड हो चुके हैं या अब प्लेलिस्ट में नहीं हैं।
watch-list =
    🔔 जो प्लेलिस्ट मैं फ़ॉलो कर रही हूँ: { $limit } में से { $count }। नए गाने यहीं भेजती हूँ।

    फ़ॉलो बंद करने के लिए प्लेलिस्ट पर टैप करो।
watch-list-empty =
    🔔 अभी मैं कोई प्लेलिस्ट फ़ॉलो नहीं कर रही।

    नीचे के बटन से प्लेलिस्ट जोड़ो: उसे डाउनलोड नहीं करूँगी, सिर्फ़ नए गाने भेजूँगी। ज़्यादा से ज़्यादा { $limit } प्लेलिस्ट चुन सकते हो।
watch-btn-add = ➕ प्लेलिस्ट जोड़ो
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ इस मैसेज के जवाब में प्लेलिस्ट का लिंक भेजो।
watch-added = 🔔 मैं प्लेलिस्ट { $title } को फ़ॉलो कर रही हूँ! अभी इसमें गाने: { $count }।
watch-not-playlist = यह प्लेलिस्ट का लिंक नहीं है। मैं इन सेवाओं की प्लेलिस्ट फ़ॉलो कर सकती हूँ: Spotify, Apple Music, Deezer, YouTube Music, SoundCloud।
