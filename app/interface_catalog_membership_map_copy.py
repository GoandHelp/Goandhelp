from collections import Counter
from string import Formatter

import reflex as rx

from app.models import SETTINGS_LANGUAGE_OPTIONS

MEMBERSHIP_MAP_COPY_KEYS: tuple[str, ...] = (
    "Upgrade",
    "Open the premium membership panel",
    "Dismiss this membership notice",
    "Membership notices",
    "Your premium membership is active.",
    "See Premium Membership",
    "Manage or cancel",
    "Manage or cancel your membership in Stripe",
    "Free member",
    "Up to 10 open requests · visible 1 year",
    "Up to 2 open requests · visible 1 month",
    "Go and Help — back to the map",
    "Map tools",
    "Help requests from one poster",
    "Close this poster's requests",
    "Go give, or Get help",
)

MEMBERSHIP_MAP_COPY_ROWS: dict[str, str] = {
    "am": "ወደ ፕሪሚየም አባልነት ያሳድጉ|የፕሪሚየም አባልነት ፓነልን ይክፈቱ|ይህን የአባልነት ማሳወቂያ ያሰናብቱ|የአባልነት ማሳወቂያዎች|የፕሪሚየም አባልነትዎ ንቁ ነው።|የፕሪሚየም አባልነትን ይመልከቱ|ያስተዳድሩ ወይም ይሰርዙ|የአባልነትዎን ክፍያ በ Stripe ያስተዳድሩ ወይም ይሰርዙ|ነፃ አባል|እስከ 10 ክፍት ጥያቄዎች · ለ1 ዓመት ይታያሉ|እስከ 2 ክፍት ጥያቄዎች · ለ1 ወር ይታያሉ|Go and Help — ወደ ካርታው ይመለሱ|የካርታ መሣሪያዎች|ከአንድ ጠያቂ የቀረቡ የእርዳታ ጥያቄዎች|የዚህን ጠያቂ ጥያቄዎች ዝጋ|እርዳታ ይስጡ ወይም እርዳታ ያግኙ",
    "ar": "الترقية إلى العضوية المميزة|فتح لوحة العضوية المميزة|تجاهل إشعار العضوية هذا|إشعارات العضوية|عضويتك المميزة نشطة.|عرض العضوية المميزة|إدارة العضوية أو إلغاؤها|إدارة عضويتك أو إلغاؤها عبر Stripe|عضو مجاني|ما يصل إلى 10 طلبات مفتوحة · تظهر لمدة 1 سنة|ما يصل إلى 2 من الطلبات المفتوحة · تظهر لمدة 1 شهر|Go and Help — العودة إلى الخريطة|أدوات الخريطة|طلبات المساعدة من شخص واحد|إغلاق طلبات هذا الشخص|قدّم المساعدة أو احصل عليها",
    "bn": "প্রিমিয়াম সদস্যতায় উন্নীত করুন|প্রিমিয়াম সদস্যতা প্যানেল খুলুন|এই সদস্যতার বিজ্ঞপ্তি বন্ধ করুন|সদস্যতার বিজ্ঞপ্তি|আপনার প্রিমিয়াম সদস্যতা সক্রিয়।|প্রিমিয়াম সদস্যতা দেখুন|সদস্যতা পরিচালনা বা বাতিল করুন|Stripe-এ আপনার সদস্যতা পরিচালনা বা বাতিল করুন|বিনামূল্যের সদস্য|সর্বোচ্চ 10টি খোলা অনুরোধ · 1 বছর দৃশ্যমান|সর্বোচ্চ 2টি খোলা অনুরোধ · 1 মাস দৃশ্যমান|Go and Help — মানচিত্রে ফিরে যান|মানচিত্রের সরঞ্জাম|একজন অনুরোধকারীর সাহায্যের অনুরোধ|এই ব্যক্তির অনুরোধগুলো বন্ধ করুন|সাহায্য দিন অথবা সাহায্য নিন",
    "my": "ပရီမီယံအဖွဲ့ဝင်အဆင့်သို့ အဆင့်မြှင့်ရန်|ပရီမီယံအဖွဲ့ဝင်မှုအကန့်ကို ဖွင့်ရန်|ဤအဖွဲ့ဝင်မှုအသိပေးချက်ကို ပိတ်ရန်|အဖွဲ့ဝင်မှုအသိပေးချက်များ|သင့်ပရီမီယံအဖွဲ့ဝင်မှု အသက်ဝင်နေပါသည်။|ပရီမီယံအဖွဲ့ဝင်မှုကို ကြည့်ရန်|အဖွဲ့ဝင်မှုကို စီမံရန် သို့မဟုတ် ပယ်ဖျက်ရန်|Stripe တွင် သင့်အဖွဲ့ဝင်မှုကို စီမံရန် သို့မဟုတ် ပယ်ဖျက်ရန်|အခမဲ့အဖွဲ့ဝင်|ဖွင့်ထားသော တောင်းဆိုချက် 10 ခုအထိ · 1 နှစ်ကြာ မြင်နိုင်သည်|ဖွင့်ထားသော တောင်းဆိုချက် 2 ခုအထိ · 1 လကြာ မြင်နိုင်သည်|Go and Help — မြေပုံသို့ ပြန်ရန်|မြေပုံကိရိယာများ|တင်ပြသူတစ်ဦးထံမှ အကူအညီတောင်းဆိုချက်များ|ဤတင်ပြသူ၏ တောင်းဆိုချက်များကို ပိတ်ရန်|ကူညီပေးပါ သို့မဟုတ် အကူအညီရယူပါ",
    "zh": "升级为高级会员|打开高级会员面板|关闭此会员通知|会员通知|您的高级会员资格已生效。|查看高级会员资格|管理或取消|在 Stripe 中管理或取消您的会员资格|免费会员|最多10个未完成请求 · 显示1年|最多2个未完成请求 · 显示1个月|Go and Help — 返回地图|地图工具|一位发布者的求助请求|关闭这位发布者的请求|提供帮助或寻求帮助",
    "cs": "Přejít na prémiové členství|Otevřít panel prémiového členství|Zavřít toto oznámení o členství|Oznámení o členství|Vaše prémiové členství je aktivní.|Zobrazit prémiové členství|Spravovat nebo zrušit|Spravovat nebo zrušit členství přes Stripe|Člen bezplatného členství|Až 10 otevřených žádostí · viditelné po dobu 1 roku|Až 2 otevřené žádosti · viditelné po dobu 1 měsíce|Go and Help — zpět na mapu|Nástroje mapy|Žádosti o pomoc od jednoho žadatele|Zavřít žádosti tohoto žadatele|Nabídněte pomoc, nebo o ni požádejte",
    "da": "Opgrader til Premium-medlemskab|Åbn panelet for Premium-medlemskab|Luk denne medlemsmeddelelse|Medlemsmeddelelser|Dit Premium-medlemskab er aktivt.|Se Premium-medlemskab|Administrer eller opsig|Administrer eller opsig dit medlemskab hos Stripe|Gratis medlem|Op til 10 åbne anmodninger · synlige i 1 år|Op til 2 åbne anmodninger · synlige i 1 måned|Go and Help — tilbage til kortet|Kortværktøjer|Hjælpeanmodninger fra én anmoder|Luk denne persons anmodninger|Tilbyd hjælp, eller få hjælp",
    "nl": "Upgrade naar Premium-lidmaatschap|Open het paneel voor Premium-lidmaatschap|Sluit deze lidmaatschapsmelding|Lidmaatschapsmeldingen|Je Premium-lidmaatschap is actief.|Bekijk Premium-lidmaatschap|Beheren of opzeggen|Je lidmaatschap beheren of opzeggen via Stripe|Gratis lid|Tot 10 open verzoeken · 1 jaar zichtbaar|Tot 2 open verzoeken · 1 maand zichtbaar|Go and Help — terug naar de kaart|Kaarttools|Hulpverzoeken van één plaatser|Verzoeken van deze plaatser sluiten|Bied hulp aan of vraag hulp",
    "fi": "Päivitä Premium-jäsenyyteen|Avaa Premium-jäsenyyden paneeli|Sulje tämä jäsenyysilmoitus|Jäsenyysilmoitukset|Premium-jäsenyytesi on aktiivinen.|Katso Premium-jäsenyys|Hallinnoi tai peruuta|Hallinnoi tai peruuta jäsenyytesi Stripessä|Ilmainen jäsen|Enintään 10 avointa pyyntöä · näkyvissä 1 vuoden ajan|Enintään 2 avointa pyyntöä · näkyvissä 1 kuukauden ajan|Go and Help — takaisin kartalle|Kartan työkalut|Yhden pyytäjän avunpyynnöt|Sulje tämän pyytäjän pyynnöt|Tarjoa apua tai pyydä apua",
    "fr": "Passer à l’adhésion Premium|Ouvrir le panneau d’adhésion Premium|Fermer cette notification d’adhésion|Notifications d’adhésion|Votre adhésion Premium est active.|Voir l’adhésion Premium|Gérer ou résilier|Gérer ou résilier votre adhésion sur Stripe|Membre gratuit|Jusqu’à 10 demandes ouvertes · visibles pendant 1 an|Jusqu’à 2 demandes ouvertes · visibles pendant 1 mois|Go and Help — retour à la carte|Outils de la carte|Demandes d’aide d’une même personne|Fermer les demandes de cette personne|Proposer de l’aide ou en demander",
    "de": "Auf Premium-Mitgliedschaft upgraden|Bereich für die Premium-Mitgliedschaft öffnen|Diese Mitgliedschaftsbenachrichtigung schließen|Mitgliedschaftsbenachrichtigungen|Deine Premium-Mitgliedschaft ist aktiv.|Premium-Mitgliedschaft ansehen|Verwalten oder kündigen|Deine Mitgliedschaft bei Stripe verwalten oder kündigen|Kostenloses Mitglied|Bis zu 10 offene Anfragen · 1 Jahr sichtbar|Bis zu 2 offene Anfragen · 1 Monat sichtbar|Go and Help — zurück zur Karte|Kartenwerkzeuge|Hilfeanfragen von einer Person|Anfragen dieser Person schließen|Hilfe anbieten oder Hilfe erhalten",
    "el": "Αναβάθμιση σε Premium συνδρομή|Άνοιγμα του πίνακα Premium συνδρομής|Κλείσιμο αυτής της ειδοποίησης συνδρομής|Ειδοποιήσεις συνδρομής|Η Premium συνδρομή σας είναι ενεργή.|Προβολή Premium συνδρομής|Διαχείριση ή ακύρωση|Διαχείριση ή ακύρωση της συνδρομής σας στο Stripe|Δωρεάν μέλος|Έως 10 ανοιχτά αιτήματα · ορατά για 1 έτος|Έως 2 ανοιχτά αιτήματα · ορατά για 1 μήνα|Go and Help — επιστροφή στον χάρτη|Εργαλεία χάρτη|Αιτήματα βοήθειας από ένα άτομο|Κλείσιμο των αιτημάτων αυτού του ατόμου|Προσφέρετε βοήθεια ή ζητήστε βοήθεια",
    "gu": "પ્રીમિયમ સભ્યપદમાં અપગ્રેડ કરો|પ્રીમિયમ સભ્યપદ પેનલ ખોલો|આ સભ્યપદ સૂચના બંધ કરો|સભ્યપદ સૂચનાઓ|તમારું પ્રીમિયમ સભ્યપદ સક્રિય છે.|પ્રીમિયમ સભ્યપદ જુઓ|વ્યવસ્થિત કરો અથવા રદ કરો|Stripe પર તમારું સભ્યપદ વ્યવસ્થિત કરો અથવા રદ કરો|મફત સભ્ય|10 સુધીની ખુલ્લી વિનંતીઓ · 1 વર્ષ સુધી દેખાય|2 સુધીની ખુલ્લી વિનંતીઓ · 1 મહિના સુધી દેખાય|Go and Help — નકશા પર પાછા જાઓ|નકશાનાં સાધનો|એક વિનંતી કરનારની મદદની વિનંતીઓ|આ વ્યક્તિની વિનંતીઓ બંધ કરો|મદદ આપો અથવા મદદ મેળવો",
    "es": "Mejora a la membresía Premium|Abre el panel de membresía Premium|Cierra este aviso de membresía|Avisos de membresía|Tu membresía Premium está activa.|Ver la membresía Premium|Gestionar o cancelar|Gestionar o cancelar tu membresía en Stripe|Miembro gratuito|Hasta 10 solicitudes abiertas · visibles durante 1 año|Hasta 2 solicitudes abiertas · visibles durante 1 mes|Go and Help — volver al mapa|Herramientas del mapa|Solicitudes de ayuda de una persona|Cerrar las solicitudes de esta persona|Ofrece ayuda o pide ayuda",
    "he": "שדרוג לחברות Premium|פתיחת חלונית החברות Premium|סגירת הודעת החברות הזו|הודעות חברות|חברות ה-Premium שלך פעילה.|הצגת חברות Premium|ניהול או ביטול|ניהול או ביטול החברות שלך ב-Stripe|חבר בחינם|עד 10 בקשות פתוחות · גלויות למשך שנה אחת|עד 2 בקשות פתוחות · גלויות למשך 1 חודש|Go and Help — חזרה למפה|כלי מפה|בקשות עזרה של מפרסם אחד|סגירת הבקשות של המפרסם הזה|להציע עזרה או לבקש עזרה",
    "hi": "प्रीमियम सदस्यता में अपग्रेड करें|प्रीमियम सदस्यता पैनल खोलें|सदस्यता की यह सूचना बंद करें|सदस्यता सूचनाएँ|आपकी प्रीमियम सदस्यता सक्रिय है।|प्रीमियम सदस्यता देखें|प्रबंधित करें या रद्द करें|Stripe में अपनी सदस्यता प्रबंधित करें या रद्द करें|निःशुल्क सदस्य|अधिकतम 10 खुले अनुरोध · 1 वर्ष तक दिखाई देंगे|अधिकतम 2 खुले अनुरोध · 1 महीने तक दिखाई देंगे|Go and Help — नक्शे पर वापस जाएँ|नक्शे के उपकरण|एक अनुरोधकर्ता के मदद अनुरोध|इस अनुरोधकर्ता के अनुरोध बंद करें|मदद की पेशकश करें या मदद माँगें",
    "hu": "Váltás prémium tagságra|A prémium tagsági panel megnyitása|A tagsági értesítés bezárása|Tagsági értesítések|A prémium tagságod aktív.|Prémium tagság megtekintése|Kezelés vagy lemondás|A tagság kezelése vagy lemondása a Stripe-on|Ingyenes tag|Legfeljebb 10 nyitott kérés · 1 évig látható|Legfeljebb 2 nyitott kérés · 1 hónapig látható|Go and Help — vissza a térképhez|Térképeszközök|Egy kérvényező segítségkérései|A kérvényező kéréseinek bezárása|Ajánlj fel segítséget, vagy kérj segítséget",
    "id": "Tingkatkan keanggotaan Premium|Buka panel keanggotaan Premium|Tutup pemberitahuan keanggotaan ini|Pemberitahuan keanggotaan|Keanggotaan Premium Anda aktif.|Lihat Keanggotaan Premium|Kelola atau batalkan|Kelola atau batalkan keanggotaan Anda di Stripe|Anggota gratis|Hingga 10 permintaan terbuka · terlihat selama 1 tahun|Hingga 2 permintaan terbuka · terlihat selama 1 bulan|Go and Help — kembali ke peta|Alat peta|Permintaan bantuan dari satu pemohon|Tutup permintaan orang ini|Tawarkan bantuan atau minta bantuan",
    "it": "Passa all’iscrizione Premium|Apri il pannello dell’iscrizione Premium|Chiudi questo avviso di iscrizione|Avvisi di iscrizione|La tua iscrizione Premium è attiva.|Vedi l’iscrizione Premium|Gestisci o annulla|Gestisci o annulla la tua iscrizione su Stripe|Membro gratuito|Fino a 10 richieste aperte · visibili per 1 anno|Fino a 2 richieste aperte · visibili per 1 mese|Go and Help — torna alla mappa|Strumenti della mappa|Richieste di aiuto di una persona|Chiudi le richieste di questa persona|Offri aiuto o chiedi aiuto",
    "ja": "プレミアム会員にアップグレード|プレミアム会員パネルを開く|この会員通知を閉じる|会員通知|プレミアム会員資格は有効です。|プレミアム会員を見る|管理または解約|Stripeで会員資格を管理または解約|無料会員|未完了のリクエストは最大10件 · 1年間表示|未完了のリクエストは最大2件 · 1か月間表示|Go and Help — 地図に戻る|地図ツール|1人の投稿者からのヘルプリクエスト|この投稿者のリクエストを閉じる|助けを提供する、または助けを求める",
    "kn": "ಪ್ರೀಮಿಯಂ ಸದಸ್ಯತ್ವಕ್ಕೆ ಅಪ್‌ಗ್ರೇಡ್ ಮಾಡಿ|ಪ್ರೀಮಿಯಂ ಸದಸ್ಯತ್ವ ಫಲಕವನ್ನು ತೆರೆಯಿರಿ|ಈ ಸದಸ್ಯತ್ವ ಅಧಿಸೂಚನೆಯನ್ನು ಮುಚ್ಚಿ|ಸದಸ್ಯತ್ವ ಅಧಿಸೂಚನೆಗಳು|ನಿಮ್ಮ ಪ್ರೀಮಿಯಂ ಸದಸ್ಯತ್ವ ಸಕ್ರಿಯವಾಗಿದೆ.|ಪ್ರೀಮಿಯಂ ಸದಸ್ಯತ್ವವನ್ನು ನೋಡಿ|ನಿರ್ವಹಿಸಿ ಅಥವಾ ರದ್ದುಮಾಡಿ|Stripe ನಲ್ಲಿ ನಿಮ್ಮ ಸದಸ್ಯತ್ವವನ್ನು ನಿರ್ವಹಿಸಿ ಅಥವಾ ರದ್ದುಮಾಡಿ|ಉಚಿತ ಸದಸ್ಯ|10 ವರೆಗೆ ತೆರೆದ ವಿನಂತಿಗಳು · 1 ವರ್ಷ ಗೋಚರಿಸುತ್ತವೆ|2 ವರೆಗೆ ತೆರೆದ ವಿನಂತಿಗಳು · 1 ತಿಂಗಳು ಗೋಚರಿಸುತ್ತವೆ|Go and Help — ನಕ್ಷೆಗೆ ಹಿಂತಿರುಗಿ|ನಕ್ಷೆಯ ಸಾಧನಗಳು|ಒಬ್ಬ ವಿನಂತಿದಾರರಿಂದ ಸಹಾಯ ವಿನಂತಿಗಳು|ಈ ವ್ಯಕ್ತಿಯ ವಿನಂತಿಗಳನ್ನು ಮುಚ್ಚಿ|ಸಹಾಯ ನೀಡಿ ಅಥವಾ ಸಹಾಯ ಪಡೆಯಿರಿ",
    "ko": "프리미엄 멤버십으로 업그레이드|프리미엄 멤버십 패널 열기|이 멤버십 알림 닫기|멤버십 알림|프리미엄 멤버십이 활성화되어 있습니다.|프리미엄 멤버십 보기|관리 또는 취소|Stripe에서 멤버십 관리 또는 취소|무료 회원|열린 요청 최대 10개 · 1년 동안 표시|열린 요청 최대 2개 · 1개월 동안 표시|Go and Help — 지도로 돌아가기|지도 도구|요청자 한 명의 도움 요청|이 요청자의 요청 닫기|도움을 제공하거나 도움 요청하기",
    "ml": "പ്രീമിയം അംഗത്വത്തിലേക്ക് അപ്‌ഗ്രേഡ് ചെയ്യുക|പ്രീമിയം അംഗത്വ പാനൽ തുറക്കുക|ഈ അംഗത്വ അറിയിപ്പ് അടയ്ക്കുക|അംഗത്വ അറിയിപ്പുകൾ|നിങ്ങളുടെ പ്രീമിയം അംഗത്വം സജീവമാണ്.|പ്രീമിയം അംഗത്വം കാണുക|നിയന്ത്രിക്കുക അല്ലെങ്കിൽ റദ്ദാക്കുക|Stripe-ൽ നിങ്ങളുടെ അംഗത്വം നിയന്ത്രിക്കുകയോ റദ്ദാക്കുകയോ ചെയ്യുക|സൗജന്യ അംഗം|പരമാവധി 10 തുറന്ന അഭ്യർത്ഥനകൾ · 1 വർഷം കാണാം|പരമാവധി 2 തുറന്ന അഭ്യർത്ഥനകൾ · 1 മാസം കാണാം|Go and Help — ഭൂപടത്തിലേക്ക് മടങ്ങുക|ഭൂപട ഉപകരണങ്ങൾ|ഒരു അഭ്യർത്ഥകന്റെ സഹായ അഭ്യർത്ഥനകൾ|ഈ വ്യക്തിയുടെ അഭ്യർത്ഥനകൾ അടയ്ക്കുക|സഹായം നൽകുക അല്ലെങ്കിൽ സഹായം അഭ്യർത്ഥിക്കുക",
    "mr": "प्रीमियम सदस्यत्वात अपग्रेड करा|प्रीमियम सदस्यत्व पॅनेल उघडा|ही सदस्यत्व सूचना बंद करा|सदस्यत्व सूचना|तुमचे प्रीमियम सदस्यत्व सक्रिय आहे.|प्रीमियम सदस्यत्व पहा|व्यवस्थापित करा किंवा रद्द करा|Stripe वर तुमचे सदस्यत्व व्यवस्थापित करा किंवा रद्द करा|मोफत सदस्य|10 पर्यंत खुल्या विनंत्या · 1 वर्ष दिसतील|2 पर्यंत खुल्या विनंत्या · 1 महिना दिसतील|Go and Help — नकाशावर परत जा|नकाशाची साधने|एका विनंतीकर्त्याच्या मदतीच्या विनंत्या|या व्यक्तीच्या विनंत्या बंद करा|मदत द्या किंवा मदत मागा",
    "ne": "प्रिमियम सदस्यतामा स्तरवृद्धि गर्नुहोस्|प्रिमियम सदस्यता प्यानल खोल्नुहोस्|यो सदस्यता सूचना बन्द गर्नुहोस्|सदस्यता सूचनाहरू|तपाईंको प्रिमियम सदस्यता सक्रिय छ।|प्रिमियम सदस्यता हेर्नुहोस्|व्यवस्थापन गर्नुहोस् वा रद्द गर्नुहोस्|Stripe मा आफ्नो सदस्यता व्यवस्थापन वा रद्द गर्नुहोस्|निःशुल्क सदस्य|10 सम्म खुला अनुरोधहरू · 1 वर्षसम्म देखिने|2 सम्म खुला अनुरोधहरू · 1 महिनासम्म देखिने|Go and Help — नक्सामा फर्कनुहोस्|नक्साका उपकरणहरू|एक अनुरोधकर्ताका सहयोग अनुरोधहरू|यस व्यक्तिका अनुरोधहरू बन्द गर्नुहोस्|सहयोग दिनुहोस् वा सहयोग माग्नुहोस्",
    "fa": "ارتقا به عضویت ویژه|باز کردن پنل عضویت ویژه|بستن این اعلان عضویت|اعلان‌های عضویت|عضویت ویژه شما فعال است.|مشاهده عضویت ویژه|مدیریت یا لغو|مدیریت یا لغو عضویت شما در Stripe|عضو رایگان|تا 10 درخواست باز · قابل مشاهده به مدت 1 سال|تا 2 درخواست باز · قابل مشاهده به مدت 1 ماه|Go and Help — بازگشت به نقشه|ابزارهای نقشه|درخواست‌های کمک از یک درخواست‌دهنده|بستن درخواست‌های این شخص|کمک ارائه دهید یا درخواست کمک کنید",
    "pl": "Przejdź na członkostwo Premium|Otwórz panel członkostwa Premium|Zamknij to powiadomienie o członkostwie|Powiadomienia o członkostwie|Twoje członkostwo Premium jest aktywne.|Zobacz członkostwo Premium|Zarządzaj lub anuluj|Zarządzaj członkostwem lub anuluj je w Stripe|Darmowy członek|Do 10 otwartych próśb · widocznych przez 1 rok|Do 2 otwartych próśb · widocznych przez 1 miesiąc|Go and Help — wróć do mapy|Narzędzia mapy|Prośby o pomoc od jednej osoby|Zamknij prośby tej osoby|Zaoferuj pomoc lub poproś o pomoc",
    "pt": "Atualizar para a adesão Premium|Abrir o painel da adesão Premium|Fechar este aviso de adesão|Avisos de adesão|A sua adesão Premium está ativa.|Ver adesão Premium|Gerir ou cancelar|Gerir ou cancelar a sua adesão no Stripe|Membro gratuito|Até 10 pedidos abertos · visíveis durante 1 ano|Até 2 pedidos abertos · visíveis durante 1 mês|Go and Help — voltar ao mapa|Ferramentas do mapa|Pedidos de ajuda de uma pessoa|Fechar os pedidos desta pessoa|Ofereça ajuda ou peça ajuda",
    "ro": "Treci la abonamentul Premium|Deschide panoul abonamentului Premium|Închide această notificare despre abonament|Notificări despre abonament|Abonamentul tău Premium este activ.|Vezi abonamentul Premium|Gestionează sau anulează|Gestionează sau anulează abonamentul tău în Stripe|Membru gratuit|Până la 10 cereri deschise · vizibile timp de 1 an|Până la 2 cereri deschise · vizibile timp de 1 lună|Go and Help — înapoi la hartă|Instrumente pentru hartă|Cereri de ajutor de la o persoană|Închide cererile acestei persoane|Oferă ajutor sau cere ajutor",
    "sw": "Boresha hadi uanachama wa Premium|Fungua paneli ya uanachama wa Premium|Funga taarifa hii ya uanachama|Taarifa za uanachama|Uanachama wako wa Premium unatumika.|Ona uanachama wa Premium|Dhibiti au ghairi|Dhibiti au ghairi uanachama wako kwenye Stripe|Mwanachama wa bure|Hadi maombi 10 yaliyo wazi · yanaonekana kwa mwaka 1|Hadi maombi 2 yaliyo wazi · yanaonekana kwa mwezi 1|Go and Help — rudi kwenye ramani|Zana za ramani|Maombi ya msaada kutoka kwa mtu mmoja|Funga maombi ya mtu huyu|Toa msaada au omba msaada",
    "sv": "Uppgradera till Premium-medlemskap|Öppna panelen för Premium-medlemskap|Stäng det här medlemskapsmeddelandet|Medlemskapsmeddelanden|Ditt Premium-medlemskap är aktivt.|Visa Premium-medlemskap|Hantera eller avsluta|Hantera eller avsluta ditt medlemskap hos Stripe|Gratis medlem|Upp till 10 öppna förfrågningar · synliga i 1 år|Upp till 2 öppna förfrågningar · synliga i 1 månad|Go and Help — tillbaka till kartan|Kartverktyg|Hjälpförfrågningar från en person|Stäng den här personens förfrågningar|Erbjud hjälp eller be om hjälp",
    "ta": "பிரீமியம் உறுப்பினருக்கு மேம்படுத்தவும்|பிரீமியம் உறுப்பினர் பலகையைத் திறக்கவும்|இந்த உறுப்பினர் அறிவிப்பை மூடவும்|உறுப்பினர் அறிவிப்புகள்|உங்கள் பிரீமியம் உறுப்பினர் நிலை செயல்பாட்டில் உள்ளது.|பிரீமியம் உறுப்பினர் நிலையைப் பார்க்கவும்|நிர்வகிக்கவும் அல்லது ரத்து செய்யவும்|Stripe-இல் உங்கள் உறுப்பினர் நிலையை நிர்வகிக்கவும் அல்லது ரத்து செய்யவும்|இலவச உறுப்பினர்|அதிகபட்சம் 10 திறந்த கோரிக்கைகள் · 1 ஆண்டு வரை தெரியும்|அதிகபட்சம் 2 திறந்த கோரிக்கைகள் · 1 மாதம் வரை தெரியும்|Go and Help — வரைபடத்திற்குத் திரும்பு|வரைபடக் கருவிகள்|ஒரு கோரிக்கையாளரின் உதவிக் கோரிக்கைகள்|இந்த நபரின் கோரிக்கைகளை மூடவும்|உதவி வழங்கவும் அல்லது உதவி கோரவும்",
    "te": "ప్రీమియం సభ్యత్వానికి అప్‌గ్రేడ్ చేయండి|ప్రీమియం సభ్యత్వ ప్యానెల్‌ను తెరవండి|ఈ సభ్యత్వ నోటీసును మూసివేయండి|సభ్యత్వ నోటీసులు|మీ ప్రీమియం సభ్యత్వం క్రియాశీలంగా ఉంది.|ప్రీమియం సభ్యత్వాన్ని చూడండి|నిర్వహించండి లేదా రద్దు చేయండి|Stripeలో మీ సభ్యత్వాన్ని నిర్వహించండి లేదా రద్దు చేయండి|ఉచిత సభ్యుడు|గరిష్ఠంగా 10 తెరిచి ఉన్న అభ్యర్థనలు · 1 సంవత్సరం కనిపిస్తాయి|గరిష్ఠంగా 2 తెరిచి ఉన్న అభ్యర్థనలు · 1 నెల కనిపిస్తాయి|Go and Help — పటానికి తిరిగి వెళ్లండి|పటం సాధనాలు|ఒక అభ్యర్థి నుంచి సహాయ అభ్యర్థనలు|ఈ వ్యక్తి అభ్యర్థనలను మూసివేయండి|సహాయం అందించండి లేదా సహాయం కోరండి",
    "th": "อัปเกรดเป็นสมาชิกพรีเมียม|เปิดแผงสมาชิกพรีเมียม|ปิดการแจ้งเตือนสมาชิกนี้|การแจ้งเตือนสมาชิก|สมาชิกพรีเมียมของคุณใช้งานอยู่|ดูสมาชิกพรีเมียม|จัดการหรือยกเลิก|จัดการหรือยกเลิกสมาชิกของคุณใน Stripe|สมาชิกฟรี|คำขอที่เปิดอยู่สูงสุด 10 รายการ · แสดงเป็นเวลา 1 ปี|คำขอที่เปิดอยู่สูงสุด 2 รายการ · แสดงเป็นเวลา 1 เดือน|Go and Help — กลับไปที่แผนที่|เครื่องมือแผนที่|คำขอความช่วยเหลือจากผู้โพสต์หนึ่งคน|ปิดคำขอของผู้โพสต์คนนี้|เสนอความช่วยเหลือหรือขอความช่วยเหลือ",
    "tr": "Premium üyeliğe yükselt|Premium üyelik panelini aç|Bu üyelik bildirimini kapat|Üyelik bildirimleri|Premium üyeliğiniz etkin.|Premium Üyeliği Gör|Yönet veya iptal et|Üyeliğinizi Stripe üzerinden yönetin veya iptal edin|Ücretsiz üye|En fazla 10 açık talep · 1 yıl boyunca görünür|En fazla 2 açık talep · 1 ay boyunca görünür|Go and Help — haritaya dön|Harita araçları|Bir kişinin yardım talepleri|Bu kişinin taleplerini kapat|Yardım teklif et veya yardım iste",
    "vi": "Nâng cấp lên tư cách thành viên Premium|Mở bảng thành viên Premium|Đóng thông báo thành viên này|Thông báo thành viên|Tư cách thành viên Premium của bạn đang hoạt động.|Xem thành viên Premium|Quản lý hoặc hủy|Quản lý hoặc hủy tư cách thành viên của bạn trên Stripe|Thành viên miễn phí|Tối đa 10 yêu cầu đang mở · hiển thị trong 1 năm|Tối đa 2 yêu cầu đang mở · hiển thị trong 1 tháng|Go and Help — quay lại bản đồ|Công cụ bản đồ|Yêu cầu trợ giúp từ một người đăng|Đóng các yêu cầu của người này|Đề nghị giúp đỡ hoặc yêu cầu trợ giúp",
    "ru": "Перейти на премиум-членство|Открыть панель премиум-членства|Закрыть это уведомление о членстве|Уведомления о членстве|Ваше премиум-членство активно.|Посмотреть премиум-членство|Управлять или отменить|Управлять членством или отменить его в Stripe|Бесплатный участник|До 10 открытых запросов · видны в течение 1 года|До 2 открытых запросов · видны в течение 1 месяца|Go and Help — вернуться к карте|Инструменты карты|Запросы о помощи от одного автора|Закрыть запросы этого автора|Предложить помощь или попросить о помощи",
    "ur": "پریمیم رکنیت میں اپ گریڈ کریں|پریمیم رکنیت کا پینل کھولیں|رکنیت کا یہ نوٹس بند کریں|رکنیت کے نوٹس|آپ کی پریمیم رکنیت فعال ہے۔|پریمیم رکنیت دیکھیں|انتظام کریں یا منسوخ کریں|Stripe میں اپنی رکنیت کا انتظام کریں یا اسے منسوخ کریں|مفت رکن|زیادہ سے زیادہ 10 کھلی درخواستیں · 1 سال تک نظر آئیں گی|زیادہ سے زیادہ 2 کھلی درخواستیں · 1 ماہ تک نظر آئیں گی|Go and Help — نقشے پر واپس جائیں|نقشے کے اوزار|ایک درخواست گزار کی مدد کی درخواستیں|اس درخواست گزار کی درخواستیں بند کریں|مدد پیش کریں یا مدد طلب کریں",
}

