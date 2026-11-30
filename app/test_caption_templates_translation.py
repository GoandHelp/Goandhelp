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
from reflex.vars.object import ObjectVar

from app.components.admin_panel import safety_row
from app.components.profile_tabs import pending_application_card
from app.interface_catalog_caption_templates import (
    CAPTION_TEMPLATE_CATALOGS,
    CAPTION_TEMPLATE_KEYS,
    CAPTION_TEMPLATE_ROWS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui_template
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.auth_state import AuthState


SLOTS = ("note", "score", "count")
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


def function_node(path: str, name: str) -> ast.FunctionDef:
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    return next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )


def value_access(node: ast.AST, root: str, key: str) -> bool:
    return (
        isinstance(node, ast.Subscript)
        and isinstance(node.value, ast.Name)
        and node.value.id == root
        and isinstance(node.slice, ast.Constant)
        and node.slice.value == key
    )


class CaptionTemplatesTranslationTests(unittest.TestCase):
    def test_literal_catalog_coverage_slots_and_native_scripts(self):
        tree = ast.parse(
            Path("app/interface_catalog_caption_templates.py").read_text(
                encoding="utf-8"
            )
        )
        assignments = {
            node.target.id: node.value
            for node in tree.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
        }
        literal_keys = ast.literal_eval(assignments["CAPTION_TEMPLATE_KEYS"])
        rows_node = assignments["CAPTION_TEMPLATE_ROWS"]
        self.assertIsInstance(rows_node, ast.Dict)
        self.assertEqual(
            literal_keys,
            ("Admin note: {note}", "{score}/100 give score", "{count} helped"),
        )
        self.assertEqual(ast.literal_eval(rows_node), CAPTION_TEMPLATE_ROWS)
        self.assertTrue(
            all(isinstance(value, ast.Constant) for value in rows_node.values)
        )
        locales = {code for code, _label in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertEqual(len(locales), 38)
        self.assertEqual(set(CAPTION_TEMPLATE_ROWS), locales)
        self.assertEqual(set(CAPTION_TEMPLATE_CATALOGS), locales)
        self.assertEqual(
            sum(len(row.split("|")) for row in CAPTION_TEMPLATE_ROWS.values()),
            114,
        )
        self.assertTrue(set(CAPTION_TEMPLATE_KEYS) <= set(COMPLETE_KEYS))
        i18n_tree = ast.parse(
            Path("app/interface_i18n.py").read_text(encoding="utf-8")
        )
        registration = next(
            node
            for node in i18n_tree.body
            if isinstance(node, ast.For)
            and ast.unparse(node.iter) == "CAPTION_TEMPLATE_CATALOGS.items()"
        )
        registration_source = ast.unparse(registration)
        self.assertIn(
            "ADDITIONAL_SETTINGS_CATALOGS[_language]", registration_source
        )
        self.assertIn(
            "_target_catalog.setdefault(_key, _value)", registration_source
        )
        self.assertNotIn(".update(", registration_source)
        formatter = Formatter()

        translations_by_source = {
            source: [] for source in CAPTION_TEMPLATE_KEYS
        }
        for locale, entries in CAPTION_TEMPLATE_CATALOGS.items():
            self.assertEqual(tuple(entries), CAPTION_TEMPLATE_KEYS)
            for source, value in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(value.strip())
                    self.assertNotIn(
                        value.casefold(),
                        {key.casefold() for key in CAPTION_TEMPLATE_KEYS},
                    )
                    self.assertFalse(
                        value.startswith((f"[{locale}]", f"{locale}:"))
                    )
                    self.assertEqual(
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(source)
                            if field
                        ),
                        Counter(
                            field
                            for _, field, _, _ in formatter.parse(value)
                            if field
                        ),
                    )
                    self.assertEqual(catalog(locale)[source], value)
                    self.assertEqual(translate(locale, source), value)
                    translations_by_source[source].append(value)
                    if source == "{score}/100 give score":
                        self.assertIn("/100", value)
                    literal_text = "".join(
                        literal
                        for literal, _field, _spec, _conversion in formatter.parse(
                            value
                        )
                    )
                    if locale in NON_LATIN_SCRIPTS:
                        self.assertRegex(value, NON_LATIN_SCRIPTS[locale])
                        self.assertNotRegex(literal_text, r"[A-Za-z]")
                    else:
                        self.assertRegex(literal_text, r"[A-Za-zÀ-ž]")
        for translations in translations_by_source.values():
            self.assertEqual(len(translations), len(set(translations)))
        for source in CAPTION_TEMPLATE_KEYS:
            self.assertEqual(translate("en", source), source)
        self.assertEqual(dict(SETTINGS_LANGUAGE_OPTIONS)["my"], "Burmese")
        for source, value in CAPTION_TEMPLATE_CATALOGS["my"].items():
            self.assertRegex(value, NON_LATIN_SCRIPTS["my"])

    @unittest.skipUnless(
        shutil.which("node"), "Node.js is required for compiled template checks"
    )
    def test_compiled_templates_keep_original_values_for_every_locale(self):
        bindings = dict(zip(CAPTION_TEMPLATE_KEYS, SLOTS, strict=True))
        value_fixture = rx.Var(_js_expr="valueFixture", _var_type=str).to(str)
        raw_expressions = {
            source: str(ui_template(source, slot, value_fixture))
            for source, slot in bindings.items()
        }
        self.assertTrue(
            all(
                str(AuthState.interface_text) in expression
                for expression in raw_expressions.values()
            )
        )
        expressions = {
            source: expression.replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for source, expression in raw_expressions.items()
        }
        values = {
            CAPTION_TEMPLATE_KEYS[0]: [
                0,
                12,
                "Admin note: {note}; {score}/100 give score; {count} helped <img src=\"x\"> $& 'quoted'",
            ],
            CAPTION_TEMPLATE_KEYS[1]: [
                0,
                83,
                '77 give score {score}/100 <b>$& "raw"</b>',
            ],
            CAPTION_TEMPLATE_KEYS[2]: [
                0,
                9,
                "4 helped {count} Admin note: {note} <i>$&</i>",
            ],
        }
        locales = [*sorted(CAPTION_TEMPLATE_CATALOGS), "en"]
        payload = {
            "expressions": expressions,
            "sources": CAPTION_TEMPLATE_KEYS,
            "slots": bindings,
            "values": values,
            "locales": locales,
            "catalogs": {locale: catalog(locale) for locale in locales},
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
let interfaceTextFixture = {};
let valueFixture = '';
const output = {};
for (const locale of p.locales) {
  interfaceTextFixture = p.catalogs[locale];
  output[locale] = {};
  for (const source of p.sources) {
    output[locale][source] = p.values[source].map(value => {
      valueFixture = value;
      return eval(p.expressions[source]);
    });
  }
}
process.stdout.write(JSON.stringify(output));
"""
        result = subprocess.run(
            [shutil.which("node") or "node", "-e", script],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        for locale in locales:
            for source, fixtures in values.items():
                template = source if locale == "en" else catalog(locale)[source]
                expected = [
                    str(value).join(template.split(f"{{{bindings[source]}}}"))
                    for value in fixtures
                ]
                self.assertEqual(
                    actual[locale][source], expected, (locale, source)
                )

    def test_exact_component_bindings_guards_styles_and_rendering(self):
        safety = function_node("app/components/admin_panel.py", "safety_row")
        pending = function_node(
            "app/components/profile_tabs.py", "pending_application_card"
        )
        expected = {
            "Admin note: {note}": ("note", "row", "admin_note"),
            "{score}/100 give score": ("score", "app", "helper_score"),
            "{count} helped": ("count", "app", "helper_helped"),
        }
        found: dict[str, tuple[str, str, str]] = {}
        template_calls: dict[str, ast.Call] = {}
        seen: Counter[str] = Counter()
        parents: dict[ast.AST, ast.AST] = {}
        for function in (safety, pending):
            for parent in ast.walk(function):
                for child in ast.iter_child_nodes(parent):
                    parents[child] = parent
            for call in ast.walk(function):
                if (
                    not isinstance(call, ast.Call)
                    or ast.unparse(call.func) != "ui_template"
                ):
                    continue
                if (
                    not call.args
                    or not isinstance(call.args[0], ast.Constant)
                    or not isinstance(call.args[0].value, str)
                    or call.args[0].value not in expected
                ):
                    continue
                source = call.args[0].value
                slot, root, key = expected[source]
                self.assertEqual(ast.literal_eval(call.args[1]), slot)
                self.assertTrue(value_access(call.args[2], root, key))
                seen[source] += 1
                found[source] = (slot, root, key)
                template_calls[source] = call
        self.assertEqual(found, expected)
        self.assertEqual(seen, Counter({source: 1 for source in expected}))

        note_call = template_calls[CAPTION_TEMPLATE_KEYS[0]]
        self.assertTrue(
            any(
                isinstance(node, ast.Call)
                and ast.unparse(node.func) == "rx.cond"
                and node.args
                and value_access(node.args[0], "row", "admin_note")
                for node in ast.walk(safety)
            )
        )
        self.assertEqual(
            ast.literal_eval(
                next(
                    k.value
                    for k in parents[note_call].keywords
                    if k.arg == "class_name"
                )
            ),
            "mt-1.5 text-[11px] font-semibold text-[#e08b12] max-w-[24rem] whitespace-normal",
        )
        expected_caption_classes = {
            CAPTION_TEMPLATE_KEYS[
                1
            ]: "w-fit flex items-center gap-1.5 rounded-full bg-[#fff7e8] px-2.5 py-0.5 text-[11px] font-semibold text-[#e08b12]",
            CAPTION_TEMPLATE_KEYS[
                2
            ]: "w-fit flex items-center gap-1.5 rounded-full bg-[#fff7e8] px-2.5 py-0.5 text-[11px] font-semibold text-[#b86e08]",
        }
        for source, class_name in expected_caption_classes.items():
            self.assertEqual(
                ast.literal_eval(
                    next(
                        keyword.value
                        for keyword in parents[template_calls[source]].keywords
                        if keyword.arg == "class_name"
                    )
                ),
                class_name,
            )
        self.assertTrue(
            any(
                isinstance(node, ast.Call)
                and ast.unparse(node.func) == "rx.cond"
                and node.args
                and value_access(node.args[0], "app", "pitch")
                for node in ast.walk(pending)
            )
        )
        self.assertEqual(
            {
                field.slice.value
                for function in (safety, pending)
                for field in ast.walk(function)
                if isinstance(field, ast.Subscript)
                and isinstance(field.value, ast.Name)
                and field.value.id == "app"
                and isinstance(field.slice, ast.Constant)
                and isinstance(field.slice.value, str)
            }
            >= {
                "helper_name",
                "helper_avatar",
                "helper_avatar_seed",
                "helper_flag",
                "helper_nationality",
                "helper_score",
                "helper_helped",
                "id",
                "key",
                "pitch",
                "post_title",
                "applied",
            },
            True,
        )
        calls = [
            node for node in ast.walk(pending) if isinstance(node, ast.Call)
        ]
        action_names = {
            node.func.attr
            for node in calls
            if isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "ProfileState"
        }
        self.assertTrue(
            {"confirm_application", "deny_application"} <= action_names
        )
        for function, icons in (
            (safety, {"star"}),
            (pending, {"hand-helping", "gift"}),
        ):
            icon_names = {
                ast.literal_eval(call.args[0])
                for call in ast.walk(function)
                if isinstance(call, ast.Call)
                and ast.unparse(call.func) == "rx.icon"
                and call.args
                and isinstance(call.args[0], ast.Constant)
            }
            self.assertTrue(icons <= icon_names)

        rendered = (
            safety_row(
                ObjectVar(_js_expr="rowFixture", _var_type=dict[str, str])
            ),
            pending_application_card(
                ObjectVar(
                    _js_expr="applicationFixture", _var_type=dict[str, str]
                )
            ),
        )
        for component in rendered:
            self.assertIsInstance(component, rx.Component)
            self.assertTrue(component.render())


if __name__ == "__main__":
    unittest.main()
