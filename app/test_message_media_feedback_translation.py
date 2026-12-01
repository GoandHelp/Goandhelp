import ast
import json
import re
import shutil
import subprocess
import unittest
import unicodedata
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx

from app.components.contact_feedback import contact_feedback
from app.components.feedback import (
    _normalize_contact_feedback,
    _normalize_owned_feedback,
    error_banner,
    success_banner,
)
from app.components.job_feedback import job_feedback
from app.components.message_attachments import message_attachments
from app.components.message_media_feedback import message_media_feedback
from app.components.noncontact_feedback import noncontact_feedback
from app.interface_catalog_contact_feedback import (
    CONTACT_FEEDBACK_CATALOGS,
    CONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_catalog_forum_feedback import FORUM_FEEDBACK_CATALOGS
from app.interface_catalog_job_feedback import JOB_FEEDBACK_TEMPLATE_KEYS
from app.interface_catalog_job_feedback_literals import (
    JOB_FEEDBACK_LITERAL_CATALOGS,
)
from app.interface_catalog_message_media_feedback import (
    MESSAGE_MEDIA_FEEDBACK_CATALOGS,
    MESSAGE_MEDIA_FEEDBACK_KEYS,
    _MESSAGE_MEDIA_ROWS,
)
from app.interface_catalog_noncontact_feedback import (
    NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.contacts_state import ContactsState
from app.states.message_attachment_state import MessageAttachmentState
from app.states.message_deletion_state import MessageDeletionState
from app.states.messaging_state import MessagingState
from app.states.noncontact_state import NonContactMessagingState

EXPECTED_KEYS = (
    "Couldn't remove a staged photo. Please try again.",
    "Couldn't remove that photo. Please try again.",
    "Open a signed-in conversation before attaching photos.",
    "Attach at most five photos per message.",
    "Choose JPEG, PNG or WebP photos only.",
    "That photo is invalid. Use a static JPEG, PNG or WebP up to 3 MB.",
    "Conversation changed. Attach the photos again.",
    "Couldn't attach photos. Please try again.",
    "Invalid conversation",
    "That conversation isn't available to you.",
    "Your session expired — please sign in again.",
    "Conversation changed. Open the conversation and send again.",
    "These photos belong to another conversation. Attach them again.",
    "Wait for your photos to finish uploading.",
    "Write a few words before sending.",
    "Keep messages under 2000 characters.",
    "A staged photo is missing. Remove it and attach again.",
    "Conversation changed. Send again from the correct thread.",
    "Source photo exceeds 3 MB",
    "That message is not available.",
    "Message deleted.",
    "That message is no longer available.",
    "Message deleted, but photo cleanup failed. Please contact support.",
    "We couldn't delete that message. Please try again.",
)
FIVE_PHOTO_WORDS = {
    "am": "አምስት",
    "ar": "خمس",
    "bn": "পাঁচ",
    "my": "ငါး",
    "zh": "五",
    "cs": "pět",
    "da": "fem",
    "nl": "vijf",
    "fi": "viisi",
    "fr": "cinq",
    "de": "fünf",
    "el": "πέντε",
    "gu": "પાંચ",
    "he": "חמש",
    "hi": "पाँच",
    "hu": "öt",
    "id": "lima",
    "it": "cinque",
    "ja": "5",
    "kn": "ಐದು",
    "ko": "5",
    "ml": "അഞ്ച്",
    "mr": "पाच",
    "ne": "पाँच",
    "fa": "پنج",
    "pl": "pięć",
    "pt": "cinco",
    "ro": "cinci",
    "ru": "пять",
    "es": "cinco",
    "sw": "tano",
    "sv": "fem",
    "ta": "ஐந்து",
    "te": "ఐదు",
    "th": "ห้า",
    "tr": "beş",
    "vi": "năm",
    "ur": "پانچ",
}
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


def compiled_expression(formatter) -> str:
    source = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
    expression = str(formatter(source))
    templates = (
        *CONTACT_FEEDBACK_TEMPLATE_KEYS,
        *NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
        *JOB_FEEDBACK_TEMPLATE_KEYS,
    )
    for template in templates:
        expression = expression.replace(
            str(ui(template).to(str)),
            f"(interfaceTextFixture[{json.dumps(template, ensure_ascii=False)}] ?? {json.dumps(template, ensure_ascii=False)})",
        )
    exact = ui(source).to(str)
    expression = expression.replace(
        str(exact), "(interfaceTextFixture[sourceFixture] ?? sourceFixture)"
    )
    expression = expression.replace(str(source), "sourceFixture")
    return expression


class MessageMediaFeedbackTranslationTests(unittest.TestCase):
    def test_catalog_shape_native_rows_and_additive_registration(self):
        locales = {code for code, _label in SETTINGS_LANGUAGE_OPTIONS}
        non_english = locales - {"en"}
        self.assertEqual(MESSAGE_MEDIA_FEEDBACK_KEYS, EXPECTED_KEYS)
        self.assertEqual(len(MESSAGE_MEDIA_FEEDBACK_KEYS), 24)
        self.assertEqual(len(locales), 39)
        self.assertEqual(len(non_english), 38)
        self.assertEqual(set(_MESSAGE_MEDIA_ROWS), non_english)
        self.assertEqual(set(MESSAGE_MEDIA_FEEDBACK_CATALOGS), non_english)
        self.assertEqual(sum(map(len, _MESSAGE_MEDIA_ROWS.values())), 912)
        self.assertTrue(set(EXPECTED_KEYS) <= set(COMPLETE_KEYS))
        self.assertTrue(
            all("{" not in key and "}" not in key for key in EXPECTED_KEYS)
        )
        rows = set()
        for locale, entries in MESSAGE_MEDIA_FEEDBACK_CATALOGS.items():
            self.assertEqual(set(entries), set(EXPECTED_KEYS))
            row = _MESSAGE_MEDIA_ROWS[locale].split("¦")
            self.assertEqual(len(row), 24)
            self.assertNotIn(tuple(row), rows)
            rows.add(tuple(row))
            self.assertIn(FIVE_PHOTO_WORDS[locale], entries[EXPECTED_KEYS[3]])
            self.assertIn("JPEG", entries[EXPECTED_KEYS[4]])
            self.assertIn("PNG", entries[EXPECTED_KEYS[4]])
            self.assertIn("WebP", entries[EXPECTED_KEYS[4]])
            self.assertIn("MB", entries[EXPECTED_KEYS[5]])
            self.assertIn("MB", entries[EXPECTED_KEYS[18]])
            for source_index, number in ((5, "3"), (15, "2000")):
                digits = re.findall(
                    r"\d+", entries[EXPECTED_KEYS[source_index]]
                )
                normalized = [
                    "".join(str(unicodedata.decimal(char)) for char in value)
                    for value in digits
                ]
                self.assertIn(number, normalized)
            for source, value in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(value.strip())
                    self.assertNotEqual(value, source)
                    self.assertEqual(
                        Counter(
                            field
                            for _, field, _, _ in Formatter().parse(source)
                            if field
                        ),
                        Counter(
                            field
                            for _, field, _, _ in Formatter().parse(value)
                            if field
                        ),
                    )
                    self.assertEqual(
                        translate(locale, source), catalog(locale)[source]
                    )
                    self.assertNotEqual(catalog(locale)[source], source)
                    if locale in NON_LATIN_SCRIPTS:
                        self.assertRegex(value, NON_LATIN_SCRIPTS[locale])
                        prose = re.sub(
                            r"(?i)\b(?:JPEG|PNG|WEBP|MB)\b", "", value
                        )
                        prose = re.sub(r"[\d\W_]", "", prose)
                        self.assertNotRegex(prose, r"[A-Za-z]")
        self.assertEqual(dict(SETTINGS_LANGUAGE_OPTIONS)["my"], "Burmese")
        self.assertNotIn("cs", NON_LATIN_SCRIPTS)
        for source in EXPECTED_KEYS:
            self.assertEqual(translate("en", source), source)
        for locale in non_english:
            self.assertEqual(
                catalog(locale)["Write a few words before sending."],
                CONTACT_FEEDBACK_CATALOGS[locale][
                    "Write a few words before sending."
                ],
            )
            self.assertEqual(
                catalog(locale)["Keep messages under 2000 characters."],
                JOB_FEEDBACK_LITERAL_CATALOGS[locale][
                    "Keep messages under 2000 characters."
                ],
            )
        for locale, entries in FORUM_FEEDBACK_CATALOGS.items():
            session_key = "Your session expired — please sign in again."
            if session_key in entries:
                self.assertEqual(
                    catalog(locale)[session_key], entries[session_key]
                )
        tree = ast.parse(
            Path("app/interface_i18n.py").read_text(encoding="utf-8")
        )
        registration = next(
            node
            for node in tree.body
            if isinstance(node, ast.For)
            and ast.unparse(node.iter)
            == "MESSAGE_MEDIA_FEEDBACK_CATALOGS.items()"
        )
        source = ast.unparse(registration)
        self.assertIn("ADDITIONAL_SETTINGS_CATALOGS[_language]", source)
        self.assertIn("CATALOGS[_language]", source)
        self.assertIn("_target_catalog.setdefault(_key, _value)", source)
        self.assertNotIn(".update(", source)
        complete = next(
            node
            for node in tree.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "COMPLETE_KEYS"
        )
        self.assertIn("*MESSAGE_MEDIA_FEEDBACK_KEYS", ast.unparse(complete))

    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_compiled_formatters_use_real_catalogs_and_keep_unknown_text(self):
        formatters = (
            message_media_feedback,
            contact_feedback,
            noncontact_feedback,
            job_feedback,
        )
        expressions = [
            compiled_expression(formatter) for formatter in formatters
        ]
        media_sources = MESSAGE_MEDIA_FEEDBACK_KEYS
        hostile = (
            "member {name} $& <b>雪</b> שלום\nsecond line",
            "Open conversation {limit} ${value} & <img src=x>\nمرحبا",
        )
        cases = []
        projections = {}
        for locale, _label in SETTINGS_LANGUAGE_OPTIONS:
            full = catalog(locale)
            keys = {
                *MESSAGE_MEDIA_FEEDBACK_KEYS,
                *CONTACT_FEEDBACK_TEMPLATE_KEYS,
                *NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
                *JOB_FEEDBACK_TEMPLATE_KEYS,
            }
            projections[locale] = {key: full.get(key, key) for key in keys}
            for source in media_sources:
                for index in range(4):
                    expected = (
                        source if locale == "en" else full.get(source, source)
                    )
                    if (
                        index == 1
                        and source == "Keep messages under 2000 characters."
                    ):
                        template = "Keep messages under {limit} characters."
                        localized = (
                            source
                            if locale == "en"
                            else full.get(template, template)
                        )
                        expected = "2000".join(localized.split("{limit}"))
                    cases.append((index, source, expected, locale))
            for unknown in (
                "Open the map",
                "Keep messages under many characters.",
                *hostile,
            ):
                for index in range(4):
                    cases.append((index, unknown, unknown, locale))
            if locale != "en":
                native = full[media_sources[0]]
                cases.append((0, native, native, locale))
        payload = {
            "expressions": expressions,
            "catalogs": projections,
            "cases": cases,
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
let sourceFixture = '';
let interfaceTextFixture = {};
const result = p.cases.map(([i, source, expected, locale]) => {
  sourceFixture = source;
  interfaceTextFixture = p.catalogs[locale];
  return [eval(p.expressions[i]), expected, locale, source];
});
process.stdout.write(JSON.stringify(result));
"""
        result = subprocess.run(
            [shutil.which("node") or "node", "-e", script],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=40,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for actual, expected, locale, source in json.loads(result.stdout):
            with self.subTest(locale=locale, source=source):
                self.assertEqual(actual, expected)
        for formatter in formatters:
            self.assertIn(
                "interface_text",
                str(
                    formatter(
                        rx.Var(_js_expr="sourceFixture", _var_type=str)
                    )._get_all_var_data()
                ),
            )

    def test_owned_banners_attachment_copy_and_literal_scope(self):
        self.assertIsInstance(
            _normalize_owned_feedback(MessageDeletionState.error), rx.Var
        )
        self.assertIsInstance(
            _normalize_owned_feedback(MessageDeletionState.success), rx.Var
        )
        self.assertIsInstance(
            _normalize_owned_feedback(MessageAttachmentState.error), rx.Var
        )
        self.assertIsInstance(
            _normalize_contact_feedback(ContactsState.error), rx.Var
        )
        self.assertIsInstance(
            _normalize_owned_feedback(ContactsState.success), rx.Var
        )
        self.assertIsInstance(
            _normalize_owned_feedback(NonContactMessagingState.error), rx.Var
        )
        self.assertIsInstance(
            _normalize_owned_feedback(NonContactMessagingState.success), rx.Var
        )
        self.assertIs(
            _normalize_contact_feedback(MessagingState.error),
            MessagingState.error,
        )
        member_text = "Alice wrote {name} $& <p>雪</p> שלום\nkeep unchanged"
        self.assertIs(_normalize_owned_feedback(member_text), member_text)
        self.assertTrue(error_banner(MessageDeletionState.error).render())
        self.assertTrue(success_banner(MessageDeletionState.success).render())
        self.assertTrue(error_banner(ContactsState.error).render())
        self.assertTrue(error_banner(NonContactMessagingState.error).render())
        self.assertTrue(error_banner(MessagingState.error).render())
        self.assertTrue(message_attachments().render())
        feedback_source = Path("app/components/feedback.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("MessageDeletionState.error._js_expr", feedback_source)
        self.assertIn("MessageDeletionState.success._js_expr", feedback_source)
        self.assertIn("MessageAttachmentState.error._js_expr", feedback_source)
        self.assertIn("_normalize_owned_feedback(message)", feedback_source)
        self.assertIn('role="alert"', feedback_source)
        self.assertIn('role="status"', feedback_source)
        upload_source = Path("app/components/message_attachments.py").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "message_media_feedback(MessageAttachmentState.error)",
            upload_source,
        )
        self.assertIn("max_files=5", upload_source)
        self.assertIn("max_size=3_000_000", upload_source)
        self.assertIn('"image/jpeg"', upload_source)
        self.assertIn('"image/png"', upload_source)
        self.assertIn('"image/webp"', upload_source)
        self.assertIn(
            "on_drop=MessageAttachmentState.upload_photos(", upload_source
        )
        self.assertIn('id="inbox_message_photos"', upload_source)
        self.assertIn(
            "rx.cond(\n            MessageAttachmentState.error,", upload_source
        )
        self.assertIn('role="alert"', upload_source)
        self.assertIn(
            'class_name="px-2 pb-2 text-sm text-[#b86e08]"', upload_source
        )
        panel_source = Path("app/components/messages_panel.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("error_banner(MessageDeletionState.error)", panel_source)
        self.assertIn(
            "success_banner(MessageDeletionState.success)", panel_source
        )
        self.assertIn(
            'rx.upload_files(upload_id="inbox_message_photos")', upload_source
        )


if __name__ == "__main__":
    unittest.main()
