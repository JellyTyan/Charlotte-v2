msg-hello =
    हाय, { $name }! तुमसे मिलकर अच्छा लगा 👋
    कुछ समझ न आए तो _/help_ लिखो।
    @charlottesbasement पर भी आना, वहाँ मैं खबरें और छोटी-मोटी बातें शेयर करती हूँ।

msg-help =
    देखो, मैं क्या-क्या कर सकती हूँ:
      /start — मुख्य मेन्यू
      /help — मदद
      /settings — सेटिंग्स
      /saves — मेरी मीडिया लाइब्रेरी
      /copy — मीडिया को क्लिपबोर्ड में कॉपी करना
      /support — प्रोजेक्ट को सपोर्ट करना
      /cancel — डाउनलोड रद्द करना

    <b>सपोर्ट किए जाने वाले प्लैटफ़ॉर्म</b> <i>(खोलने के लिए टैप करो)</i>:
    <blockquote expandable>
    <b>संगीत:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>मैं गाना, कवर और सारे टैग ढूँढ़ दूँगी।</i>

    <b>वीडियो:</b>
      • YouTube (वीडियो, Shorts, ऑडियो 100 MB तक, ⭐ स्पॉन्सर्स के लिए 1 GB)
      • TikTok (वीडियो और फ़ोटो)
      • Douyin (वीडियो और फ़ोटो)
      • Instagram (Reels और पोस्ट)
      • Twitter / X (वीडियो और तस्वीरें)
      • Reddit (पोस्ट का सारा मीडिया)
      • BlueSky, Twitch, NicoVideo

    <b>आर्ट:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>इनलाइन मोड (किसी भी चैट में काम करता है):</b>
      • <code>@{ $bot_username } &lt;खोज शब्द&gt;</code> — तस्वीरें और मीम खोजो (हाल के मीडिया के लिए बस <code>@{ $bot_username } </code> लिखो)
      • <code>@{ $bot_username } #music &lt;गाना&gt;</code> — गाने खोजो
      • <code>@{ $bot_username } #saved &lt;खोज शब्द&gt;</code> — अपने निजी सेव किए हुए मीडिया में खोजो
      • <code>@{ $bot_username } paste</code> — कॉपी किया हुआ मीडिया पेस्ट करो (क्लिपबोर्ड एक घंटे तक रहता है)
    <i>मेरे भेजे हुए मीडिया को लाइब्रेरी में सेव करने के लिए <code>/save &lt;नाम&gt;</code> से रिप्लाई करो।</i>

    बस मुझे लिंक भेज दो, बाकी मैं कर दूँगी।

processing = एक सेकंड, कर रही हूँ... ⏳
added-to-queue = तुम्हारा अनुरोध कतार में लगा दिया है, आगे अभी { $count } और हैं।
starting-download = डाउनलोड शुरू कर रही हूँ! 🚀
invalid-callback = ओह, यह बटन अब काम नहीं करता, माफ़ करना।
url-expired = लिंक की समय-सीमा खत्म हो गई। नया लिंक भेजोगे?
setting-changed = हो गया! *{ $setting }* अब { $status } है।
premium-granted = वाह, तुम्हें मुफ़्त प्रीमियम मिल गया! जितना चाहो डाउनलोड करो 🎉


