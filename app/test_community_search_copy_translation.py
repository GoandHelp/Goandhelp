import reflex as rx
from reflex.vars.object import ObjectVar

import ast
import inspect
import json
import re
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

from app.components import community_panel
from app.interface_catalog_community_search_copy import (
    COMMUNITY_SEARCH_COPY_CATALOGS as NATIVE,
    COMMUNITY_SEARCH_COPY_KEYS as KEYS,
    COMMUNITY_SEARCH_COPY_ROWS as ROWS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.scripts.audit_interface_copy import analyze_source
from app.states.auth_state import AuthState
from app.states.contacts_state import PersonResult


class CommunitySearchCopyTranslationTests(unittest.TestCase):
    def test_literal_shape_slots_native_scripts_and_username(self):
        tree = ast.parse(
            Path("app/interface_catalog_community_search_copy.py").read_text()
        )
        assignments = {
            n.target.id: n.value
            for n in tree.body
            if isinstance(n, ast.AnnAssign)
        }
        literal_keys = ast.literal_eval(
            assignments["COMMUNITY_SEARCH_COPY_KEYS"]
        )
        literal_rows = assignments["COMMUNITY_SEARCH_COPY_ROWS"]
        self.assertEqual(literal_keys, KEYS)
        self.assertEqual(ast.literal_eval(literal_rows), ROWS)
        self.assertEqual(len(literal_rows.keys), 38)
        self.assertEqual(
            len({ast.literal_eval(k) for k in literal_rows.keys}), 38
        )
        self.assertEqual(len(KEYS), 9)
        self.assertEqual(len(set(KEYS)), 9)
        self.assertEqual(
            set(ROWS), {c for c, _ in SETTINGS_LANGUAGE_OPTIONS if c != "en"}
        )
        self.assertEqual(sum(len(row.split("|")) for row in ROWS.values()), 342)
        scripts = {
            "am": "[\u1200-\u137f]",
            "ar": "[\u0600-\u06ff]",
            "fa": "[\u0600-\u06ff]",
            "ur": "[\u0600-\u06ff]",
            "he": "[\u0590-\u05ff]",
            "bn": "[\u0980-\u09ff]",
            "gu": "[\u0a80-\u0aff]",
            "hi": "[\u0900-\u097f]",
            "mr": "[\u0900-\u097f]",
            "ne": "[\u0900-\u097f]",
            "kn": "[\u0c80-\u0cff]",
            "ml": "[\u0d00-\u0d7f]",
            "ta": "[\u0b80-\u0bff]",
            "te": "[\u0c00-\u0c7f]",
            "my": "[\u1000-\u109f]",
            "zh": "[\u4e00-\u9fff]",
            "ja": "[\u3040-\u30ff\u4e00-\u9fff]",
            "ko": "[\uac00-\ud7af]",
            "th": "[\u0e00-\u0e7f]",
            "el": "[\u0370-\u03ff]",
            "ru": "[\u0400-\u04ff]",
        }
        for locale, entries in NATIVE.items():
            self.assertEqual(tuple(entries), KEYS)
            for source, value in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(value.strip())
                    self.assertNotIn(
                        value.casefold(), {k.casefold() for k in KEYS}
                    )
                    slots = lambda text: Counter(
                        n for _, n, _, _ in Formatter().parse(text) if n
                    )
                    self.assertEqual(slots(value), slots(source))
                    self.assertEqual(
                        value.count("@username"), source.count("@username")
                    )
                    self.assertRegex(value, scripts.get(locale, "[A-Za-zÀ-ž]"))
                    if locale in scripts:
                        self.assertNotRegex(
                            value.replace("@username", ""), "[A-Za-z]"
                        )

    def test_runtime_registration_complete_keys_and_english_identity(self):
        self.assertTrue(set(KEYS).issubset(COMPLETE_KEYS))
        for locale, entries in NATIVE.items():
            for source, value in entries.items():
                self.assertEqual(catalog(locale)[source], value)
                self.assertEqual(translate(locale, source), value)
                self.assertEqual(translate("en", source), source)
                self.assertEqual(catalog("en").get(source, source), source)
        source = Path("app/interface_i18n.py").read_text()
        tree = ast.parse(source)
        registration = next(
            n
            for n in tree.body
            if isinstance(n, ast.For)
            and ast.unparse(n.iter) == "COMMUNITY_SEARCH_COPY_CATALOGS.items()"
        )
        self.assertIn(
            "ADDITIONAL_SETTINGS_CATALOGS[_language]", ast.unparse(registration)
        )
        self.assertIn("else CATALOGS[_language]", ast.unparse(registration))
        self.assertIn(
            "_target_catalog.setdefault(_key, _value)",
            ast.unparse(registration),
        )

    def test_compiled_reactive_lookup_switches_all_locales_without_services(
        self,
    ):
        expression = str(
            ui(rx.Var(_js_expr="sourceFixture", _var_type=str).to(str))
        )
        expression = expression.replace(
            str(AuthState.interface_text), "interfaceTextFixture"
        )
        sequence = [*NATIVE, "en", "fr", "ur", "en"]
        payload = {
            "expression": expression,
            "sources": KEYS,
            "sequence": sequence,
            "catalogs": {
                c: {k: catalog(c).get(k, k) for k in KEYS} for c in sequence
            },
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
let interfaceTextFixture = {};
let sourceFixture = '';
const output = p.sequence.map(locale => {
  interfaceTextFixture = p.catalogs[locale];
  return p.sources.map(source => { sourceFixture = source; return eval(p.expression); });
});
process.stdout.write(JSON.stringify(output));
"""
        result = subprocess.run(
            ["node", "-e", script],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            [[translate(c, k) for k in KEYS] for c in sequence],
        )

    def test_component_wrappers_raw_fields_callbacks_render_and_bounded_audit(
        self,
    ):
        functions = (
            community_panel.search_filters,
            community_panel.result_card,
            community_panel.search_results,
        )
        source = "\n".join(inspect.getsource(f) for f in functions)
        tree = ast.parse(source)
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        wrappers = [
            n
            for n in calls
            if ast.unparse(n.func) == "ui"
            and n.args
            and isinstance(n.args[0], ast.Constant)
            and n.args[0].value in KEYS
        ]
        self.assertEqual(
            Counter(n.args[0].value for n in wrappers), Counter(KEYS)
        )
        parents = {
            child: node
            for node in ast.walk(tree)
            for child in ast.iter_child_nodes(node)
        }
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and node.value in KEYS:
                self.assertIn(parents[node], wrappers)
        for field in (
            "name",
            "handle",
            "headline",
            "city",
            "nationality",
            "status_label",
        ):
            accesses = [
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.Subscript)
                and ast.unparse(n.value) == "person"
                and ast.literal_eval(n.slice) == field
            ]
            self.assertTrue(accesses)
            for access in accesses:
                self.assertFalse(
                    isinstance(parents[access], ast.Call)
                    and ast.unparse(parents[access].func) == "ui"
                )
        handlers = [
            ast.unparse(k.value)
            for n in calls
            for k in n.keywords
            if k.arg == "on_click"
        ]
        self.assertEqual(
            handlers,
            [
                "ContactsState.clear_search",
                "ContactsState.search_people",
                "lambda: ContactsState.send_request(person['id'], '')",
                "lambda: ContactsState.accept_request(person['link_id'])",
            ],
        )
        for token in (
            "ContactsState.is_requesting",
            "ContactsState.is_responding",
            'person["can_request"]',
            'person["can_respond"]',
            'person["is_contact"]',
            'block_member_button(person["id"], person["name"])',
            'message_control(person["id"], person["name"])',
            "REPORT_TARGET_PROFILE",
            'person_avatar(person["avatar_path"], person["avatar_seed"])',
            'person["verified"]',
            '"Maya"',
            '"maya.lisbon"',
            '"Porto"',
        ):
            self.assertIn(token, source)
        self.assertIn(
            'placeholder="Portugal"',
            inspect.getsource(community_panel.nationality_field),
        )
        self.assertEqual(
            [f for f in analyze_source(source) if f["source"] in KEYS], []
        )
        person = ObjectVar(_js_expr="personFixture", _var_type=PersonResult)
        for component in (
            community_panel.search_filters(),
            community_panel.search_results(),
            community_panel.result_card(person),
        ):
            self.assertTrue(component.render())
            self.assertTrue(str(component))


if __name__ == "__main__":
    unittest.main()
