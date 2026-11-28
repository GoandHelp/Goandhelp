import ast
import hashlib
import inspect
import json
from pathlib import Path
import re
import unittest

from app import policy_catalog_agreement_telugu as agreement_data
from app import policy_catalog_howto_telugu as howto_data
from app import policy_catalog_privacy_telugu as privacy_data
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
from app.policy_catalog_agreement_telugu import AGREEMENT_TELUGU_ROWS
from app.policy_catalog_howto_telugu import HOWTO_TELUGU_ROWS
from app.policy_catalog_privacy_telugu import PRIVACY_TELUGU_ROWS

BATCH = (
    ("howto", howto_data, "HOWTO_TELUGU_ROWS", HOWTO_TELUGU_ROWS, 85),
    ("privacy", privacy_data, "PRIVACY_TELUGU_ROWS", PRIVACY_TELUGU_ROWS, 41),
    (
        "agreement",
        agreement_data,
        "AGREEMENT_TELUGU_ROWS",
        AGREEMENT_TELUGU_ROWS,
        51,
    ),
)
TELUGU_SCRIPT = re.compile(r"[\u0c00-\u0c7f]")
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
TELUGU_DATE = "1 జూన్ 2024న నవీకరించబడింది మరియు అమలులోకి వచ్చింది"


def mapped(document: str, rows: dict[str, tuple[str, ...]]) -> dict[str, str]:
    return dict(zip(DOCUMENT_SOURCE_KEYS[document], rows["te"], strict=True))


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