_EXPECTED_LOCALES = {
    code for code, _ in SETTINGS_LANGUAGE_OPTIONS if code != "en"
}
if (
    len(MEMBERSHIP_MAP_COPY_KEYS) != 16
    or len(set(MEMBERSHIP_MAP_COPY_KEYS)) != 16
):
    raise ValueError("Membership/map source coverage is invalid")
if (
    set(MEMBERSHIP_MAP_COPY_ROWS) != _EXPECTED_LOCALES
    or len(_EXPECTED_LOCALES) != 38
):
    raise ValueError("Membership/map locale coverage is incomplete")

MEMBERSHIP_MAP_COPY_CATALOGS: dict[str, dict[str, str]] = {
    code: dict(zip(MEMBERSHIP_MAP_COPY_KEYS, row.split("|"), strict=True))
    for code, row in MEMBERSHIP_MAP_COPY_ROWS.items()
}

for _locale, _entries in MEMBERSHIP_MAP_COPY_CATALOGS.items():
    if tuple(_entries) != MEMBERSHIP_MAP_COPY_KEYS:
        raise ValueError(f"Invalid membership/map keys: {_locale}")
    if len(set(_entries.values())) != len(MEMBERSHIP_MAP_COPY_KEYS):
        raise ValueError(f"Repeated membership/map translation: {_locale}")
    for _source, _value in _entries.items():
        if not _value.strip() or _value.casefold() == _source.casefold():
            raise ValueError(
                f"Invalid membership/map phrase: {_locale}: {_source}"
            )
        if Counter(
            name for _, name, _, _ in Formatter().parse(_value) if name
        ) != Counter(
            name for _, name, _, _ in Formatter().parse(_source) if name
        ):
            raise ValueError(f"Invalid membership/map placeholders: {_locale}")
    if (
        "10" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[9]]
        or "1" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[9]]
    ):
        raise ValueError(f"Invalid annual request limit: {_locale}")
    if (
        "2" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[10]]
        or "1" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[10]]
    ):
        raise ValueError(f"Invalid monthly request limit: {_locale}")
    if "Stripe" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[7]]:
        raise ValueError(f"Stripe name missing: {_locale}")
    if "Go and Help" not in _entries[MEMBERSHIP_MAP_COPY_KEYS[11]]:
        raise ValueError(f"Go and Help name missing: {_locale}")
