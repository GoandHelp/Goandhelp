from string import Formatter

from app.models import SETTINGS_LANGUAGE_OPTIONS

CAPTION_TEMPLATE_KEYS: tuple[str, ...] = (
    "Admin note: {note}",
    "{score}/100 give score",
    "{count} helped",
)

CAPTION_TEMPLATE_ROWS: dict[str, str] = {
    "am": "የአስተዳዳሪ ማስታወሻ፦ {note}|{score}/100 ለተሰጠ እርዳታ የተሰጠ ውጤት|{count} ጊዜ እርዳታ ሰጥቷል",
    "ar": "ملاحظة المشرف: {note}|{score}/100 درجة المساعدة المقدمة|تقديم المساعدة {count} مرة",
    "bn": "প্রশাসকের নোট: {note}|{score}/100 প্রদত্ত সহায়তার স্কোর|{count} বার সাহায্য করেছেন",
    "my": "စီမံခန့်ခွဲသူ၏ မှတ်ချက်: {note}|{score}/100 ပေးခဲ့သော အကူအညီ၏ ရမှတ်|{count} ကြိမ် ကူညီပေးခဲ့သည်",
    "zh": "管理员备注：{note}|{score}/100 助人评分|已帮助 {count} 次",
    "cs": "Poznámka správce: {note}|{score}/100 bodů za poskytnutou pomoc|{count}krát poskytnutá pomoc",
    "da": "Administratorens note: {note}|{score}/100 point for ydet hjælp|Hjulpet {count} gange",
    "nl": "Beheerdersnotitie: {note}|{score}/100 punten voor geboden hulp|{count} keer geholpen",
    "fi": "Ylläpitäjän huomautus: {note}|{score}/100 pistettä annetusta avusta|Autettu {count} kertaa",
    "fr": "Note de l’administration : {note}|{score}/100 pour l’aide apportée|{count} aides apportées",
    "de": "Anmerkung der Verwaltung: {note}|{score}/100 Punkte für geleistete Hilfe|{count}-mal geholfen",
    "el": "Σημείωση διαχειριστή: {note}|{score}/100 βαθμοί για την προσφερόμενη βοήθεια|Βοήθησε {count} φορές",
    "gu": "વ્યવસ્થાપકની નોંધ: {note}|{score}/100 આપેલી મદદનો સ્કોર|{count} વાર મદદ કરી",
    "he": "הערת מנהל: {note}|{score}/100 נקודות על העזרה שניתנה|מתן עזרה {count} פעמים",
    "hi": "प्रशासक की टिप्पणी: {note}|{score}/100 दी गई मदद का स्कोर|{count} बार मदद की",
    "hu": "Adminisztrátori megjegyzés: {note}|{score}/100 pont a nyújtott segítségért|{count} alkalommal segített",
    "id": "Catatan administrator: {note}|{score}/100 skor bantuan yang diberikan|Membantu {count} kali",
    "it": "Nota dell’amministratore: {note}|{score}/100 punti per l’aiuto offerto|Ha aiutato {count} volte",
    "ja": "管理者メモ：{note}|{score}/100 助けた実績のスコア|{count} 回助けました",
    "kn": "ನಿರ್ವಾಹಕರ ಟಿಪ್ಪಣಿ: {note}|{score}/100 ನೀಡಿದ ಸಹಾಯದ ಅಂಕ|{count} ಬಾರಿ ಸಹಾಯ ಮಾಡಿದ್ದಾರೆ",
    "ko": "관리자 메모: {note}|{score}/100 제공한 도움 점수|{count}회 도움을 주었습니다",
    "ml": "അഡ്മിനിസ്ട്രേറ്ററുടെ കുറിപ്പ്: {note}|{score}/100 നൽകിയ സഹായത്തിന്റെ സ്കോർ|{count} തവണ സഹായിച്ചു",
    "mr": "प्रशासकाची नोंद: {note}|{score}/100 दिलेल्या मदतीचे गुण|{count} वेळा मदत केली",
    "ne": "प्रशासकको टिप्पणी: {note}|{score}/100 दिएको सहयोगको अंक|{count} पटक सहयोग गर्नुभयो",
    "fa": "یادداشت مدیر: {note}|{score}/100 امتیاز کمک ارائه‌شده|{count} بار کمک کرده است",
    "pl": "Notatka administratora: {note}|{score}/100 punktów za udzieloną pomoc|Udzielona pomoc: {count} razy",
    "pt": "Nota do administrador: {note}|{score}/100 pontos pela ajuda prestada|Ajudou {count} vezes",
    "ro": "Notă de administrator: {note}|{score}/100 puncte pentru ajutorul oferit|A ajutat de {count} ori",
    "ru": "Примечание администратора: {note}|{score}/100 баллов за оказанную помощь|Помогал(а) {count} раз",
    "es": "Nota del administrador: {note}|{score}/100 puntos por la ayuda prestada|Ha ayudado {count} veces",
    "sw": "Dokezo la msimamizi: {note}|{score}/100 alama za msaada uliotolewa|Alisaidia mara {count}",
    "sv": "Administratörens anteckning: {note}|{score}/100 poäng för given hjälp|Hjälpt {count} gånger",
    "ta": "நிர்வாகியின் குறிப்பு: {note}|{score}/100 வழங்கிய உதவிக்கான மதிப்பெண்|{count} முறை உதவியுள்ளார்",
    "te": "నిర్వాహకుడి గమనిక: {note}|{score}/100 అందించిన సహాయానికి స్కోరు|{count} సార్లు సహాయం చేశారు",
    "th": "หมายเหตุจากผู้ดูแลระบบ: {note}|{score}/100 คะแนนจากการช่วยเหลือที่มอบให้|ช่วยเหลือแล้ว {count} ครั้ง",
    "tr": "Yönetici notu: {note}|{score}/100 verilen yardım puanı|{count} kez yardım etti",
    "ur": "منتظم کا نوٹ: {note}|{score}/100 دی گئی مدد کا اسکور|{count} مرتبہ مدد کی",
    "vi": "Ghi chú của quản trị viên: {note}|{score}/100 điểm cho sự giúp đỡ đã cung cấp|Đã giúp đỡ {count} lần",
}