class TeluguPolicyTranslationTests(unittest.TestCase):
    def test_literal_rows_are_complete_native_telugu_fields(self):
        total_rows = 0
        all_sources: set[str] = set()
        for document, module, name, rows, count in BATCH:
            with self.subTest(document=document):
                self.assertEqual(set(rows), {"te"})
                self.assertIsInstance(rows["te"], tuple)
                self.assertEqual(len(rows["te"]), count)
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
                    "te"
                ]
                entries = mapped(document, rows)
                all_sources.update(entries)
                total_rows += len(rows["te"])
                for source, value in entries.items():
                    with self.subTest(source=source[:55]):
                        self.assertTrue(value.strip())
                        self.assertNotEqual(value, source)
                        self.assertEqual(
                            placeholders(source), placeholders(value)
                        )
                        self.assertEqual(validated[source], value)
                        self.assertRegex(value, TELUGU_SCRIPT)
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
            validate_rows(("How to use Go and Help",), {"te": ("ఎలా ఉపయోగించాలి",)})
        self.assertEqual(latin_residue("500m 1km 0.5–1 km"), [])
        self.assertTrue(latin_residue("km"))
        self.assertEqual(total_rows, 177)
        self.assertEqual(len(all_sources), 175)
        self.assertEqual(
            len(all_sources - {POLICY_DOCUMENTS["credits"]["updated"]}), 174
        )
        self.assertEqual(
            sum(row["te"].count(TELUGU_DATE) for *_, row, _ in BATCH), 3
        )
        self.assertEqual(
            mapped("howto", HOWTO_TELUGU_ROWS)["How to use Go and Help"],
            "Go and Help ను ఎలా ఉపయోగించాలి",
        )
        self.assertEqual(
            mapped("howto", HOWTO_TELUGU_ROWS)["Reviews"], "సమీక్షలు"
        )
        self.assertEqual(
            mapped("howto", HOWTO_TELUGU_ROWS)["Emergencies"], "అత్యవసర పరిస్థితులు"
        )
        self.assertEqual(
            mapped("privacy", PRIVACY_TELUGU_ROWS)[
                "Privacy and cookies policy"
            ],
            "గోప్యత మరియు కుకీల విధానం",
        )
        self.assertEqual(
            mapped("agreement", AGREEMENT_TELUGU_ROWS)["User agreement"],
            "వినియోగదారు ఒప్పందం",
        )

    def test_telugu_coverage_credits_and_all_locale_release_totals(self):
        authored = POLICY_CATALOGS["te"]
        effective = catalog("te")
        self.assertEqual(len(set(SOURCE_KEYS) & set(authored)), 182)
        self.assertEqual(missing_policy_sources(authored, "te"), ())
        self.assertEqual(missing_policy_sources(effective, "te"), ())
        credits = dict(
            zip(
                DOCUMENT_SOURCE_KEYS["credits"], CREDITS_ROWS["te"], strict=True
            )
        )
        self.assertEqual(len(credits), 8)
        for source, value in credits.items():
            self.assertEqual(authored[source], value)
            self.assertEqual(effective[source], value)
        self.assertEqual(credits["Credits"], "కృతజ్ఞతలు")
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
        self.assertEqual(
            (authored_total, effective_total, missing_total), (6916, 6916, 0)
        )
        self.assertEqual(sum(not gap for gap in gaps.values()), 38)

    def test_merged_safety_and_source_bound_privacy_and_legal_clauses(self):
        howto = mapped("howto", HOWTO_TELUGU_ROWS)
        privacy = mapped("privacy", PRIVACY_TELUGU_ROWS)
        agreement = mapped("agreement", AGREEMENT_TELUGU_ROWS)
        safety_fields = [SAFETY_PRECAUTIONS["notice"]]
        for section in SAFETY_PRECAUTIONS["sections"]:
            safety_fields.append(section["heading"])
            safety_fields.extend(section["paragraphs"])
        self.assertEqual(len(safety_fields), 51)
        self.assertTrue(set(safety_fields) <= set(howto))
        self.assertTrue(
            all(TELUGU_SCRIPT.search(howto[source]) for source in safety_fields)
        )

        positions = lookup(
            howto, "howto", "Set my location offers three positions"
        )
        self.assertIn("మూడు స్థితులు", positions)
        self.assertIn("ఆఫ్", positions)
        self.assertIn("సుమారు", positions)
        self.assertIn("ప్రత్యక్షం", positions)
        self.assertIn("500m నుంచి 1km", positions)
        self.assertIn("నా స్థానాన్ని మళ్లీ నవీకరించండి", positions)
        self.assertIn("మీ ఖాతాలో", positions)
        self.assertIn("ఏ నిర్దేశాంకమూ ఎక్కడికీ పంపబడదు", positions)
        off_mode = lookup(
            privacy, "privacy", "Off is the default for every account"
        )
        self.assertIn("ఆఫ్ అనేది ముందస్తు స్థితి", off_mode)
        self.assertIn("ఏ నిర్దేశాంకమూ పంపబడదు", off_mode)
        private_point = lookup(
            privacy, "privacy", "We never publish your stored point"
        )
        self.assertIn("ఎప్పుడూ ప్రచురించము", private_point)
        self.assertIn("500m నుంచి 1km", private_point)
        self.assertIn("నిర్దేశాంకాలను తొలగించకుండానే", private_point)
        approximate = lookup(
            privacy, "privacy", "Help requests work the same way"
        )
        self.assertIn("0.5–1 km", approximate)
        self.assertIn("చిరునామా ఎప్పుడూ ప్రచురించబడదు", approximate)
        live = lookup(
            howto,
            "howto",
            "Live publishes your accurate latitude and longitude to all users",
        )
        self.assertIn("అక్షాంశం, రేఖాంశాన్ని అందరికీ చూపిస్తుంది", live)
        self.assertIn("అస్పష్టమైన వృత్తం లేదా పరిసర ప్రాంతం కాదు", live)

        age_privacy = lookup(
            privacy, "privacy", "Go and Help is for people aged 16"
        )
        age_terms = lookup(
            agreement, "agreement", "You must be at least 16 years old"
        )
        self.assertIn("16 సంవత్సరాలు", age_privacy)
        self.assertIn("కనీసం 16 సంవత్సరాలు", age_privacy)
        self.assertIn("కనీసం 16 సంవత్సరాలు", age_terms)
        emergency_matches = [
            howto[source]
            for source in DOCUMENT_SOURCE_KEYS["howto"]
            if source.startswith(
                "In an emergency, contact your local emergency services first"
            )
        ]
        self.assertEqual(len(emergency_matches), 2)
        self.assertIn("Go and Help అత్యవసర సేవ కాదు", emergency_matches[0])
        emergency = lookup(
            howto,
            "howto",
            "In an emergency, contact your local emergency services first — not us",
        )
        self.assertIn("ముందుగా స్థానిక అత్యవసర సేవలను సంప్రదించండి", emergency)
        self.assertIn("Go and Help కు అత్యవసర ఫోన్", emergency)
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
        self.assertIn(
            "నెలవారీ సభ్యత్వం ప్రతి నెలా స్వయంచాలకంగా పునరుద్ధరించబడుతుంది", membership
        )
        self.assertIn(
            "వార్షిక సభ్యత్వం ప్రతి ఏడాదీ స్వయంచాలకంగా పునరుద్ధరించబడుతుంది", membership
        )
        cancel = lookup(
            agreement,
            "agreement",
            "You can cancel at any time from the billing portal",
        )
        self.assertIn("ఇప్పటికే చెల్లించిన కాలం ముగిసేవరకు", cancel)
        self.assertIn("స్థానిక చట్టం వేరుగా కోరే సందర్భాలు మినహా", cancel)
        self.assertIn("డబ్బు తిరిగి ఇవ్వబడదు", cancel)
        maximum = lookup(
            agreement,
            "agreement",
            "To the same extent, we are not liable for indirect",
        )
        self.assertIn("12 నెలల్లో", maximum)
        self.assertIn("50 USD", maximum)
        self.assertIn("ఈ రెండింటిలో ఎక్కువ మొత్తానికి", maximum)
        liability = lookup(
            agreement,
            "agreement",
            "Nothing in this agreement excludes or limits liability",
        )
        self.assertIn("ఏదీ మినహాయించదు లేదా పరిమితం చేయదు", liability)
        self.assertIn("తప్పనిసరి వినియోగదారు హక్కులతో సహా", liability)
        self.assertIn("మీ తప్పనిసరి స్థానిక హక్కులకు భంగం కలగదు", liability)
        consumer_law = lookup(
            agreement,
            "agreement",
            "This agreement is governed by the law stated",
        )
        self.assertIn("తప్పనిసరి వినియోగదారు చట్టం", consumer_law)
        self.assertIn("స్థానిక కోర్టుల్లో దావా వేసే హక్కును", consumer_law)

    def test_frozen_english_sources_and_shared_telugu_date(self):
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
                    "te": tuple(
                        POLICY_CATALOGS["te"][source]
                        for source in DOCUMENT_SOURCE_KEYS[document]
                    )
                },
            )
            self.assertEqual(
                translated[POLICY_DOCUMENTS[document]["updated"]], TELUGU_DATE
            )
        self.assertEqual(
            sum(row["te"].count(TELUGU_DATE) for *_, row, _ in BATCH), 3
        )
        self.assertEqual(CREDITS_ROWS["te"][2], TELUGU_DATE)
        howto = mapped("howto", HOWTO_TELUGU_ROWS)
        membership = lookup(howto, "howto", "There are two options")
        self.assertIn("నెలవారీ టికెట్", membership)
        self.assertIn("వార్షిక పాస్", membership)
        self.assertEqual(POLICY_CATALOGS["te"]["Credits"], "కృతజ్ఞతలు")


if __name__ == "__main__":
    unittest.main()
