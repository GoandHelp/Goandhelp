import ast
import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx

from app.components.contact_feedback import contact_feedback
from app.components.feedback import (
    _normalize_contact_feedback,
    error_banner,
    success_banner,
)
from app.components.messages_panel import compose_area
from app.interface_catalog_contact_feedback import (
    CONTACT_FEEDBACK_CATALOGS,
    CONTACT_FEEDBACK_KEYS,
    CONTACT_FEEDBACK_LITERAL_KEYS,
    CONTACT_FEEDBACK_ROWS,
    CONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_catalog_forum_feedback import FORUM_FEEDBACK_CATALOGS
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui
from app.member_blocks import BLOCK_UNAVAILABLE_MESSAGE
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.contacts_state import ContactsState
from app.states.messaging_state import MessagingState

NON_LATIN_SCRIPTS = {
    "am": r"[\u1200-\u137f]",
    "ar": r"[\u0600-\u06ff]",
    "bn": r"[\u0980-\u09ff]",
    "my": r"[\u1000-\u109f]",
    "zh": r"[\u4e00-\u9fff]",
    "el": r"[\u0370-\u03ff]",
    "gu": r"[\u0a80-\u0aff]",
    "he": r"[\u0590-\u05ff]",
    "hi": r"[\u0900-\u097f]",
    "ja": r"[\u3040-\u30ff\u4e00-\u9fff]",
    "kn": r"[\u0c80-\u0cff]",
    "ko": r"[\uac00-\ud7af]",
    "ml": r"[\u0d00-\u0d7f]",
    "mr": r"[\u0900-\u097f]",
    "ne": r"[\u0900-\u097f]",
    "fa": r"[\u0600-\u06ff]",
    "ru": r"[\u0400-\u04ff]",
    "ta": r"[\u0b80-\u0bff]",
    "te": r"[\u0c00-\u0c7f]",
    "th": r"[\u0e00-\u0e7f]",
    "ur": r"[\u0600-\u06ff]",
}

EXPECTED_LITERAL_KEYS = (
    "Enter a subject of 1–120 characters.",
    "Write a few words before sending.",
    "Choose one of your contacts to write to.",
    "You can only message confirmed contacts — pick someone from your contacts list.",
    "We couldn't open that conversation — try refreshing your contacts.",
    "Please sign in to find fellow travellers.",
    "We couldn't load your contacts. Please try again.",
    "That traveller is no longer on Go and Help.",
    "Your session expired — please sign in again.",
    "That contact request is no longer waiting for you.",
    "That request has already been answered.",
    "We couldn't find that contact in your circle.",
    "Only confirmed contacts can be removed.",
    "Pick the neighbour you'd like to connect with.",
    "You're already the best company you have.",
    "Open a contact conversation first.",
    "You can only message confirmed contacts — wait until your request is accepted.",
    "We couldn't send your message. Please try again.",
    BLOCK_UNAVAILABLE_MESSAGE,
)
EXPECTED_TEMPLATE_KEYS = (
    "You and {name} are already contacts.",
    "Your request to {name} is already waiting for a reply.",
    "{name} already asked to connect — accept their request instead.",
    "Contact request sent to {name} — we'll let you know when they say hello back.",
    "{name} is now one of your contacts — say hello whenever you're passing through.",
    "Request from {name} declined — no hard feelings on the road.",
    "{name} is no longer in your contacts. You can always reconnect later.",
    "Message sent to {name}.",
    "Keep your hello under {limit} characters.",
    "Keep messages under {limit} characters.",
    "Keep the subject and message together under {limit} characters.",
)


def compiled_expression() -> str:
    source = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
    expression = str(contact_feedback(source))
    for key in CONTACT_FEEDBACK_TEMPLATE_KEYS:
        expression = expression.replace(
            str(ui(key)),
            f"(interfaceTextFixture[{json.dumps(key, ensure_ascii=False)}] ?? {json.dumps(key, ensure_ascii=False)})",
        )
    exact_lookup = ui(source).to(str)
    expression = expression.replace(
        str(exact_lookup),
        "(interfaceTextFixture[sourceFixture] ?? sourceFixture)",
    )
    expression = expression.replace(str(source), "sourceFixture")
    return expression


class ContactFeedbackTranslationTests(unittest.TestCase):
    def test_catalogs_slots_native_scripts_burmese_and_additive_registration(
        self,
    ):
        locales = {code for code, _label in SETTINGS_LANGUAGE_OPTIONS}
        non_english = locales - {"en"}
        self.assertEqual(len(locales), 39)
        self.assertEqual(len(non_english), 38)
        self.assertEqual(CONTACT_FEEDBACK_LITERAL_KEYS, EXPECTED_LITERAL_KEYS)
        self.assertEqual(CONTACT_FEEDBACK_TEMPLATE_KEYS, EXPECTED_TEMPLATE_KEYS)
        self.assertEqual(len(CONTACT_FEEDBACK_LITERAL_KEYS), 19)
        self.assertEqual(len(CONTACT_FEEDBACK_TEMPLATE_KEYS), 11)
        self.assertEqual(len(CONTACT_FEEDBACK_KEYS), 30)
        self.assertEqual(set(CONTACT_FEEDBACK_ROWS), non_english)
        self.assertEqual(set(CONTACT_FEEDBACK_CATALOGS), non_english)
        self.assertTrue(set(CONTACT_FEEDBACK_KEYS) <= set(COMPLETE_KEYS))
        self.assertEqual(
            sum(len(row) for row in CONTACT_FEEDBACK_ROWS.values()), 1140
        )
        self.assertEqual(dict(SETTINGS_LANGUAGE_OPTIONS)["my"], "Burmese")
        self.assertEqual(len(CONTACT_FEEDBACK_ROWS["my"]), 30)
        formatter = Formatter()
        localized_rows = set()
        for locale, entries in CONTACT_FEEDBACK_CATALOGS.items():
            self.assertEqual(set(entries), set(CONTACT_FEEDBACK_KEYS))
            row = CONTACT_FEEDBACK_ROWS[locale]
            self.assertEqual(len(row), 30)
            self.assertNotIn(tuple(row), localized_rows)
            localized_rows.add(tuple(row))
            for source, authored in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(authored.strip())
                    self.assertNotEqual(authored, source)
                    self.assertFalse(
                        authored.startswith((f"[{locale}]", f"{locale}:"))
                    )
                    self.assertEqual(
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(source)
                            if field
                        ),
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(authored)
                            if field
                        ),
                    )
                    self.assertEqual(
                        translate(locale, source), catalog(locale)[source]
                    )
                    registered = catalog(locale)[source]
                    self.assertTrue(registered.strip())
                    self.assertNotEqual(registered, source)
                    self.assertEqual(
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(source)
                            if field
                        ),
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(registered)
                            if field
                        ),
                    )
                    if locale in NON_LATIN_SCRIPTS:
                        self.assertRegex(authored, NON_LATIN_SCRIPTS[locale])
                        self.assertRegex(registered, NON_LATIN_SCRIPTS[locale])
                        prose = re.sub(r"\{(?:name|limit)\}", "", authored)
                        registered_prose = re.sub(
                            r"\{(?:name|limit)\}", "", registered
                        )
                        prose = prose.replace("Go and Help", "")
                        registered_prose = registered_prose.replace(
                            "Go and Help", ""
                        )
                        self.assertNotRegex(prose, r"[A-Za-z]")
                        self.assertNotRegex(registered_prose, r"[A-Za-z]")
        self.assertEqual(
            translate("en", BLOCK_UNAVAILABLE_MESSAGE),
            BLOCK_UNAVAILABLE_MESSAGE,
        )
        self.assertTrue(
            all(translate("en", key) == key for key in CONTACT_FEEDBACK_KEYS)
        )
        preserved_source = "Your session expired — please sign in again."
        for locale, existing in FORUM_FEEDBACK_CATALOGS.items():
            with self.subTest(preserved_locale=locale):
                self.assertEqual(
                    catalog(locale)[preserved_source],
                    existing[preserved_source],
                )
        i18n_tree = ast.parse(
            Path("app/interface_i18n.py").read_text(encoding="utf-8")
        )
        registration = next(
            node
            for node in i18n_tree.body
            if isinstance(node, ast.For)
            and ast.unparse(node.iter) == "CONTACT_FEEDBACK_CATALOGS.items()"
        )
        registration_source = ast.unparse(registration)
        self.assertIn(
            "ADDITIONAL_SETTINGS_CATALOGS[_language]", registration_source
        )
        self.assertIn(
            "_target_catalog.setdefault(_key, _value)", registration_source
        )
        self.assertNotIn(".update(", registration_source)
        self.assertIn(
            "*CONTACT_FEEDBACK_KEYS",
            ast.unparse(
                next(
                    node
                    for node in i18n_tree.body
                    if isinstance(node, ast.AnnAssign)
                    and isinstance(node.target, ast.Name)
                    and node.target.id == "COMPLETE_KEYS"
                )
            ),
        )

    @unittest.skipUnless(
        shutil.which("node"), "Node.js is required for compiled feedback checks"
    )
    def test_compiled_formatter_uses_real_catalogs_and_preserves_adversarial_values(
        self,
    ):
        expression = compiled_expression()
        self.assertIn(
            "interface_text",
            str(
                contact_feedback(
                    rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
                )._get_all_var_data()
            ),
        )
        names = (
            'You and someone are already contacts.\n$name $& {name} {limit} "quoted" <b>雪</b> שלום',
            'prefix\n{name} already asked to connect — accept their request instead. suffix="quoted"',
            "{name} is now one of your contacts — say hello whenever you're passing through.\n<em>$&</em>",
        )
        cases: list[tuple[str, str, str]] = []
        for locale, _label in SETTINGS_LANGUAGE_OPTIONS:
            current_catalog = catalog(locale)
            for source in CONTACT_FEEDBACK_LITERAL_KEYS:
                expected = source if locale == "en" else current_catalog[source]
                cases.append((source, expected, locale))
            for source in CONTACT_FEEDBACK_TEMPLATE_KEYS:
                slot = "name" if "{name}" in source else "limit"
                values = names if slot == "name" else ("0", "500", "2000")
                for value in values:
                    raw = source.replace(f"{{{slot}}}", value)
                    translated = (
                        source if locale == "en" else current_catalog[source]
                    )
                    expected = str(value).join(translated.split(f"{{{slot}}}"))
                    cases.append((raw, expected, locale))
            for original in (
                "Open the map",
                "Keep messages under many characters.",
                "An unknown sentence containing Open and {name} stays original.",
            ):
                cases.append((original, original, locale))
            if locale != "en":
                native = current_catalog[CONTACT_FEEDBACK_LITERAL_KEYS[0]]
                cases.append((native, native, locale))

        payload = {
            "expression": expression,
            "catalogs": {
                locale: catalog(locale)
                for locale, _label in SETTINGS_LANGUAGE_OPTIONS
            },
            "cases": [
                {
                    "source": source,
                    "expected": expected,
                    "locale": locale,
                }
                for source, expected, locale in cases
            ],
        }
        script = """
const payload = JSON.parse(require('fs').readFileSync(0, 'utf8'));
let sourceFixture = '';
let interfaceTextFixture = {};
const output = payload.cases.map(item => {
  sourceFixture = item.source;
  interfaceTextFixture = payload.catalogs[item.locale];
  return eval(payload.expression);
});
process.stdout.write(JSON.stringify(output));
"""
        result = subprocess.run(
            [shutil.which("node") or "node", "-e", script],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=40,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(cases))
        for value, (_source, expected, locale) in zip(
            actual, cases, strict=True
        ):
            with self.subTest(locale=locale, expected=expected):
                self.assertEqual(value, expected)

    def test_shared_banners_and_compose_error_bind_only_contact_feedback(self):
        contact_error = ContactsState.error
        contact_success = ContactsState.success
        messaging_error = MessagingState.error
        formatted_error = _normalize_contact_feedback(contact_error)
        formatted_success = _normalize_contact_feedback(contact_success)
        self.assertIsInstance(formatted_error, rx.Var)
        self.assertIsInstance(formatted_success, rx.Var)
        self.assertIn(
            "interface_text", str(formatted_error._get_all_var_data())
        )
        self.assertIn("error", str(formatted_error._get_all_var_data()))
        self.assertIn("success", str(formatted_success._get_all_var_data()))
        self.assertIs(
            _normalize_contact_feedback(messaging_error), messaging_error
        )
        literal = "Open a contact help page"
        self.assertIs(_normalize_contact_feedback(literal), literal)
        self.assertTrue(error_banner(contact_error).render())
        self.assertTrue(
            success_banner(
                contact_success, white_text=True, centered=True
            ).render()
        )
        self.assertTrue(error_banner(messaging_error).render())
        self.assertTrue(error_banner(literal).render())
        error_source = Path("app/components/feedback.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("return rx.cond(\n        message,", error_source)
        self.assertIn('role="alert"', error_source)
        self.assertIn('role="status"', error_source)
        self.assertIn(
            '"gah-inverse-text text-sm font-medium text-white"', error_source
        )
        self.assertIn(
            '"flex items-center justify-center text-center gap-2 rounded-xl border border-[#fba922] bg-[#fba922] px-4 py-3 w-full"',
            error_source,
        )
        panel = compose_area()
        self.assertTrue(panel.render())
        tree = ast.parse(
            Path("app/components/messages_panel.py").read_text(encoding="utf-8")
        )
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "compose_area"
        )
        bindings = [
            node
            for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "contact_feedback"
        ]
        self.assertEqual(len(bindings), 1)
        self.assertEqual(
            ast.unparse(bindings[0].args[0]), "ContactsState.error"
        )
        self.assertIn(
            "error_banner(ContactsState.error)",
            Path("app/components/messages_panel.py").read_text(
                encoding="utf-8"
            ),
        )
        self.assertIn(
            "success_banner(ContactsState.success)",
            Path("app/components/messages_panel.py").read_text(
                encoding="utf-8"
            ),
        )
        feedback_tree = ast.parse(error_source)
        for name, expected_text in (
            ("error_banner", "_normalize_contact_feedback(message)"),
            ("success_banner", "_normalize_contact_feedback(message)"),
        ):
            component = next(
                node
                for node in feedback_tree.body
                if isinstance(node, ast.FunctionDef) and node.name == name
            )
            paragraphs = [
                node
                for node in ast.walk(component)
                if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and ast.unparse(node.func) == "rx.el.p"
            ]
            self.assertTrue(
                any(
                    ast.unparse(node.args[0]) == expected_text
                    for node in paragraphs
                )
            )


if __name__ == "__main__":
    unittest.main()
