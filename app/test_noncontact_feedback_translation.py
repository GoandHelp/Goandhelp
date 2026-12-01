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

from app.components.feedback import (
    _normalize_contact_feedback,
    _normalize_owned_feedback,
    error_banner,
    success_banner,
)
from app.components.noncontact_feedback import noncontact_feedback
from app.interface_catalog_contact_feedback import CONTACT_FEEDBACK_CATALOGS
from app.interface_catalog_noncontact_feedback import (
    NONCONTACT_FEEDBACK_CATALOGS,
    NONCONTACT_FEEDBACK_EXTRA_CATALOGS,
    NONCONTACT_FEEDBACK_KEYS,
    NONCONTACT_FEEDBACK_LITERAL_KEYS,
    NONCONTACT_FEEDBACK_ROWS,
    NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, ui
from app.member_blocks import BLOCK_UNAVAILABLE_MESSAGE
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.contacts_state import ContactsState
from app.states.messaging_state import MessagingState
from app.states.noncontact_state import NonContactMessagingState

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


def compiled_expression() -> str:
    source = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
    expression = str(noncontact_feedback(source))
    template = NONCONTACT_FEEDBACK_TEMPLATE_KEYS[0]
    localized_template = ui(template).to(str)
    expression = expression.replace(
        str(localized_template),
        f"(interfaceTextFixture[{json.dumps(template, ensure_ascii=False)}] ?? {json.dumps(template, ensure_ascii=False)})",
    )
    exact_lookup = ui(source).to(str)
    expression = expression.replace(
        str(exact_lookup),
        "(interfaceTextFixture[sourceFixture] ?? sourceFixture)",
    )
    return expression.replace(str(source), "sourceFixture")


class NonContactFeedbackTranslationTests(unittest.TestCase):
    def test_catalog_rows_slots_scripts_and_additive_registration(self):
        locales = {code for code, _label in SETTINGS_LANGUAGE_OPTIONS}
        non_english = locales - {"en"}
        self.assertEqual(len(locales), 39)
        self.assertEqual(len(non_english), 38)
        self.assertEqual(
            NONCONTACT_FEEDBACK_LITERAL_KEYS,
            (
                "Please sign in to send a message.",
                "Choose someone to write to first.",
                "You can't message yourself.",
                "Write a few words before sending.",
                "That member is no longer on Go and Help.",
                BLOCK_UNAVAILABLE_MESSAGE,
                "We couldn't open that conversation.",
                "Message sent — their reply lands in your Inbox.",
                "We couldn't load your conversations. Please try again.",
                "That conversation isn't available to you.",
                "Please sign in to reply.",
                "Open a conversation first.",
                "Reply sent.",
                "We couldn't send your reply. Please try again.",
            ),
        )
        self.assertEqual(
            NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
            ("Messages are limited to {limit} characters.",),
        )
        self.assertEqual(len(NONCONTACT_FEEDBACK_KEYS), 15)
        self.assertEqual(
            set(NONCONTACT_FEEDBACK_CATALOGS), non_english - {"ru", "ur"}
        )
        self.assertEqual(set(NONCONTACT_FEEDBACK_EXTRA_CATALOGS), {"ru", "ur"})
        self.assertEqual(
            set(NONCONTACT_FEEDBACK_ROWS), non_english - {"ru", "ur"}
        )
        self.assertEqual(
            sum(
                len(row.split("|")) for row in NONCONTACT_FEEDBACK_ROWS.values()
            ),
            540,
        )
        self.assertEqual(
            sum(
                len(row) for row in NONCONTACT_FEEDBACK_EXTRA_CATALOGS.values()
            ),
            30,
        )
        self.assertTrue(set(NONCONTACT_FEEDBACK_KEYS) <= set(COMPLETE_KEYS))
        formatter = Formatter()
        locale_rows: set[tuple[str, ...]] = set()
        all_catalogs = {
            **NONCONTACT_FEEDBACK_CATALOGS,
            **NONCONTACT_FEEDBACK_EXTRA_CATALOGS,
        }
        self.assertEqual(set(all_catalogs), non_english)
        for locale, entries in all_catalogs.items():
            with self.subTest(locale=locale):
                self.assertEqual(set(entries), set(NONCONTACT_FEEDBACK_KEYS))
                values = tuple(entries[key] for key in NONCONTACT_FEEDBACK_KEYS)
                self.assertNotIn(values, locale_rows)
                locale_rows.add(values)
                for source, authored in entries.items():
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
                        catalog(locale)[source], translate_value(locale, source)
                    )
                    self.assertNotEqual(catalog(locale)[source], source)
                    if locale in NON_LATIN_SCRIPTS:
                        self.assertRegex(authored, NON_LATIN_SCRIPTS[locale])
                        prose = authored.replace("Go and Help", "")
                        prose = re.sub(r"\{limit\}", "", prose)
                        self.assertNotRegex(prose, r"[A-Za-z]")
        self.assertEqual(
            catalog("en").get(
                NONCONTACT_FEEDBACK_LITERAL_KEYS[0],
                NONCONTACT_FEEDBACK_LITERAL_KEYS[0],
            ),
            NONCONTACT_FEEDBACK_LITERAL_KEYS[0],
        )
        self.assertTrue(
            all(
                translate_value("en", source) == source
                for source in NONCONTACT_FEEDBACK_KEYS
            )
        )
        preserved_contact_source = "Write a few words before sending."
        for locale, expected in CONTACT_FEEDBACK_CATALOGS.items():
            self.assertEqual(
                catalog(locale)[preserved_contact_source],
                expected[preserved_contact_source],
            )

        tree = ast.parse(
            Path("app/interface_i18n.py").read_text(encoding="utf-8")
        )
        registration = next(
            node
            for node in tree.body
            if isinstance(node, ast.For)
            and "NONCONTACT_FEEDBACK_CATALOGS" in ast.unparse(node.iter)
        )
        registration_source = ast.unparse(registration)
        self.assertIn("NONCONTACT_FEEDBACK_EXTRA_CATALOGS", registration_source)
        self.assertIn(
            "ADDITIONAL_SETTINGS_CATALOGS[_language]", registration_source
        )
        self.assertIn(
            "_target_catalog.setdefault(_key, _value)", registration_source
        )
        self.assertNotIn(".update(", registration_source)
        complete_keys = next(
            node
            for node in tree.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "COMPLETE_KEYS"
        )
        self.assertIn("*NONCONTACT_FEEDBACK_KEYS", ast.unparse(complete_keys))

    @unittest.skipUnless(
        shutil.which("node"), "Node.js is required for compiled feedback checks"
    )
    def test_compiled_formatter_uses_real_catalogs_and_preserves_unknown_values(
        self,
    ):
        expression = compiled_expression()
        compiled_var = noncontact_feedback(
            rx.Var(_js_expr="sourceFixture", _var_type=str)
        )
        self.assertIn("interface_text", str(compiled_var._get_all_var_data()))
        cases: list[tuple[str, str, str]] = []
        for locale, _label in SETTINGS_LANGUAGE_OPTIONS:
            translations = catalog(locale)
            for source in NONCONTACT_FEEDBACK_LITERAL_KEYS:
                expected = source if locale == "en" else translations[source]
                cases.append((source, expected, locale))
            for limit in ("0", "2000", "9999"):
                source = f"Messages are limited to {limit} characters."
                translated = (
                    source
                    if locale == "en"
                    else translations[NONCONTACT_FEEDBACK_TEMPLATE_KEYS[0]]
                )
                expected = translated.replace("{limit}", limit)
                cases.append((source, expected, locale))
            for original in (
                "Messages are limited to many characters.",
                "Open the map",
                "A message body containing Open the map stays original.",
            ):
                cases.append((original, original, locale))
            if locale != "en":
                native = translations["Write a few words before sending."]
                cases.append((native, native, locale))

        payload = {
            "expression": expression,
            "catalogs": {
                locale: catalog(locale)
                for locale, _label in SETTINGS_LANGUAGE_OPTIONS
            },
            "cases": [
                {"source": source, "expected": expected, "locale": locale}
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
        for received, (source, expected, locale) in zip(
            actual, cases, strict=True
        ):
            with self.subTest(locale=locale, source=source):
                self.assertEqual(received, expected)

    def test_owned_banner_normalization_and_noncontact_panel_contracts(self):
        contact_error = ContactsState.error
        contact_success = ContactsState.success
        noncontact_error = NonContactMessagingState.error
        noncontact_success = NonContactMessagingState.success
        self.assertIs(
            _normalize_contact_feedback(noncontact_error), noncontact_error
        )
        self.assertIs(
            _normalize_contact_feedback(noncontact_success), noncontact_success
        )
        for message in (
            contact_error,
            contact_success,
            noncontact_error,
            noncontact_success,
        ):
            self.assertIsInstance(_normalize_owned_feedback(message), rx.Var)
        self.assertIn(
            "interface_text",
            str(
                _normalize_owned_feedback(noncontact_error)._get_all_var_data()
            ),
        )
        messaging_error = MessagingState.error
        self.assertIs(
            _normalize_owned_feedback(messaging_error), messaging_error
        )
        member_name = NonContactMessagingState.compose_target_name
        self.assertIs(_normalize_owned_feedback(member_name), member_name)
        message_body = NonContactMessagingState.messages[0]["body"]
        self.assertIs(_normalize_owned_feedback(message_body), message_body)
        preview = NonContactMessagingState.selected["last_preview"]
        self.assertIs(_normalize_owned_feedback(preview), preview)
        literal = "Open the map"
        localized = rx.Var(_js_expr="alreadyLocalizedFixture", _var_type=str)
        self.assertIs(_normalize_owned_feedback(literal), literal)
        self.assertIs(_normalize_owned_feedback(localized), localized)
        self.assertTrue(error_banner(noncontact_error).render())
        self.assertTrue(success_banner(noncontact_success).render())
        self.assertTrue(
            success_banner(
                noncontact_success, white_text=True, centered=True
            ).render()
        )
        self.assertTrue(error_banner("").render())
        self.assertTrue(success_banner("").render())

        feedback_source = Path("app/components/feedback.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("return rx.cond(\n        message,", feedback_source)
        self.assertIn('role="alert"', feedback_source)
        self.assertIn('role="status"', feedback_source)
        self.assertIn(
            '"gah-inverse-text text-sm font-medium text-white"', feedback_source
        )
        self.assertIn(
            '"flex items-center justify-center text-center gap-2 rounded-xl border border-[#fba922] bg-[#fba922] px-4 py-3 w-full"',
            feedback_source,
        )
        feedback_tree = ast.parse(feedback_source)
        for function_name in ("error_banner", "success_banner"):
            function = next(
                node
                for node in feedback_tree.body
                if isinstance(node, ast.FunctionDef)
                and node.name == function_name
            )
            paragraphs = [
                node
                for node in ast.walk(function)
                if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and ast.unparse(node.func) == "rx.el.p"
            ]
            self.assertTrue(
                any(
                    ast.unparse(node.args[0])
                    == "_normalize_owned_feedback(message)"
                    for node in paragraphs
                )
            )

        from app.components.noncontact_panel import (
            compose_form,
            noncontact_conversation_view,
        )

        self.assertTrue(
            compose_form(
                NonContactMessagingState.compose_target_id,
                NonContactMessagingState.compose_target_name,
            ).render()
        )
        self.assertTrue(noncontact_conversation_view().render())
        panel_tree = ast.parse(
            Path("app/components/noncontact_panel.py").read_text(
                encoding="utf-8"
            )
        )
        compose = next(
            node
            for node in panel_tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "compose_form"
        )
        self.assertIn(
            "error_banner(NonContactMessagingState.error)", ast.unparse(compose)
        )
        thread = next(
            node
            for node in panel_tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "noncontact_conversation_view"
        )
        self.assertIn(
            "error_banner(NonContactMessagingState.error)", ast.unparse(thread)
        )
        self.assertIn(
            "success_banner(NonContactMessagingState.success)",
            ast.unparse(thread),
        )


def translate_value(locale: str, source: str) -> str:
    from app.interface_i18n import translate

    return translate(locale, source)


if __name__ == "__main__":
    unittest.main()
