"""Policy source inventory and validated offline catalogs.

Only authored document fields and reader chrome are eligible for this catalog.
The inventory is complete; translation coverage is intentionally reported
separately and must not be inferred from the number of registered locales.
"""

from collections import Counter
from string import Formatter

from app.policies import POLICY_DOCUMENTS
from app.policy_catalog_agreement_french import AGREEMENT_FRENCH_ROWS
from app.policy_catalog_agreement_german import AGREEMENT_GERMAN_ROWS
from app.policy_catalog_agreement_russian_urdu import (
    AGREEMENT_RUSSIAN_URDU_ROWS,
)
from app.policy_catalog_chrome import POLICY_CHROME_KEYS, POLICY_CHROME_ROWS
from app.policy_catalog_credits_asian import CREDITS_ASIAN_ROWS
from app.policy_catalog_credits_european import CREDITS_EUROPEAN_ROWS
from app.policy_catalog_credits_global import CREDITS_GLOBAL_ROWS
from app.policy_catalog_privacy import PRIVACY_ROWS
from app.policy_catalog_howto_french import HOWTO_FRENCH_ROWS
from app.policy_catalog_howto_german import HOWTO_GERMAN_ROWS
from app.policy_catalog_privacy_german import PRIVACY_GERMAN_ROWS
from app.policy_catalog_howto_russian_urdu import HOWTO_RUSSIAN_URDU_ROWS
from app.policy_catalog_howto_spanish import HOWTO_SPANISH_ROWS
from app.policy_catalog_privacy_spanish import PRIVACY_SPANISH_ROWS
from app.policy_catalog_agreement_spanish import AGREEMENT_SPANISH_ROWS
from app.policy_catalog_howto_italian import HOWTO_ITALIAN_ROWS
from app.policy_catalog_privacy_italian import PRIVACY_ITALIAN_ROWS
from app.policy_catalog_agreement_italian import AGREEMENT_ITALIAN_ROWS
from app.policy_catalog_howto_portuguese import HOWTO_PORTUGUESE_ROWS
from app.policy_catalog_privacy_portuguese import PRIVACY_PORTUGUESE_ROWS
from app.policy_catalog_agreement_portuguese import AGREEMENT_PORTUGUESE_ROWS
from app.policy_catalog_howto_dutch import HOWTO_DUTCH_ROWS
from app.policy_catalog_privacy_dutch import PRIVACY_DUTCH_ROWS
from app.policy_catalog_agreement_dutch import AGREEMENT_DUTCH_ROWS
from app.policy_catalog_howto_swedish import HOWTO_SWEDISH_ROWS
from app.policy_catalog_privacy_swedish import PRIVACY_SWEDISH_ROWS
from app.policy_catalog_agreement_swedish import AGREEMENT_SWEDISH_ROWS
from app.policy_catalog_howto_danish import HOWTO_DANISH_ROWS
from app.policy_catalog_privacy_danish import PRIVACY_DANISH_ROWS
from app.policy_catalog_agreement_danish import AGREEMENT_DANISH_ROWS
from app.policy_catalog_howto_finnish import HOWTO_FINNISH_ROWS
from app.policy_catalog_privacy_finnish import PRIVACY_FINNISH_ROWS
from app.policy_catalog_agreement_finnish import AGREEMENT_FINNISH_ROWS
from app.policy_catalog_howto_czech import HOWTO_CZECH_ROWS
from app.policy_catalog_privacy_czech import PRIVACY_CZECH_ROWS
from app.policy_catalog_agreement_czech import AGREEMENT_CZECH_ROWS
from app.policy_catalog_howto_polish import HOWTO_POLISH_ROWS
from app.policy_catalog_privacy_polish import PRIVACY_POLISH_ROWS
from app.policy_catalog_agreement_polish import AGREEMENT_POLISH_ROWS
from app.policy_catalog_howto_hungarian import HOWTO_HUNGARIAN_ROWS
from app.policy_catalog_privacy_hungarian import PRIVACY_HUNGARIAN_ROWS
from app.policy_catalog_agreement_hungarian import AGREEMENT_HUNGARIAN_ROWS
from app.policy_catalog_howto_romanian import HOWTO_ROMANIAN_ROWS
from app.policy_catalog_privacy_romanian import PRIVACY_ROMANIAN_ROWS
from app.policy_catalog_agreement_romanian import AGREEMENT_ROMANIAN_ROWS
from app.policy_catalog_howto_greek import HOWTO_GREEK_ROWS
from app.policy_catalog_privacy_greek import PRIVACY_GREEK_ROWS
from app.policy_catalog_agreement_greek import AGREEMENT_GREEK_ROWS
from app.policy_catalog_howto_turkish import HOWTO_TURKISH_ROWS
from app.policy_catalog_privacy_turkish import PRIVACY_TURKISH_ROWS
from app.policy_catalog_agreement_turkish import AGREEMENT_TURKISH_ROWS
from app.policy_catalog_howto_indonesian import HOWTO_INDONESIAN_ROWS
from app.policy_catalog_privacy_indonesian import PRIVACY_INDONESIAN_ROWS
from app.policy_catalog_agreement_indonesian import AGREEMENT_INDONESIAN_ROWS
from app.policy_catalog_howto_vietnamese import HOWTO_VIETNAMESE_ROWS
from app.policy_catalog_privacy_vietnamese import PRIVACY_VIETNAMESE_ROWS
from app.policy_catalog_agreement_vietnamese import AGREEMENT_VIETNAMESE_ROWS
from app.policy_catalog_howto_thai import HOWTO_THAI_ROWS
from app.policy_catalog_privacy_thai import PRIVACY_THAI_ROWS
from app.policy_catalog_agreement_thai import AGREEMENT_THAI_ROWS
from app.policy_catalog_howto_hindi import HOWTO_HINDI_ROWS
from app.policy_catalog_privacy_hindi import PRIVACY_HINDI_ROWS
from app.policy_catalog_agreement_hindi import AGREEMENT_HINDI_ROWS
from app.policy_catalog_howto_arabic import HOWTO_ARABIC_ROWS
from app.policy_catalog_privacy_arabic import PRIVACY_ARABIC_ROWS
from app.policy_catalog_agreement_arabic import AGREEMENT_ARABIC_ROWS
from app.policy_catalog_howto_persian import HOWTO_PERSIAN_ROWS
from app.policy_catalog_privacy_persian import PRIVACY_PERSIAN_ROWS
from app.policy_catalog_agreement_persian import AGREEMENT_PERSIAN_ROWS
from app.policy_catalog_howto_hebrew import HOWTO_HEBREW_ROWS
from app.policy_catalog_privacy_hebrew import PRIVACY_HEBREW_ROWS
from app.policy_catalog_agreement_hebrew import AGREEMENT_HEBREW_ROWS
from app.policy_catalog_howto_swahili import HOWTO_SWAHILI_ROWS
from app.policy_catalog_privacy_swahili import PRIVACY_SWAHILI_ROWS
from app.policy_catalog_agreement_swahili import AGREEMENT_SWAHILI_ROWS
from app.policy_catalog_agreement_amharic import AGREEMENT_AMHARIC_ROWS
from app.policy_catalog_howto_amharic import HOWTO_AMHARIC_ROWS
from app.policy_catalog_privacy_amharic import PRIVACY_AMHARIC_ROWS
from app.policy_catalog_howto_chinese import HOWTO_CHINESE_ROWS
from app.policy_catalog_privacy_chinese import PRIVACY_CHINESE_ROWS
from app.policy_catalog_agreement_chinese import AGREEMENT_CHINESE_ROWS
from app.policy_catalog_howto_bengali import HOWTO_BENGALI_ROWS
from app.policy_catalog_privacy_bengali import PRIVACY_BENGALI_ROWS
from app.policy_catalog_agreement_bengali import AGREEMENT_BENGALI_ROWS
from app.policy_catalog_howto_gujarati import HOWTO_GUJARATI_ROWS
from app.policy_catalog_privacy_gujarati import PRIVACY_GUJARATI_ROWS
from app.policy_catalog_agreement_gujarati import AGREEMENT_GUJARATI_ROWS
from app.policy_catalog_howto_japanese import HOWTO_JAPANESE_ROWS
from app.policy_catalog_privacy_japanese import PRIVACY_JAPANESE_ROWS
from app.policy_catalog_agreement_japanese import AGREEMENT_JAPANESE_ROWS
from app.policy_catalog_howto_kannada import HOWTO_KANNADA_ROWS
from app.policy_catalog_privacy_kannada import PRIVACY_KANNADA_ROWS
from app.policy_catalog_agreement_kannada import AGREEMENT_KANNADA_ROWS
from app.policy_catalog_howto_korean import HOWTO_KOREAN_ROWS
from app.policy_catalog_privacy_korean import PRIVACY_KOREAN_ROWS
from app.policy_catalog_agreement_korean import AGREEMENT_KOREAN_ROWS
from app.policy_catalog_howto_malayalam import HOWTO_MALAYALAM_ROWS
from app.policy_catalog_privacy_malayalam import PRIVACY_MALAYALAM_ROWS
from app.policy_catalog_agreement_malayalam import AGREEMENT_MALAYALAM_ROWS
from app.policy_catalog_howto_marathi import HOWTO_MARATHI_ROWS
from app.policy_catalog_privacy_marathi import PRIVACY_MARATHI_ROWS
from app.policy_catalog_agreement_marathi import AGREEMENT_MARATHI_ROWS
from app.policy_catalog_howto_burmese import HOWTO_BURMESE_ROWS
from app.policy_catalog_privacy_burmese import PRIVACY_BURMESE_ROWS
from app.policy_catalog_agreement_burmese import AGREEMENT_BURMESE_ROWS
from app.policy_catalog_howto_nepali import HOWTO_NEPALI_ROWS
from app.policy_catalog_privacy_nepali import PRIVACY_NEPALI_ROWS
from app.policy_catalog_agreement_nepali import AGREEMENT_NEPALI_ROWS
from app.policy_catalog_howto_tamil import HOWTO_TAMIL_ROWS
from app.policy_catalog_privacy_tamil import PRIVACY_TAMIL_ROWS
from app.policy_catalog_agreement_tamil import AGREEMENT_TAMIL_ROWS
from app.policy_catalog_howto_telugu import HOWTO_TELUGU_ROWS
from app.policy_catalog_privacy_telugu import PRIVACY_TELUGU_ROWS
from app.policy_catalog_agreement_telugu import AGREEMENT_TELUGU_ROWS

