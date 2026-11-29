import reflex as rx

from collections import Counter
from string import Formatter

from app.models import SETTINGS_LANGUAGE_OPTIONS

COMMUNITY_SEARCH_COPY_KEYS: tuple[str, ...] = (
    "Search from one or multiple fields",
    "Search again",
    "Accept their request",
    "Already contacts",
    "Start with any single detail",
    "A first name, a handle, a country or a city — that's all you need to find someone on the board.",
    "Nobody matches that yet",
    "Try a shorter name, just the @username, or search by country only.",
    "no handle yet",
)
COMMUNITY_SEARCH_COPY_ROWS: dict[str, str] = {
    "am": "በአንድ ወይም በብዙ መስኮች ይፈልጉ|እንደገና ፈልግ|ጥያቄያቸውን ተቀበል|አስቀድማችሁ እውቂያዎች ናችሁ|በማንኛውም አንድ ዝርዝር ይጀምሩ|የመጀመሪያ ስም፣ የተጠቃሚ ስም፣ አገር ወይም ከተማ — በመድረኩ ላይ አንድን ሰው ለማግኘት ይህ ብቻ ይበቃል።|እስካሁን ከፍለጋው ጋር የሚዛመድ ሰው የለም|አጭር ስም፣ @username ብቻ፣ ወይም አገር ብቻ በመጠቀም ይፈልጉ።|ገና የተጠቃሚ ስም የለም",
    "ar": "ابحث باستخدام حقل واحد أو عدة حقول|ابحث مجددًا|اقبل طلبهم|أنتما بالفعل ضمن جهات الاتصال|ابدأ بأي معلومة واحدة|اسم أول أو اسم مستخدم أو بلد أو مدينة — هذا كل ما تحتاجه للعثور على شخص في لوحة المجتمع.|لا أحد يطابق هذا البحث حتى الآن|جرّب اسمًا أقصر، أو @username فقط، أو ابحث بالبلد وحده.|لا يوجد اسم مستخدم بعد",
    "bn": "একটি বা একাধিক ঘর ব্যবহার করে খুঁজুন|আবার খুঁজুন|তাঁর অনুরোধ গ্রহণ করুন|ইতিমধ্যেই পরিচিতির তালিকায় আছেন|যেকোনো একটি তথ্য দিয়ে শুরু করুন|নামের প্রথম অংশ, ব্যবহারকারীর নাম, দেশ বা শহর — বোর্ডে কাউকে খুঁজে পেতে এটুকুই যথেষ্ট।|এখনও এই অনুসন্ধানের সঙ্গে কারও মিল পাওয়া যায়নি|আরও ছোট নাম, শুধু @username, অথবা শুধু দেশ দিয়ে খুঁজে দেখুন।|এখনও ব্যবহারকারীর নাম নেই",
    "my": "အကွက်တစ်ခု သို့မဟုတ် အကွက်များစွာဖြင့် ရှာပါ|ထပ်မံရှာရန်|သူတို့၏ တောင်းဆိုချက်ကို လက်ခံရန်|အဆက်အသွယ်စာရင်းတွင် ရှိပြီးဖြစ်သည်|အချက်အလက်တစ်ခုခုဖြင့် စတင်ပါ|အမည်၊ အသုံးပြုသူအမည်၊ နိုင်ငံ သို့မဟုတ် မြို့ — ဘုတ်ပေါ်တွင် တစ်ဦးဦးကို ရှာရန် ထိုအချက်တစ်ခုသာ လိုအပ်ပါသည်။|ယခုရှာဖွေမှုနှင့် ကိုက်ညီသူ မရှိသေးပါ|ပိုတိုသောအမည်၊ @username တစ်ခုတည်း သို့မဟုတ် နိုင်ငံတစ်ခုတည်းဖြင့် ရှာကြည့်ပါ။|အသုံးပြုသူအမည် မရှိသေးပါ",
    "zh": "使用一个或多个字段搜索|重新搜索|接受对方的请求|已是联系人|从任意一条信息开始|名字、用户名、国家或城市——只需其中一项，就能在社区版面上找到某个人。|暂时没有匹配的人|试试更短的名字、只输入 @username，或仅按国家搜索。|尚无用户名",
    "cs": "Hledejte podle jednoho nebo více polí|Hledat znovu|Přijmout jejich žádost|Už jste v kontaktech|Začněte libovolným jediným údajem|Křestní jméno, uživatelské jméno, země nebo město — to je vše, co potřebujete, abyste na nástěnce někoho našli.|Zatím nikdo neodpovídá hledání|Zkuste kratší jméno, jen @username nebo hledejte pouze podle země.|zatím bez uživatelského jména",
    "da": "Søg med ét eller flere felter|Søg igen|Acceptér deres anmodning|I er allerede kontakter|Start med en enkelt oplysning|Et fornavn, et brugernavn, et land eller en by — det er alt, du behøver for at finde nogen på opslagstavlen.|Ingen matcher søgningen endnu|Prøv et kortere navn, kun @username, eller søg kun efter land.|intet brugernavn endnu",
    "nl": "Zoek met één of meerdere velden|Opnieuw zoeken|Hun verzoek accepteren|Jullie zijn al contacten|Begin met één willekeurig gegeven|Een voornaam, gebruikersnaam, land of stad — dat is alles wat je nodig hebt om iemand op het prikbord te vinden.|Nog niemand komt overeen met je zoekopdracht|Probeer een kortere naam, alleen @username, of zoek uitsluitend op land.|nog geen gebruikersnaam",
    "fi": "Hae yhden tai useamman kentän avulla|Hae uudelleen|Hyväksy heidän pyyntönsä|Olette jo yhteystiedoissa|Aloita mistä tahansa yhdestä tiedosta|Etunimi, käyttäjänimi, maa tai kaupunki — siinä kaikki, mitä tarvitset löytääksesi jonkun ilmoitustaululta.|Hakua vastaavaa henkilöä ei vielä löytynyt|Kokeile lyhyempää nimeä, pelkkää @username-tunnusta tai hae vain maan perusteella.|ei vielä käyttäjänimeä",
    "fr": "Recherchez avec un ou plusieurs champs|Rechercher à nouveau|Accepter sa demande|Vous êtes déjà en contact|Commencez par une seule information|Un prénom, un nom d’utilisateur, un pays ou une ville — c’est tout ce qu’il vous faut pour trouver quelqu’un sur le tableau communautaire.|Personne ne correspond à cette recherche pour le moment|Essayez un nom plus court, uniquement @username, ou recherchez seulement par pays.|pas encore de nom d’utilisateur",
    "de": "Suche mit einem oder mehreren Feldern|Erneut suchen|Anfrage annehmen|Ihr seid bereits Kontakte|Beginne mit einer beliebigen einzelnen Angabe|Ein Vorname, ein Benutzername, ein Land oder eine Stadt — mehr brauchst du nicht, um jemanden auf der Pinnwand zu finden.|Noch niemand passt zu dieser Suche|Versuche einen kürzeren Namen, nur @username oder suche ausschließlich nach Land.|noch kein Benutzername",
    "el": "Αναζητήστε με ένα ή περισσότερα πεδία|Αναζήτηση ξανά|Αποδεχτείτε το αίτημά τους|Είστε ήδη επαφές|Ξεκινήστε με οποιοδήποτε ένα στοιχείο|Ένα μικρό όνομα, ένα όνομα χρήστη, μια χώρα ή μια πόλη — αυτά αρκούν για να βρείτε κάποιον στον πίνακα της κοινότητας.|Δεν βρέθηκε ακόμη κανείς που να ταιριάζει|Δοκιμάστε ένα πιο σύντομο όνομα, μόνο το @username ή αναζητήστε μόνο με βάση τη χώρα.|δεν υπάρχει ακόμη όνομα χρήστη",
    "gu": "એક અથવા અનેક ખાના દ્વારા શોધો|ફરી શોધો|તેમની વિનંતી સ્વીકારો|પહેલેથી જ સંપર્કોમાં છો|કોઈપણ એક વિગતથી શરૂઆત કરો|પ્રથમ નામ, વપરાશકર્તાનું નામ, દેશ કે શહેર — બોર્ડ પર કોઈને શોધવા માટે એટલું જ પૂરતું છે.|હજી આ શોધ સાથે કોઈ મેળ ખાતું નથી|ટૂંકું નામ, ફક્ત @username અથવા ફક્ત દેશ દ્વારા શોધી જુઓ.|હજી વપરાશકર્તાનું નામ નથી",
    "he": "חפשו בעזרת שדה אחד או כמה שדות|חפשו שוב|קבלו את הבקשה שלהם|אתם כבר אנשי קשר|התחילו עם פרט אחד כלשהו|שם פרטי, שם משתמש, מדינה או עיר — זה כל מה שצריך כדי למצוא מישהו בלוח הקהילה.|עדיין אין התאמה לחיפוש|נסו שם קצר יותר, רק @username, או חפשו לפי מדינה בלבד.|עדיין אין שם משתמש",
    "hi": "एक या कई फ़ील्ड से खोजें|फिर खोजें|उनका अनुरोध स्वीकार करें|आप पहले से संपर्कों में हैं|किसी भी एक जानकारी से शुरू करें|पहला नाम, उपयोगकर्ता नाम, देश या शहर — बोर्ड पर किसी को ढूँढने के लिए बस इतना ही चाहिए।|अभी इस खोज से कोई मेल नहीं मिला|छोटा नाम, केवल @username, या सिर्फ़ देश से खोजकर देखें।|अभी उपयोगकर्ता नाम नहीं है",
    "hu": "Keress egy vagy több mező alapján|Keresés újra|Kérés elfogadása|Már kapcsolatban vagytok|Kezdd bármelyik egyetlen adattal|Egy keresztnév, felhasználónév, ország vagy város — ennyi elég ahhoz, hogy megtalálj valakit a közösségi táblán.|Még senki sem felel meg a keresésnek|Próbálj rövidebb nevet, csak az @username nevet, vagy keress kizárólag ország alapján.|még nincs felhasználónév",
    "id": "Cari menggunakan satu atau beberapa kolom|Cari lagi|Terima permintaannya|Sudah menjadi kontak|Mulai dengan satu informasi apa saja|Nama depan, nama pengguna, negara, atau kota — itu saja yang Anda perlukan untuk menemukan seseorang di papan komunitas.|Belum ada yang cocok dengan pencarian ini|Coba nama yang lebih pendek, hanya @username, atau cari berdasarkan negara saja.|belum ada nama pengguna",
    "it": "Cerca usando uno o più campi|Cerca di nuovo|Accetta la sua richiesta|Siete già in contatto|Inizia con un solo dettaglio qualsiasi|Un nome, un nome utente, un paese o una città — è tutto ciò che ti serve per trovare qualcuno sulla bacheca.|Nessuno corrisponde ancora alla ricerca|Prova un nome più breve, solo @username, oppure cerca soltanto per paese.|nessun nome utente ancora",
    "ja": "1つまたは複数の項目で検索|もう一度検索|相手のリクエストを承認|すでに連絡先に登録済み|どれか1つの情報から始めましょう|名前、ユーザー名、国、都市のいずれか1つがあれば、掲示板で誰かを見つけられます。|まだ一致する人が見つかりません|短い名前や @username だけで試すか、国だけで検索してみてください。|ユーザー名はまだありません",
    "kn": "ಒಂದು ಅಥವಾ ಹಲವು ಕ್ಷೇತ್ರಗಳಿಂದ ಹುಡುಕಿ|ಮತ್ತೆ ಹುಡುಕಿ|ಅವರ ವಿನಂತಿಯನ್ನು ಸ್ವೀಕರಿಸಿ|ಈಗಾಗಲೇ ಸಂಪರ್ಕದಲ್ಲಿದ್ದೀರಿ|ಯಾವುದೇ ಒಂದು ವಿವರದಿಂದ ಪ್ರಾರಂಭಿಸಿ|ಮೊದಲ ಹೆಸರು, ಬಳಕೆದಾರರ ಹೆಸರು, ದೇಶ ಅಥವಾ ನಗರ — ಬೋರ್ಡ್‌ನಲ್ಲಿ ಯಾರನ್ನಾದರೂ ಹುಡುಕಲು ಇಷ್ಟೇ ಸಾಕು.|ಈ ಹುಡುಕಾಟಕ್ಕೆ ಹೊಂದುವವರು ಇನ್ನೂ ಸಿಕ್ಕಿಲ್ಲ|ಚಿಕ್ಕ ಹೆಸರು, ಕೇವಲ @username ಅಥವಾ ದೇಶದಿಂದ ಮಾತ್ರ ಹುಡುಕಿ ನೋಡಿ.|ಇನ್ನೂ ಬಳಕೆದಾರರ ಹೆಸರಿಲ್ಲ",
    "ko": "하나 이상의 항목으로 검색하세요|다시 검색|상대방의 요청 수락|이미 연락처에 등록됨|어떤 정보든 하나만 입력해 보세요|이름, 사용자 이름, 국가 또는 도시 중 하나만 있으면 게시판에서 누군가를 찾을 수 있습니다.|아직 검색에 맞는 사람이 없습니다|더 짧은 이름이나 @username만 입력하거나 국가만으로 검색해 보세요.|아직 사용자 이름이 없음",
    "ml": "ഒന്നോ ഒന്നിലധികമോ വിവരപ്പാടങ്ങൾ ഉപയോഗിച്ച് തിരയുക|വീണ്ടും തിരയുക|അവരുടെ അഭ്യർത്ഥന സ്വീകരിക്കുക|ഇതിനകം ബന്ധപ്പെടാവുന്നവരുടെ പട്ടികയിലുണ്ട്|ഏതെങ്കിലും ഒരു വിവരത്തിൽനിന്ന് തുടങ്ങുക|പേര്, ഉപയോക്തൃനാമം, രാജ്യം അല്ലെങ്കിൽ നഗരം — ബോർഡിൽ ഒരാളെ കണ്ടെത്താൻ ഇതിലൊന്ന് മാത്രം മതി.|ഈ തിരയലുമായി പൊരുത്തപ്പെടുന്ന ആരെയും ഇതുവരെ കണ്ടെത്തിയില്ല|ചെറിയ പേര്, @username മാത്രം, അല്ലെങ്കിൽ രാജ്യം മാത്രം ഉപയോഗിച്ച് തിരഞ്ഞുനോക്കുക.|ഇതുവരെ ഉപയോക്തൃനാമമില്ല",
    "mr": "एक किंवा अनेक रकान्यांमधून शोधा|पुन्हा शोधा|त्यांची विनंती स्वीकारा|आधीच संपर्कात आहात|कोणत्याही एका माहितीपासून सुरुवात करा|पहिले नाव, वापरकर्तानाव, देश किंवा शहर — बोर्डवर कोणाला शोधण्यासाठी एवढेच पुरेसे आहे.|अद्याप या शोधाशी जुळणारे कोणी सापडले नाही|छोटे नाव, फक्त @username किंवा केवळ देशानुसार शोधून पाहा.|अद्याप वापरकर्तानाव नाही",
    "ne": "एउटा वा धेरै विवरणका खानाबाट खोज्नुहोस्|फेरि खोज्नुहोस्|उहाँको अनुरोध स्वीकार गर्नुहोस्|पहिल्यै सम्पर्कमा हुनुहुन्छ|कुनै पनि एउटा विवरणबाट सुरु गर्नुहोस्|पहिलो नाम, प्रयोगकर्ता नाम, देश वा सहर — बोर्डमा कसैलाई भेट्टाउन यत्ति भए पुग्छ।|अहिलेसम्म खोजसँग मिल्ने कोही भेटिएन|छोटो नाम, केवल @username वा देशका आधारमा मात्र खोजेर हेर्नुहोस्।|अहिलेसम्म प्रयोगकर्ता नाम छैन",
    "fa": "با یک یا چند فیلد جستجو کنید|دوباره جستجو کنید|درخواستشان را بپذیرید|از قبل در مخاطبان هستید|با هر یک از اطلاعات شروع کنید|نام کوچک، نام کاربری، کشور یا شهر — همین برای یافتن کسی در تابلوی جامعه کافی است.|هنوز کسی با این جستجو مطابقت ندارد|نامی کوتاه‌تر، فقط @username، یا جستجو تنها بر اساس کشور را امتحان کنید.|هنوز نام کاربری ندارد",
    "pl": "Szukaj za pomocą jednego lub kilku pól|Szukaj ponownie|Zaakceptuj ich prośbę|Jesteście już w kontaktach|Zacznij od dowolnej jednej informacji|Imię, nazwa użytkownika, kraj lub miasto — to wszystko, czego potrzebujesz, aby znaleźć kogoś na tablicy społeczności.|Na razie nikt nie pasuje do wyszukiwania|Spróbuj krótszego imienia, samego @username lub szukaj tylko według kraju.|jeszcze bez nazwy użytkownika",
    "pt": "Pesquise com um ou vários campos|Pesquisar novamente|Aceitar o pedido desta pessoa|Já estão nos contactos|Comece por qualquer informação|Um nome próprio, um nome de utilizador, um país ou uma cidade — é tudo o que precisa para encontrar alguém no quadro da comunidade.|Ainda ninguém corresponde à pesquisa|Experimente um nome mais curto, apenas @username, ou pesquise só pelo país.|ainda sem nome de utilizador",
    "ro": "Caută folosind unul sau mai multe câmpuri|Caută din nou|Acceptă cererea acestei persoane|Sunteți deja în contacte|Începe cu orice informație|Un prenume, un nume de utilizator, o țară sau un oraș — atât îți trebuie pentru a găsi pe cineva pe panoul comunității.|Încă nu există persoane care să corespundă căutării|Încearcă un nume mai scurt, doar @username, sau caută numai după țară.|încă fără nume de utilizator",
    "ru": "Ищите по одному или нескольким полям|Искать снова|Принять их запрос|Вы уже в контактах|Начните с любой одной детали|Имя, имя пользователя, страна или город — этого достаточно, чтобы найти кого-нибудь на доске сообщества.|Пока никто не соответствует поиску|Попробуйте более короткое имя, только @username или поиск лишь по стране.|имени пользователя пока нет",
    "es": "Busca con uno o varios campos|Buscar de nuevo|Aceptar su solicitud|Ya sois contactos|Empieza con un solo dato cualquiera|Un nombre, un nombre de usuario, un país o una ciudad — es todo lo que necesitas para encontrar a alguien en el tablón.|Todavía nadie coincide con esa búsqueda|Prueba un nombre más corto, solo @username, o busca únicamente por país.|todavía sin nombre de usuario",
    "sw": "Tafuta kwa kutumia sehemu moja au kadhaa|Tafuta tena|Kubali ombi lao|Tayari mko kwenye anwani za mawasiliano|Anza na taarifa yoyote moja|Jina la kwanza, jina la mtumiaji, nchi au jiji — hiyo tu inatosha kumpata mtu kwenye ubao wa jumuiya.|Bado hakuna anayelingana na utafutaji huo|Jaribu jina fupi zaidi, @username pekee, au tafuta kwa nchi tu.|bado hakuna jina la mtumiaji",
    "sv": "Sök med ett eller flera fält|Sök igen|Acceptera deras förfrågan|Ni är redan kontakter|Börja med en enda valfri uppgift|Ett förnamn, ett användarnamn, ett land eller en stad — det är allt du behöver för att hitta någon på anslagstavlan.|Ingen matchar sökningen ännu|Prova ett kortare namn, bara @username, eller sök enbart efter land.|inget användarnamn ännu",
    "ta": "ஒன்று அல்லது பல புலங்களைப் பயன்படுத்தித் தேடுங்கள்|மீண்டும் தேடுங்கள்|அவரது கோரிக்கையை ஏற்கவும்|ஏற்கனவே தொடர்புப் பட்டியலில் உள்ளீர்கள்|ஏதேனும் ஒரு விவரத்துடன் தொடங்குங்கள்|முதல் பெயர், பயனர்பெயர், நாடு அல்லது நகரம் — பலகையில் ஒருவரைக் கண்டுபிடிக்க இவற்றில் ஒன்று மட்டுமே போதும்.|இந்தத் தேடலுக்குப் பொருந்தும் யாரும் இன்னும் கிடைக்கவில்லை|குறுகிய பெயர், @username மட்டும் அல்லது நாட்டை மட்டும் பயன்படுத்தித் தேடிப் பாருங்கள்.|இன்னும் பயனர்பெயர் இல்லை",
    "te": "ఒకటి లేదా అనేక ఖానాలతో శోధించండి|మళ్లీ శోధించండి|వారి అభ్యర్థనను అంగీకరించండి|ఇప్పటికే పరిచయాల జాబితాలో ఉన్నారు|ఏదైనా ఒక్క వివరంతో ప్రారంభించండి|మొదటి పేరు, వినియోగదారు పేరు, దేశం లేదా నగరం — బోర్డులో ఎవరినైనా కనుగొనడానికి వీటిలో ఒక్కటి చాలు.|ఈ శోధనకు సరిపోలే వారెవరూ ఇంకా దొరకలేదు|చిన్న పేరు, కేవలం @username లేదా దేశంతో మాత్రమే శోధించి చూడండి.|ఇంకా వినియోగదారు పేరు లేదు",
    "th": "ค้นหาด้วยช่องเดียวหรือหลายช่อง|ค้นหาอีกครั้ง|ยอมรับคำขอของเขา|เป็นผู้ติดต่อกันแล้ว|เริ่มด้วยข้อมูลใดก็ได้เพียงอย่างเดียว|ชื่อจริง ชื่อผู้ใช้ ประเทศ หรือเมือง — เพียงอย่างใดอย่างหนึ่งก็พอที่จะค้นหาใครสักคนบนกระดานชุมชน|ยังไม่พบใครที่ตรงกับการค้นหานี้|ลองใช้ชื่อที่สั้นลง ใช้เพียง @username หรือค้นหาด้วยประเทศเท่านั้น|ยังไม่มีชื่อผู้ใช้",
    "tr": "Bir veya birden fazla alanla arayın|Yeniden ara|İsteklerini kabul et|Zaten kişilerinize ekli|Herhangi bir tek bilgiyle başlayın|Bir ad, kullanıcı adı, ülke veya şehir — topluluk panosunda birini bulmak için bunlardan biri yeterli.|Henüz aramaya uyan kimse yok|Daha kısa bir ad, yalnızca @username veya sadece ülkeye göre aramayı deneyin.|henüz kullanıcı adı yok",
    "ur": "ایک یا کئی خانوں کی مدد سے تلاش کریں|دوبارہ تلاش کریں|ان کی درخواست قبول کریں|پہلے سے رابطوں میں ہیں|کسی بھی ایک تفصیل سے شروع کریں|پہلا نام، صارف نام، ملک یا شہر — بورڈ پر کسی کو ڈھونڈنے کے لیے ان میں سے ایک ہی کافی ہے۔|ابھی اس تلاش سے کوئی مطابقت نہیں ملی|مختصر نام، صرف @username یا صرف ملک کی مدد سے تلاش کر کے دیکھیں۔|ابھی صارف نام نہیں ہے",
    "vi": "Tìm bằng một hoặc nhiều trường|Tìm lại|Chấp nhận yêu cầu của họ|Đã là người liên hệ|Bắt đầu với bất kỳ một thông tin nào|Tên, tên người dùng, quốc gia hoặc thành phố — chỉ cần một trong số đó để tìm ai đó trên bảng cộng đồng.|Chưa có ai phù hợp với tìm kiếm này|Thử tên ngắn hơn, chỉ @username, hoặc chỉ tìm theo quốc gia.|chưa có tên người dùng",
}