# System & Payment
service-disabled = यह सर्विस फ़िलहाल बंद है, माफ़ करना। थोड़ी देर बाद फिर कोशिश करो।
support-invoice-title = { $amount } ⭐ दान करो
support-invoice-desc = Charlotte के डेवलपमेंट को सपोर्ट करो!
support-success = मेरा साथ देने के लिए बहुत शुक्रिया 🧡
support-invalid-amount = स्टार्स की संख्या 1 से 100,000 के बीच होनी चाहिए। फिर कोशिश करो:
support-invalid-number = 1 से 100,000 के बीच कोई संख्या लिखो:
payment-invalid-data = ओह, पेमेंट की जानकारी सही नहीं है।
payment-invalid-format = ओह, डेटा का फ़ॉर्मैट सही नहीं है।
payment-link-expired = लिंक की समय-सीमा खत्म हो गई। फिर कोशिश करो।
payment-success-download = सपोर्ट के लिए शुक्रिया! डाउनलोड शुरू कर रही हूँ...
payment-error-refund = तुम्हारा अनुरोध पूरा नहीं कर पाई, माफ़ करना। पैसे वापस कर दिए हैं...
premium-expired = तुम्हारा स्पॉन्सर प्रीमियम खत्म हो गया है। जब चाहो रिन्यू कर सकते हो 🌟
bot-ad-disable-alert = बॉट के विज्ञापन बंद करने के लिए ऐक्टिव स्पॉन्सरशिप चाहिए (100 स्टार्स)।
download-failed-refund = डाउनलोड नहीं कर पाई, माफ़ करना। पैसे वापस कर दिए हैं।
not-your-request = यह तुम्हारा अनुरोध नहीं है।
action-cancelled = रद्द कर दिया।
banned-global = तुम्हें हर जगह ब्लॉक किया गया है।
banned-chat = तुम्हें इस चैट में ब्लॉक किया गया है।
too-many-requests = लगातार बहुत सारे अनुरोध आ गए हैं, थोड़ा इंतज़ार करो।
menu-not-yours = यह मेन्यू तुम्हारे लिए नहीं है, माफ़ करना।
general-error = ओह, कुछ गड़बड़ हो गई। बाद में फिर कोशिश करोगे?
btn-close = ✕ बंद करो

# YouTube Trim
yt-trim-sponsor-only = वीडियो काटने की सुविधा सिर्फ़ स्पॉन्सर्स के लिए है।
yt-trim-ask-range = वीडियो का जो हिस्सा काटना है, उसका समय भेजो, जैसे <code>1:20-2:45</code> या <code>90-165</code>। मिलीसेकंड तक सटीक समय चाहिए तो उन्हें कॉमा के बाद लिखो: <code>1:20,250-1:22,5</code>
yt-trim-processing = क्लिप काट रही हूँ, थोड़ा इंतज़ार करो...
yt-trim-out-of-bounds = यह समय वीडियो की अवधि ({ $duration }) से बाहर है। फिर कोशिश करोगे?
yt-btn-full = 🎬 पूरा वीडियो
yt-btn-trim-locked = ★ वीडियो काटो
yt-btn-cancel = रद्द करो
yt-ask-quality = क्वालिटी चुनो:
yt-btn-video = वीडियो डाउनलोड करो
yt-btn-audio = ऑडियो डाउनलोड करो
yt-btn-continue = आगे
yt-btn-advanced = ऐडवांस्ड सेटिंग्स
yt-btn-trim = वीडियो काटो
yt-btn-trim-active = ✓ वीडियो काटो
yt-btn-back = वापस
yt-label-channel = चैनल: { $uploader }
yt-label-duration = अवधि: { $duration }

btn-add-group = ➕ ग्रुप में जोड़ो
btn-my-settings = ⚙️ मेरी सेटिंग्स
already-downloading = तुम्हारे लिए पहले से डाउनलोड कर रही हूँ, थोड़ा इंतज़ार करो 🐾


# Errors
error-invalid-url = ओह, इस लिंक में कुछ गड़बड़ है 🥺
error-private-content = माफ़ करना, यह प्राइवेट है, इसलिए मैं इसे खोल नहीं सकती।
error-large-file = कितनी बड़ी फ़ाइल है... मैं अभी इतनी बड़ी फ़ाइल नहीं भेज सकती, माफ़ करना 😔
error-not-allowed = माफ़ करना, इस चैट की सेटिंग्स में यह फ़ीचर बंद है।
error-internal = ओह, मेरी तरफ़ कुछ गड़बड़ हो गई... थोड़ी देर बाद फिर कोशिश करोगे?
error-not-found = सब जगह ढूँढ़ लिया, लेकिन इस लिंक से कुछ नहीं मिला। कहीं इसे हटा तो नहीं दिया गया?
error-region-restricted = माफ़ करना, यह कंटेंट मेरे क्षेत्र में ब्लॉक है, इसलिए इसे ला नहीं सकती।
error-age-restricted = यह 18+ कंटेंट है और मैं इसे खोल नहीं सकती, माफ़ करना 🙈
error-download-canceled = ठीक है, डाउनलोड रोक दिया।
error-generic = ओह, कुछ गड़बड़ हो गई, माफ़ करना।
error-not-supported = इस लिंक से अभी डाउनलोड करना नहीं आता, माफ़ करना। शायद यह फ़ाइल की जगह किसी पेज का लिंक है?
error-rate-limited = सर्विस कह रही है कि थोड़ा इंतज़ार करूँ। एक मिनट बाद फिर कोशिश करोगे?
error-queue-full = मेरी कतार में पहले से बहुत सारे लिंक हैं। इसे थोड़ी देर बाद फिर से भेजोगे?
error-preview-only = सिर्फ़ 30 सेकंड का प्रीव्यू डाउनलोड कर पाई, पूरा गाना नहीं, माफ़ करना।