POLICY_DOCUMENT_KEYS: tuple[str, ...] = (
    "howto",
    "privacy",
    "agreement",
    "credits",
)
POLICY_LOCALES: frozenset[str] = frozenset(
    {
        "am",
        "ar",
        "bn",
        "my",
        "zh",
        "cs",
        "da",
        "nl",
        "fi",
        "fr",
        "de",
        "el",
        "gu",
        "he",
        "hi",
        "hu",
        "id",
        "it",
        "ja",
        "kn",
        "ko",
        "ml",
        "mr",
        "ne",
        "fa",
        "pl",
        "pt",
        "ro",
        "es",
        "sw",
        "sv",
        "ta",
        "te",
        "th",
        "tr",
        "vi",
        "ru",
        "ur",
    }
)


def document_sources(key: str) -> tuple[str, ...]:
    document = POLICY_DOCUMENTS[key]
    texts = [
        document[field] for field in ("title", "subtitle", "updated", "notice")
    ]
    for section in document["sections"]:
        texts.append(section["heading"])
        texts.extend(section["paragraphs"])
    return tuple(texts)


DOCUMENT_SOURCE_KEYS: dict[str, tuple[str, ...]] = {
    key: document_sources(key) for key in POLICY_DOCUMENT_KEYS
}
SOURCE_KEYS: tuple[str, ...] = tuple(
    dict.fromkeys(
        text
        for key in POLICY_DOCUMENT_KEYS
        for text in DOCUMENT_SOURCE_KEYS[key]
    )
)
SOURCE_COINCIDENCES: frozenset[tuple[str, str]] = frozenset({("nl", "Credits")})
CREDITS_ROWS: dict[str, tuple[str, ...]] = {}
for _part in (CREDITS_EUROPEAN_ROWS, CREDITS_ASIAN_ROWS, CREDITS_GLOBAL_ROWS):
    if set(CREDITS_ROWS) & set(_part):
        raise ValueError("Credits locale groups overlap")
    CREDITS_ROWS.update(_part)