if (
    len(COMMUNITY_SEARCH_COPY_KEYS) != 9
    or len(set(COMMUNITY_SEARCH_COPY_KEYS)) != 9
):
    raise ValueError("Invalid Community search source coverage")
if set(COMMUNITY_SEARCH_COPY_ROWS) != {
    code for code, _ in SETTINGS_LANGUAGE_OPTIONS if code != "en"
}:
    raise ValueError("Incomplete Community search locale coverage")

COMMUNITY_SEARCH_COPY_CATALOGS: dict[str, dict[str, str]] = {
    code: dict(zip(COMMUNITY_SEARCH_COPY_KEYS, row.split("|"), strict=True))
    for code, row in COMMUNITY_SEARCH_COPY_ROWS.items()
}
for _code, _entries in COMMUNITY_SEARCH_COPY_CATALOGS.items():
    for _source, _value in _entries.items():
        if not _value.strip() or _value.casefold() == _source.casefold():
            raise ValueError(
                f"Invalid Community search phrase: {_code}: {_source}"
            )
        if Counter(
            name for _, name, _, _ in Formatter().parse(_value) if name
        ) != Counter(
            name for _, name, _, _ in Formatter().parse(_source) if name
        ):
            raise ValueError(
                f"Invalid Community search slots: {_code}: {_source}"
            )
        if _value.count("@username") != _source.count("@username"):
            raise ValueError(
                f"Invalid Community search token: {_code}: {_source}"
            )