download-cancel = रद्द कर रही हूँ! रोक दिया है।
download-no-found = हम्म, यहाँ रद्द करने के लिए कुछ नहीं है।
downloading-tracks = गाने इकट्ठा कर रही हूँ...
download-stats = हो गया: { $success } डाउनलोड हुए, { $failed } नहीं हो पाए।
all-tracks-success = सारे गाने डाउनलोड हो गए, वाह! 🎉
total-tracks = कुल गाने: { $count }
release-date = रिलीज़ की तारीख: { $date }
year = साल: { $year }
playlist-stopped = प्लेलिस्ट का डाउनलोड रोक दिया।
skipped-track = यह गाना छोड़ दिया: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = यह फ़ीचर सिर्फ़ स्पॉन्सर्स के लिए है, माफ़ करना!

# Sponsor & Support
support-text =
    Charlotte एक गैर-लाभकारी प्रोजेक्ट है, जो काम के प्रति लगन से चल रहा है। मैं बिना विज्ञापनों और पाबंदियों के मीडिया सेव और डाउनलोड करने में तुम्हारी मदद करती हूँ।

    सर्वर का खर्च करीब 12€ हर महीने है, जो अपनी जेब से दिया जाता है। बॉट हमेशा मुफ़्त रहेगा और सभी के लिए खुला रहेगा।

    <b>स्पॉन्सरशिप के फ़ायदे:</b>
    • YouTube: 100 MB की जगह 1 GB तक के वीडियो
    • YouTube: TOPICH, सबसे अच्छी क्वालिटी में ओरिजिनल फ़ाइल
    • YouTube: भेजने से पहले वीडियो काटना
    • Instagram और TikTok से बेहतर क्वालिटी में डाउनलोड
    • Twitter, Reddit और Pixiv से NSFW मीडिया
    • 200 की जगह 1000 तक मीडिया सेव कर सकते हो

    <b>स्टार्स कैसे जमा होते हैं:</b>
    तुम जितने भी स्टार्स भेजते हो, सब जमा होते हैं, चाहे 10 हों या 50। हर 100 ⭐ पर 30 दिनों की स्पॉन्सरशिप मिलती है। अगर स्पॉन्सरशिप पहले से चालू है, तो उतने दिन मौजूदा अवधि में जुड़ जाएँगे। कितना भी दान करो, शुक्रिया सूची में तुम्हारा नाम आ जाएगा।{ $status }

    हर तरह का सपोर्ट बहुत मायने रखता है, मेरा साथ देने के लिए शुक्रिया ⭐

support-status-lifetime =
    ⭐ <b>तुम्हारा स्टेटस:</b> स्पॉन्सर (हमेशा के लिए)

support-status-active =
    ⭐ <b>तुम्हारा स्टेटस:</b> स्पॉन्सर ({ $date } तक)
    अगले रिन्यूअल के लिए जमा: { $progress }/100 ⭐

support-status-progress =
    स्पॉन्सरशिप के लिए जमा: { $progress }/100 ⭐