if set(CREDITS_ROWS) != POLICY_LOCALES:
    raise ValueError("Credits must cover every non-English Settings locale")
if len(SOURCE_KEYS) != 182:
    raise ValueError("The canonical policy source inventory changed")


def placeholders(text: str) -> Counter[str]:
    return Counter(name for _, name, _, _ in Formatter().parse(text) if name)


def validate_rows(
    keys: tuple[str, ...], rows: dict[str, tuple[str, ...]]
) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for locale, row in rows.items():
        if locale not in POLICY_LOCALES or len(row) != len(keys):
            raise ValueError(f"Invalid policy row length or locale: {locale}")
        entries: dict[str, str] = {}
        for source, value in zip(keys, row, strict=True):
            if not value.strip() or placeholders(source) != placeholders(value):
                raise ValueError(
                    f"Empty policy translation or invalid slots: {locale}"
                )
            if source == value and (locale, source) not in SOURCE_COINCIDENCES:
                raise ValueError(
                    f"English policy fallback is not a translation: {locale}"
                )
            for name in (
                "Go and Help",
                "OpenFreeMap",
                "OpenStreetMap",
                "MapLibre",
                "Planetiler",
                "OpenMapTiles",
                "Open Database License",
                "ODbL",
                "©",
            ):
                if name in source and name not in value:
                    raise ValueError(
                        f"Policy attribution missing {name}: {locale}"
                    )
            entries[source] = value
        result[locale] = entries
    return result