_EXPECTED_KEYS = (
    "Admin note: {note}",
    "{score}/100 give score",
    "{count} helped",
)
_EXPECTED_LOCALES = {
    code for code, _label in SETTINGS_LANGUAGE_OPTIONS if code != "en"
}

if CAPTION_TEMPLATE_KEYS != _EXPECTED_KEYS:
    raise ValueError("Caption template sources do not match the approved set")
if set(CAPTION_TEMPLATE_ROWS) != _EXPECTED_LOCALES:
    raise ValueError("Caption template locale coverage is incomplete")

CAPTION_TEMPLATE_CATALOGS: dict[str, dict[str, str]] = {
    locale: dict(zip(CAPTION_TEMPLATE_KEYS, row.split("|"), strict=True))
    for locale, row in CAPTION_TEMPLATE_ROWS.items()
}

_formatter = Formatter()
for _locale, _entries in CAPTION_TEMPLATE_CATALOGS.items():
    if set(_entries) != set(CAPTION_TEMPLATE_KEYS):
        raise ValueError(
            f"Caption template sources are incomplete for {_locale}"
        )
    if len(set(_entries.values())) != len(CAPTION_TEMPLATE_KEYS):
        raise ValueError(f"Caption template phrases are cloned for {_locale}")
    for _source, _value in _entries.items():
        if not _value.strip():
            raise ValueError(
                f"Caption template is empty for {_locale}: {_source}"
            )
        _source_slots = [
            field for _, field, _, _ in _formatter.parse(_source) if field
        ]
        _value_slots = [
            field for _, field, _, _ in _formatter.parse(_value) if field
        ]
        if _source_slots != _value_slots:
            raise ValueError(
                f"Caption template slots differ for {_locale}: {_source}"
            )