support-btn-sponsor = ⭐ 30 दिनों की स्पॉन्सरशिप (100 ⭐)
support-btn-coffee = ☕ कॉफ़ी पिलाओ
support-btn-stars = ⭐ स्टार्स भेजो
support-btn-supporters = 🤍 शुक्रिया सूची
support-btn-back = 🔙 वापस

support-wall-empty =
    <b>शुक्रिया सूची</b>

    अभी यहाँ कोई नहीं है। लेकिन मेरा साथ देकर इस सूची में सबसे पहले अपना नाम जुड़वा सकते हो ⭐

support-wall-text =
    <b>शुक्रिया सूची</b>

    मुझे काम करते रहने और बेहतर बनने में मदद देने वाले सभी लोगों का शुक्रिया:

    { $supporters }

    तुम सबका सपोर्ट बहुत मायने रखता है ⭐

support-choose-stars = मुझे सपोर्ट करने के लिए कितने स्टार्स भेजना चाहते हो, चुनो:
support-stars-ten = ⭐ 10 स्टार्स
support-stars-fifty = ⭐ 50 स्टार्स
support-stars-hundred = ⭐ 100 स्टार्स
support-stars-custom = ✏️ अपनी संख्या

support-custom-prompt = कितने स्टार्स भेजना चाहते हो, लिखो (1 से 100,000 तक):

support-success-sponsor =
    { $stars } ⭐ के लिए बहुत-बहुत शुक्रिया!
    तुम्हारी स्पॉन्सरशिप { $days } दिनों के लिए चालू हो गई है ({ $date } तक)। शुक्रिया सूची में भी तुम्हारा नाम जोड़ दिया है।

support-success-tip =
    { $stars } ⭐ के लिए बहुत-बहुत शुक्रिया!
    तुम्हारा सपोर्ट बहुत मायने रखता है। स्पॉन्सरशिप के लिए { $progress }/100 ⭐ जमा हैं।

# Report command
report-reply-required = मेरे जिस मैसेज में गड़बड़ी हुई है, उस पर <code>/report</code> कमांड से रिप्लाई करो।
report-not-bot-message = यह कमांड सिर्फ़ मेरे मैसेज पर रिप्लाई करने से काम करती है 🐾
report-success = रिपोर्ट करने के लिए शुक्रिया! सब डेवलपर को भेज दिया है, जल्द ही देखेंगे 🧡
error-send-failed = ओह, Telegram ने यह फ़ाइल स्वीकार नहीं की, शायद फ़ाइल खराब है। फिर कोशिश करोगे?
error-no-media-rights = ओह, मुझे यहाँ मीडिया भेजने की इजाज़त नहीं है। ऐडमिन से मुझे परमिशन देने को कहो, तब तक मैं तुम्हें निजी चैट में भेज सकती हूँ।
btn-get-in-dm = 📩 निजी चैट में लो
dm-expired = ओह, बहुत देर हो गई, अब याद नहीं कि यहाँ क्या था। लिंक फिर से भेजोगे?
yt-trim-invalid-format = यह फ़ॉर्मैट समझ नहीं पाई। शुरू-खत्म होने का समय लिखो, जैसे <code>1:30-2:45</code>, और मिलीसेकंड कॉमा के बाद लिखो: <code>1:30,250-2:45</code>। फिर कोशिश करोगे?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = कतार में हूँ, जल्द ही तुम्हारे लिंक की बारी आएगी...
status-retrying-1 = पहली बार में नहीं हुआ, फिर कोशिश कर रही हूँ...
status-retrying-access-denied-1 = सर्विस मुझे अंदर नहीं जाने दे रही। थोड़ी शिकायत भी करूँगी और फिर कोशिश भी...
status-retrying-access-denied-2 = ऐक्सेस बंद कर दिया गया है, दूसरा रास्ता ढूँढ़ रही हूँ...
status-retrying-rate-limited-1 = सर्विस इंतज़ार करने को कह रही है, थोड़ी देर चुप रहकर फिर कोशिश करूँगी...
status-downloading-1 = डाउनलोड कर रही हूँ, थोड़ा समय लगेगा...
status-processing-1 = डाउनलोड कर लिया है, बस फ़ाइल तैयार करनी बाकी है...
