import ast
import hashlib
import inspect
import json
from pathlib import Path
import re
import unittest

from app import policy_catalog_agreement_nepali as agreement_data
from app import policy_catalog_howto_nepali as howto_data
from app import policy_catalog_privacy_nepali as privacy_data
from app.interface_i18n import catalog
from app.policies import POLICY_DOCUMENTS, SAFETY_PRECAUTIONS
from app.policy_catalog import (
    CREDITS_ROWS,
    DOCUMENT_SOURCE_KEYS,
    POLICY_CATALOGS,
    POLICY_LOCALES,
    SOURCE_KEYS,
    missing_policy_sources,
    placeholders,
    validate_rows,
)
from app.policy_catalog_agreement_nepali import AGREEMENT_NEPALI_ROWS
from app.policy_catalog_howto_nepali import HOWTO_NEPALI_ROWS
from app.policy_catalog_privacy_nepali import PRIVACY_NEPALI_ROWS

BATCH = (
    ("howto", howto_data, "HOWTO_NEPALI_ROWS", HOWTO_NEPALI_ROWS, 85),
    ("privacy", privacy_data, "PRIVACY_NEPALI_ROWS", PRIVACY_NEPALI_ROWS, 41),
    (
        "agreement",
        agreement_data,
        "AGREEMENT_NEPALI_ROWS",
        AGREEMENT_NEPALI_ROWS,
        51,
    ),
)
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
NUMBERS = re.compile(r"\d+(?:[.,]\d+)?")
PROPER_NAMES = (
    "Open Database License",
    "Go and Help",
    "OpenStreetMap",
    "OpenFreeMap",
    "OpenMapTiles",
    "Planetiler",
    "MapLibre",
    "Stripe",
    "Resend",
    "SHA-256",
    "https://",
    "ODbL",
    "USD",
    "©",
    "IP",
    "PIN",
)
NEPALI_DATE = "1 जुन 2024 मा अद्यावधिक र लागू"


def mapped(document: str, rows: dict[str, tuple[str, ...]]) -> dict[str, str]:
    return dict(zip(DOCUMENT_SOURCE_KEYS[document], rows["ne"], strict=True))


def lookup(values: dict[str, str], document: str, prefix: str) -> str:
    matches = [
        values[source]
        for source in DOCUMENT_SOURCE_KEYS[document]
        if source.startswith(prefix)
    ]
    assert len(matches) == 1, prefix
    return matches[0]


def number_set(text: str) -> set[str]:
    return {number.replace(",", ".") for number in NUMBERS.findall(text)}


def latin_residue(text: str) -> list[str]:
    for name in sorted(PROPER_NAMES, key=len, reverse=True):
        text = text.replace(name, " ")
    text = re.sub(r"(?<=\d)\s*(?:km|m)\b", " ", text)
    return re.findall(r"[A-Za-z]{2,}", text)


