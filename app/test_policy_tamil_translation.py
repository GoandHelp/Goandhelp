import ast
import hashlib
import inspect
import json
from pathlib import Path
import re
import unittest

from app import policy_catalog_agreement_tamil as agreement_data
from app import policy_catalog_howto_tamil as howto_data
from app import policy_catalog_privacy_tamil as privacy_data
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
from app.policy_catalog_agreement_tamil import AGREEMENT_TAMIL_ROWS
from app.policy_catalog_howto_tamil import HOWTO_TAMIL_ROWS
from app.policy_catalog_privacy_tamil import PRIVACY_TAMIL_ROWS

BATCH = (
    ("howto", howto_data, "HOWTO_TAMIL_ROWS", HOWTO_TAMIL_ROWS, 85),
    ("privacy", privacy_data, "PRIVACY_TAMIL_ROWS", PRIVACY_TAMIL_ROWS, 41),
    (
        "agreement",
        agreement_data,
        "AGREEMENT_TAMIL_ROWS",
        AGREEMENT_TAMIL_ROWS,
        51,
    ),
)
TAMIL_SCRIPT = re.compile(r"[\u0b80-\u0bff]")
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
TAMIL_DATE = "1 ஜூன் 2024 அன்று புதுப்பிக்கப்பட்டு நடைமுறைக்கு வந்தது"


def mapped(document: str, rows: dict[str, tuple[str, ...]]) -> dict[str, str]:
    return dict(zip(DOCUMENT_SOURCE_KEYS[document], rows["ta"], strict=True))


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