POLICY_CATALOGS: dict[str, dict[str, str]] = validate_rows(
    DOCUMENT_SOURCE_KEYS["credits"], CREDITS_ROWS
)
for _keys, _rows in (
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_GERMAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_FRENCH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_FRENCH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_GERMAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_GERMAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_RUSSIAN_URDU_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_RUSSIAN_URDU_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_SPANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_SPANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_SPANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_ITALIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_ITALIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_ITALIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_PORTUGUESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_PORTUGUESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_PORTUGUESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_DUTCH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_DUTCH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_DUTCH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_SWEDISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_SWEDISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_SWEDISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_DANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_DANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_DANISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_FINNISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_FINNISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_FINNISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_CZECH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_CZECH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_CZECH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_POLISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_POLISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_POLISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_HUNGARIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_HUNGARIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_HUNGARIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_ROMANIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_ROMANIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_ROMANIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_GREEK_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_GREEK_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_GREEK_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_TURKISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_TURKISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_TURKISH_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_INDONESIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_INDONESIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_INDONESIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_VIETNAMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_VIETNAMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_VIETNAMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_THAI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_THAI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_THAI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_HINDI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_HINDI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_HINDI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_ARABIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_ARABIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_ARABIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_PERSIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_PERSIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_PERSIAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_HEBREW_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_HEBREW_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_HEBREW_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_SWAHILI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_SWAHILI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_SWAHILI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_AMHARIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_AMHARIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_AMHARIC_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_CHINESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_CHINESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_CHINESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_BENGALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_BENGALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_BENGALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_GUJARATI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_GUJARATI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_GUJARATI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_JAPANESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_JAPANESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_JAPANESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_KANNADA_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_KANNADA_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_KANNADA_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_KOREAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_KOREAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_KOREAN_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_MALAYALAM_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_MALAYALAM_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_MALAYALAM_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_MARATHI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_MARATHI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_MARATHI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_BURMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_BURMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_BURMESE_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_NEPALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_NEPALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_NEPALI_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_TAMIL_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_TAMIL_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_TAMIL_ROWS),
    (DOCUMENT_SOURCE_KEYS["howto"], HOWTO_TELUGU_ROWS),
    (DOCUMENT_SOURCE_KEYS["privacy"], PRIVACY_TELUGU_ROWS),
    (DOCUMENT_SOURCE_KEYS["agreement"], AGREEMENT_TELUGU_ROWS),
    (POLICY_CHROME_KEYS, POLICY_CHROME_ROWS),
):
    for _locale, _entries in validate_rows(_keys, _rows).items():
        for _source, _value in _entries.items():
            POLICY_CATALOGS[_locale].setdefault(_source, _value)

POLICY_TRANSLATED_KEYS: tuple[str, ...] = tuple(
    dict.fromkeys(
        source for entries in POLICY_CATALOGS.values() for source in entries
    )
)


def missing_policy_sources(
    entries: dict[str, str], locale: str
) -> tuple[str, ...]:
    """Audit actual effective entries; neither missing nor English counts as covered."""
    return tuple(
        source
        for source in SOURCE_KEYS
        if not entries.get(source, "").strip()
        or (
            entries[source] == source
            and (locale, source) not in SOURCE_COINCIDENCES
        )
    )