class NepaliPolicyTranslationTests(unittest.TestCase):
    def test_literal_rows_are_complete_native_nepali_fields(self):
        total_rows = 0
        all_sources: set[str] = set()
        for document, module, name, rows, count in BATCH:
            with self.subTest(document=document):
                self.assertEqual(set(rows), {"ne"})
                self.assertIsInstance(rows["ne"], tuple)
                self.assertEqual(len(rows["ne"]), count)
                self.assertEqual(len(DOCUMENT_SOURCE_KEYS[document]), count)
                tree = ast.parse(
                    Path(inspect.getfile(module)).read_text(encoding="utf-8")
                )
                assignments = [
                    node
                    for node in tree.body
                    if isinstance(node, ast.AnnAssign)
                ]
                self.assertEqual(len(assignments), 1)
                self.assertEqual(assignments[0].target.id, name)
                self.assertEqual(ast.literal_eval(assignments[0].value), rows)
                self.assertFalse(
                    any(
                        isinstance(
                            node,
                            (
                                ast.Call,
                                ast.FunctionDef,
                                ast.ClassDef,
                                ast.Import,
                                ast.ImportFrom,
                                ast.For,
                                ast.ListComp,
                                ast.DictComp,
                            ),
                        )
                        for node in ast.walk(tree)
                    )
                )
                validated = validate_rows(DOCUMENT_SOURCE_KEYS[document], rows)[
                    "ne"
                ]
                entries = mapped(document, rows)
                all_sources.update(entries)
                total_rows += len(rows["ne"])
                for source, value in entries.items():
                    with self.subTest(source=source[:55]):
                        self.assertTrue(value.strip())
                        self.assertNotEqual(value, source)
                        self.assertEqual(
                            placeholders(source), placeholders(value)
                        )
                        self.assertEqual(validated[source], value)
                        self.assertRegex(value, DEVANAGARI)
                        self.assertNotIn("\ufffd", value)
                        self.assertFalse(latin_residue(value), value)
                        for proper in PROPER_NAMES:
                            if proper in source:
                                self.assertIn(proper, value)
                        self.assertTrue(number_set(source) <= number_set(value))
                        if len(source) >= 280:
                            self.assertGreaterEqual(
                                len(value), len(source) * 0.35
                            )
                            self.assertGreaterEqual(
                                len(value.split()), len(source.split()) * 0.40
                            )
        with self.assertRaisesRegex(
            ValueError, "Policy attribution missing Go and Help"
        ):
            validate_rows(
                ("How to use Go and Help",), {"ne": ("प्रयोग गर्ने तरिका",)}
            )
        self.assertEqual(latin_residue("500m 1km 0.5–1 km"), [])
        self.assertTrue(latin_residue("km"))
        self.assertEqual(total_rows, 177)
        self.assertEqual(len(all_sources), 175)
        credits_date = POLICY_DOCUMENTS["credits"]["updated"]
        self.assertEqual(len(all_sources - {credits_date}), 174)
        self.assertEqual(
            sum(row["ne"].count(NEPALI_DATE) for *_, row, _ in BATCH), 3
        )
        howto = mapped("howto", HOWTO_NEPALI_ROWS)
        privacy = mapped("privacy", PRIVACY_NEPALI_ROWS)
        agreement = mapped("agreement", AGREEMENT_NEPALI_ROWS)
        self.assertEqual(
            howto["How to use Go and Help"], "Go and Help कसरी प्रयोग गर्ने"
        )
        self.assertEqual(howto["Reviews"], "समीक्षाहरू")
        self.assertEqual(howto["Emergencies"], "आपत्कालीन अवस्था")
        self.assertEqual(
            privacy["Privacy and cookies policy"], "गोपनीयता र कुकी नीति"
        )
        self.assertEqual(agreement["User agreement"], "प्रयोगकर्ता सम्झौता")

    def test_nepali_coverage_frozen_credits_and_global_progress(self):
        authored = POLICY_CATALOGS["ne"]
        effective = catalog("ne")
        self.assertEqual(len(set(SOURCE_KEYS) & set(authored)), 182)
        self.assertEqual(missing_policy_sources(authored, "ne"), ())
        self.assertEqual(missing_policy_sources(effective, "ne"), ())
        credits = dict(
            zip(
                DOCUMENT_SOURCE_KEYS["credits"], CREDITS_ROWS["ne"], strict=True
            )
        )
        self.assertEqual(len(credits), 8)
        for source, value in credits.items():
            self.assertEqual(authored[source], value)
            self.assertEqual(effective[source], value)
        self.assertEqual(credits["Credits"], "आभार")
        self.assertEqual(authored["Credits"], "आभार")
        self.assertEqual(effective["Credits"], "आभार")
        credits_hash = hashlib.sha256(
            json.dumps(
                CREDITS_ROWS,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode()
        ).hexdigest()
        self.assertEqual(
            credits_hash,
            "dc6b8e680d18008a7b182612049ac85590879fb6c160bf1ff3a47a348ccee897",
        )
        authored_total = sum(
            len(set(SOURCE_KEYS) & set(POLICY_CATALOGS[locale]))
            for locale in POLICY_LOCALES
        )
        gaps = {
            locale: len(missing_policy_sources(catalog(locale), locale))
            for locale in POLICY_LOCALES
        }
        effective_total = sum(len(SOURCE_KEYS) - gap for gap in gaps.values())
        missing_total = sum(gaps.values())
        self.assertEqual(len(POLICY_LOCALES), 38)
        self.assertGreaterEqual(authored_total, 6568)
        self.assertGreaterEqual(effective_total, 6578)
        self.assertEqual(effective_total + missing_total, 6916)
        self.assertLessEqual(missing_total, 338)
        self.assertGreaterEqual(sum(not gap for gap in gaps.values()), 36)

    def test_merged_safety_and_source_bound_privacy_and_legal_clauses(self):
        howto = mapped("howto", HOWTO_NEPALI_ROWS)
        privacy = mapped("privacy", PRIVACY_NEPALI_ROWS)
        agreement = mapped("agreement", AGREEMENT_NEPALI_ROWS)
        safety_fields = [SAFETY_PRECAUTIONS["notice"]]
        for section in SAFETY_PRECAUTIONS["sections"]:
            safety_fields.append(section["heading"])
            safety_fields.extend(section["paragraphs"])
        self.assertEqual(len(safety_fields), 51)
        self.assertTrue(set(safety_fields) <= set(howto))
        for source in safety_fields:
            self.assertRegex(howto[source], DEVANAGARI)
        emergency_sources = [
            source
            for source in DOCUMENT_SOURCE_KEYS["howto"]
            if source.startswith(
                "In an emergency, contact your local emergency services first"
            )
        ]
        self.assertEqual(len(emergency_sources), 2)

        clauses = (
            (
                howto,
                "howto",
                "Set my location offers three positions",
                "आफ्नो स्थान राख्नुहोस् भन्ने विकल्पमा 3 अवस्था छन्, बीचको अवस्था छैन। बन्द छान्दा तपाईं सबै नक्सा र व्यक्ति खोजीबाट हट्नुहुन्छ। सुरक्षित राखिएका निर्देशाङ्क तपाईंको खातामा रहन्छन्, तर कुनै निर्देशाङ्क कतै पठाइँदैन।",
            ),
            (
                howto,
                "howto",
                "Set my location offers three positions",
                "अनुमानित छान्दा तपाईंको ठ्याक्कै स्थान गोप्य रहन्छ र 500m देखि 1km टाढाको जमिनमा पर्ने सुरक्षित बिन्दु मात्र सबै प्रयोगकर्तालाई देखाइन्छ।",
            ),
            (
                howto,
                "howto",
                "Set my location offers three positions",
                "प्रत्यक्ष छान्दा तपाईंको ठ्याक्कै स्थान सबै प्रयोगकर्तालाई देखाइन्छ र मेरो स्थान ताजा गर्नुहोस् थिच्दा हरेकपटक अद्यावधिक हुन्छ।",
            ),
            (
                howto,
                "howto",
                "Live publishes your accurate latitude and longitude to all users",
                "प्रत्यक्ष विकल्पले तपाईंको ठ्याक्कै अक्षांश र देशान्तर सबै प्रयोगकर्तालाई देखाउँछ—अस्पष्ट घेरा वा छिमेक मात्र होइन।",
            ),
            (
                privacy,
                "privacy",
                "Off is the default for every account",
                "हरेक खातामा पूर्वनिर्धारित अवस्था बन्द हो। आफ्नो स्थान राख्नुहोस् भन्नेमा बन्द छान्दा सुरक्षित निर्देशाङ्क कसैले देख्दैन, तपाईं नक्सा वा व्यक्ति खोजीमा देखिनुहुन्न र कुनै निर्देशाङ्क पठाइँदैन।",
            ),
            (
                privacy,
                "privacy",
                "We never publish your stored point",
                "हामी सुरक्षित राखिएको ठ्याक्कै बिन्दु कहिल्यै प्रकाशित गर्दैनौँ। त्यहाँबाट 500m देखि 1km टाढाको स्थिर, जमिनमा पर्ने सुरक्षित बिन्दु निकालेर त्यही मात्र देखाउँछौँ। फेरि बन्द छान्दा सुरक्षित निर्देशाङ्क नमेटी साझेदारी तुरुन्त रोकिन्छ; पछि फेरि खोल्न सक्नुहुन्छ।",
            ),
            (
                privacy,
                "privacy",
                "Help requests work the same way",
                "मद्दतका अनुरोधमा पनि यही नियम लागू हुन्छ: सार्वजनिक रूपमा वास्तविक ठाउँबाट 0.5–1 km टाढाको अनुमानित क्षेत्र देखाइन्छ र तपाईंले लेखेको ठेगाना कहिल्यै प्रकाशित हुँदैन। भेट्ने ठ्याक्कै ठाउँ तपाईंले पुष्टि गरेको मद्दतकर्तासँग मात्र साझा हुन्छ।",
            ),
            (
                howto,
                "howto",
                "In an emergency, contact your local emergency services first. Go and Help is not an emergency service",
                "आपत्कालमा पहिले आफ्नो क्षेत्रका आपत्कालीन सेवामा सम्पर्क गर्नुहोस्। Go and Help आपत्कालीन सेवा होइन र घटनास्थलमा हस्तक्षेप गर्न सक्दैन।",
            ),
            (
                howto,
                "howto",
                "In an emergency, contact your local emergency services first — not us",
                "आपत्कालमा पहिले स्थानीय आपत्कालीन सेवामा सम्पर्क गर्नुहोस्—हामीलाई होइन। Go and Help मा आपत्कालीन फोन, सुरक्षा टोली वा तपाईंको तर्फबाट कसैलाई बोलाउने उपाय छैन। प्रहरी, एम्बुलेन्स र अग्नि नियन्त्रण सेवा मात्र तपाईं भएको ठाउँमा आउन सक्छन्।",
            ),
            (
                howto,
                "howto",
                "Learn the emergency number where you are",
                "112 युरोपेली सङ्घ र अन्य धेरै देशमा चल्छ; अन्यत्र 999, 911, 000 र अरू नम्बर प्रयोग हुन्छन्।",
            ),
            (
                privacy,
                "privacy",
                "Go and Help is for people aged 16 and over",
                "Go and Help 16 वर्ष वा सोभन्दा माथिका मानिसका लागि हो: खाता बनाउन तपाईं कम्तीमा 16 वर्षको हुनुपर्छ।",
            ),
            (
                agreement,
                "agreement",
                "You must be at least 16 years old",
                "तपाईं कम्तीमा 16 वर्षको र यो सम्झौतामा प्रवेश गर्न कानुनी रूपमा सक्षम हुनुपर्छ।",
            ),
            (
                agreement,
                "agreement",
                "Using Go and Help to offer and give help is free",
                "पुष्टि गर्नुअघि मूल्य देखाइन्छ। मासिक सदस्यता हरेक महिना स्वतः नवीकरण हुन्छ र वार्षिक सदस्यता हरेक वर्ष स्वतः नवीकरण हुन्छ, तपाईंले रद्द नगरेसम्म।",
            ),
            (
                agreement,
                "agreement",
                "You can cancel at any time from the billing portal",
                "तपाईंले पहिल्यै भुक्तानी गरेको अवधि सकिँदासम्म सुविधा जारी रहन्छ।",
            ),
            (
                agreement,
                "agreement",
                "You can cancel at any time from the billing portal",
                "स्थानीय कानुनले अन्यथा मागेको अवस्थामा बाहेक अवधिको बाँकी अंशको पैसा फिर्ता हुँदैन।",
            ),
            (
                agreement,
                "agreement",
                "To the same extent, we are not liable for indirect",
                "कानुनअनुसार दायित्व हटाउन नमिल्ने तर सीमित गर्न मिल्ने अवस्थामा तपाईंप्रतिको हाम्रो कुल दायित्व दाबी गर्नुअघिका 12 महिनामा तपाईंले तिरेको सदस्यता शुल्क वा 50 USD मध्ये जुन बढी हुन्छ त्यतिमा सीमित हुन्छ।",
            ),
            (
                agreement,
                "agreement",
                "Nothing in this agreement excludes or limits liability",
                "कानुनले हटाउन वा सीमित गर्न नदिने दायित्व—धेरै देशमा लापरवाहीबाट भएको मृत्यु वा शारीरिक चोट, ठगी वा छलपूर्ण गलत प्रस्तुति र अनिवार्य उपभोक्ता अधिकारसहित—यो सम्झौताले हटाउँदैन वा सीमित गर्दैन।",
            ),
            (
                agreement,
                "agreement",
                "Nothing in this agreement excludes or limits liability",
                "अदालतले यस खण्डको कुनै अंश लागू नहुने ठहर गरे पनि बाँकी लागू रहन्छ र तपाईंका अनिवार्य स्थानीय अधिकार अप्रभावित रहन्छन्।",
            ),
            (
                agreement,
                "agreement",
                "This agreement is governed by the law stated",
                "तपाईं उपभोक्ता हुनुहुन्छ भने तपाईं सामान्यतया बस्ने देशको अनिवार्य उपभोक्ता कानुनले दिने सुरक्षा वा स्थानीय अदालतमा दाबी गर्ने अधिकार यहाँको कुनै कुराले हटाउँदैन।",
            ),
        )
        for values, document, prefix, phrase in clauses:
            with self.subTest(source=prefix, phrase=phrase):
                self.assertIn(phrase, lookup(values, document, prefix))
        membership = lookup(
            howto, "howto", "There are two options — a monthly Ticket"
        )
        self.assertEqual(
            membership,
            "दुई विकल्प छन्—मासिक टिकट र वार्षिक पास—र दुवैले उही सुविधा दिन्छन्। भुक्तानी Stripe मार्फत हुन्छ; सेवाले तपाईंको कार्ड विवरण देख्दैन वा भण्डारण गर्दैन। आफ्नो परिचयमा रहेको भुक्तानी पृष्ठबाट जुनसुकै बेला रद्द गर्न सक्नुहुन्छ।",
        )
        self.assertIn("मासिक टिकट", membership)
        self.assertIn("वार्षिक पास", membership)

    def test_frozen_english_sources_and_shared_nepali_date(self):
        frozen = json.dumps(
            POLICY_DOCUMENTS,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
        self.assertEqual(
            hashlib.sha256(frozen).hexdigest(),
            "404ee59a08a5b8fc3f5238768659a8df32b7ff7eda9279353cb86110ff575f3d",
        )
        self.assertEqual(len(SOURCE_KEYS), 182)
        for document in ("howto", "privacy", "agreement"):
            translated = mapped(
                document,
                {
                    "ne": tuple(
                        POLICY_CATALOGS["ne"][source]
                        for source in DOCUMENT_SOURCE_KEYS[document]
                    )
                },
            )
            self.assertEqual(
                translated[POLICY_DOCUMENTS[document]["updated"]], NEPALI_DATE
            )
        self.assertEqual(
            sum(row["ne"].count(NEPALI_DATE) for *_, row, _ in BATCH), 3
        )
        self.assertEqual(CREDITS_ROWS["ne"][2], NEPALI_DATE)


if __name__ == "__main__":
    unittest.main()