class TamilPolicyTranslationTests(unittest.TestCase):
    def test_literal_rows_are_complete_native_tamil_fields(self):
        total_rows = 0
        all_sources: set[str] = set()
        for document, module, name, rows, count in BATCH:
            with self.subTest(document=document):
                self.assertEqual(set(rows), {"ta"})
                self.assertIsInstance(rows["ta"], tuple)
                self.assertEqual(len(rows["ta"]), count)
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
                    "ta"
                ]
                entries = mapped(document, rows)
                all_sources.update(entries)
                total_rows += len(rows["ta"])
                for source, value in entries.items():
                    with self.subTest(source=source[:55]):
                        self.assertTrue(value.strip())
                        self.assertNotEqual(value, source)
                        self.assertEqual(
                            placeholders(source), placeholders(value)
                        )
                        self.assertEqual(validated[source], value)
                        self.assertRegex(value, TAMIL_SCRIPT)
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
                ("How to use Go and Help",), {"ta": ("பயன்படுத்தும் வழி",)}
            )
        self.assertEqual(latin_residue("500m 1km 0.5–1 km"), [])
        self.assertTrue(latin_residue("km"))
        self.assertEqual(total_rows, 177)
        self.assertEqual(len(all_sources), 175)
        self.assertEqual(
            len(all_sources - {POLICY_DOCUMENTS["credits"]["updated"]}), 174
        )
        self.assertEqual(
            sum(row["ta"].count(TAMIL_DATE) for *_, row, _ in BATCH), 3
        )
        self.assertEqual(
            mapped("howto", HOWTO_TAMIL_ROWS)["How to use Go and Help"],
            "Go and Help ஐப் பயன்படுத்துவது எப்படி",
        )
        self.assertEqual(
            mapped("howto", HOWTO_TAMIL_ROWS)["Reviews"], "மதிப்புரைகள்"
        )
        self.assertEqual(
            mapped("howto", HOWTO_TAMIL_ROWS)["Emergencies"], "அவசரநிலைகள்"
        )
        self.assertEqual(
            mapped("privacy", PRIVACY_TAMIL_ROWS)["Privacy and cookies policy"],
            "தனியுரிமை மற்றும் குக்கீகள் கொள்கை",
        )
        self.assertEqual(
            mapped("agreement", AGREEMENT_TAMIL_ROWS)["User agreement"],
            "பயனர் ஒப்பந்தம்",
        )

    def test_tamil_coverage_credits_and_progress_are_preserved(self):
        authored = POLICY_CATALOGS["ta"]
        effective = catalog("ta")
        self.assertEqual(len(set(SOURCE_KEYS) & set(authored)), 182)
        self.assertEqual(missing_policy_sources(authored, "ta"), ())
        self.assertEqual(missing_policy_sources(effective, "ta"), ())
        credits = dict(
            zip(
                DOCUMENT_SOURCE_KEYS["credits"], CREDITS_ROWS["ta"], strict=True
            )
        )
        self.assertEqual(len(credits), 8)
        for source, value in credits.items():
            self.assertEqual(authored[source], value)
        self.assertEqual(credits["Credits"], "நன்றியறிதல்கள்")
        self.assertEqual(authored["Credits"], "நன்றியறிதல்கள்")
        self.assertEqual(effective["Credits"], "நன்றிகள்")
        for source, value in credits.items():
            if source != "Credits":
                self.assertEqual(effective[source], value)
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
        self.assertGreaterEqual(authored_total, 6742)
        self.assertGreaterEqual(effective_total, 6747)
        self.assertEqual(effective_total + missing_total, 6916)
        self.assertLessEqual(missing_total, 169)
        self.assertGreaterEqual(sum(not gap for gap in gaps.values()), 37)

    def test_merged_safety_and_source_bound_privacy_and_legal_clauses(self):
        howto = mapped("howto", HOWTO_TAMIL_ROWS)
        privacy = mapped("privacy", PRIVACY_TAMIL_ROWS)
        agreement = mapped("agreement", AGREEMENT_TAMIL_ROWS)
        safety_fields = [SAFETY_PRECAUTIONS["notice"]]
        for section in SAFETY_PRECAUTIONS["sections"]:
            safety_fields.append(section["heading"])
            safety_fields.extend(section["paragraphs"])
        self.assertEqual(len(safety_fields), 51)
        self.assertTrue(set(safety_fields) <= set(howto))
        self.assertTrue(
            all(TAMIL_SCRIPT.search(howto[source]) for source in safety_fields)
        )

        three_modes = lookup(
            howto, "howto", "Set my location offers three positions"
        )
        self.assertIn("மூன்று நிலைகள்", three_modes)
        self.assertIn("முடக்கு", three_modes)
        self.assertIn("தோராயம்", three_modes)
        self.assertIn("நேரலை", three_modes)
        self.assertIn("500m முதல் 1km", three_modes)
        self.assertIn("எனது இருப்பிடத்தைப் புதுப்பி", three_modes)
        self.assertIn("உங்கள் கணக்கில் அப்படியே இருக்கும்", three_modes)
        self.assertIn("எந்த ஆயத்தொலவும் எங்கும் அனுப்பப்படாது", three_modes)
        off_mode = lookup(
            privacy, "privacy", "Off is the default for every account"
        )
        self.assertIn("இயல்புநிலை நிலை முடக்கு", off_mode)
        self.assertIn("ஆயத்தொலவும் அனுப்பப்படாது", off_mode)
        private_point = lookup(
            privacy, "privacy", "We never publish your stored point"
        )
        self.assertIn("ஒருபோதும் வெளியிடமாட்டோம்", private_point)
        self.assertIn("500m முதல் 1km", private_point)
        self.assertIn("ஆயத்தொலைவுகளை அழிக்காமல்", private_point)
        approximate = lookup(
            privacy, "privacy", "Help requests work the same way"
        )
        self.assertIn("0.5–1 km", approximate)
        self.assertIn("முகவரி ஒருபோதும் வெளியிடப்படாது", approximate)
        live_point = lookup(
            howto,
            "howto",
            "Live publishes your accurate latitude and longitude to all users",
        )
        self.assertIn("துல்லியமான அட்சரேகை மற்றும் தீர்க்கரேகையை", live_point)
        self.assertIn("எல்லாப் பயனர்களுக்கும்", live_point)
        self.assertIn("தோராயமான வட்டமோ அக்கம்பக்கமோ அல்ல", live_point)

        age_privacy = lookup(
            privacy, "privacy", "Go and Help is for people aged 16"
        )
        age_terms = lookup(
            agreement, "agreement", "You must be at least 16 years old"
        )
        self.assertIn("16 வயது", age_privacy)
        self.assertIn("குறைந்தது 16 வயது", age_privacy)
        self.assertIn("குறைந்தது 16 வயது", age_terms)
        emergency_sources = [
            source
            for source in DOCUMENT_SOURCE_KEYS["howto"]
            if source.startswith(
                "In an emergency, contact your local emergency services first. Go and Help is not an emergency service"
            )
        ]
        self.assertEqual(len(emergency_sources), 1)
        self.assertIn("Go and Help அவசரச் சேவை அல்ல", howto[emergency_sources[0]])
        emergency_safety = lookup(
            howto,
            "howto",
            "In an emergency, contact your local emergency services first — not us",
        )
        self.assertIn(
            "முதலில் உள்ளூர் அவசரச் சேவைகளைத் தொடர்புகொள்ளுங்கள்", emergency_safety
        )
        self.assertIn("Go and Help-க்கு அவசரத் தொலைபேசி எண்", emergency_safety)
        emergency_numbers = lookup(
            howto, "howto", "Learn the emergency number where you are"
        )
        for number in ("112", "999", "911", "000"):
            self.assertIn(number, emergency_numbers)

        membership = lookup(
            agreement,
            "agreement",
            "Using Go and Help to offer and give help is free",
        )
        self.assertIn("மாதாந்திர உறுப்பினர் திட்டம்", membership)
        self.assertIn("வருடாந்திர உறுப்பினர் திட்டம்", membership)
        self.assertIn("ஒவ்வொரு மாதமும் தானாகப் புதுப்பிக்கப்படும்", membership)
        self.assertIn("ஒவ்வொரு ஆண்டும் தானாகப் புதுப்பிக்கப்படும்", membership)
        cancel = lookup(
            agreement,
            "agreement",
            "You can cancel at any time from the billing portal",
        )
        self.assertIn("ஏற்கெனவே கட்டணம் செலுத்திய காலத்தின் முடிவு வரை", cancel)
        self.assertIn("உள்ளூர் சட்டம் வேறுவிதமாகக் கோரும் இடங்களைத் தவிர", cancel)
        self.assertIn("பணம் திருப்பித் தரப்படாது", cancel)
        maximum = lookup(
            agreement,
            "agreement",
            "To the same extent, we are not liable for indirect",
        )
        self.assertIn("12 மாதங்களில்", maximum)
        self.assertIn("50 USD", maximum)
        self.assertIn("எது அதிகமோ", maximum)
        liability = lookup(
            agreement,
            "agreement",
            "Nothing in this agreement excludes or limits liability",
        )
        self.assertIn("விலக்கவோ வரம்பிடவோ செய்யாது", liability)
        self.assertIn("கட்டாய நுகர்வோர் உரிமைகள்", liability)
        self.assertIn("கட்டாய உள்ளூர் உரிமைகள் பாதிக்கப்படாது", liability)
        consumer_law = lookup(
            agreement,
            "agreement",
            "This agreement is governed by the law stated",
        )
        self.assertIn("கட்டாய நுகர்வோர் சட்டம்", consumer_law)
        self.assertIn("உள்ளூர் நீதிமன்றங்களில் வழக்குத் தொடரும் உரிமை", consumer_law)

    def test_frozen_english_sources_and_shared_tamil_date(self):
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
                    "ta": tuple(
                        POLICY_CATALOGS["ta"][source]
                        for source in DOCUMENT_SOURCE_KEYS[document]
                    )
                },
            )
            self.assertEqual(
                translated[POLICY_DOCUMENTS[document]["updated"]], TAMIL_DATE
            )
        self.assertEqual(
            sum(row["ta"].count(TAMIL_DATE) for *_, row, _ in BATCH), 3
        )
        self.assertEqual(CREDITS_ROWS["ta"][2], TAMIL_DATE)
        howto = mapped("howto", HOWTO_TAMIL_ROWS)
        self.assertIn(
            "மாதச் சீட்டு", lookup(howto, "howto", "There are two options")
        )
        self.assertIn(
            "ஆண்டு உறுப்பினர் அனுமதி",
            lookup(howto, "howto", "There are two options"),
        )


if __name__ == "__main__":
    unittest.main()
