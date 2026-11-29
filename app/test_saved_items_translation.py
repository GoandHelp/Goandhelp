import reflex as rx

import ast
import copy
import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter
from types import SimpleNamespace

from app.interface_catalog_saved_items import (
    SAVED_ITEMS_KEYS,
    SAVED_ITEMS_ROWS,
    SAVED_ITEMS_CATALOGS,
    SAVED_ITEMS_EXTRA_KEYS,
    SAVED_ITEMS_EXTRA_ROWS,
    SAVED_ITEMS_EXTRA_CATALOGS,
)
from app.interface_i18n import (
    ADDITIONAL_SETTINGS_CATALOGS,
    CATALOGS,
    COMPLETE_KEYS,
    catalog,
    translate,
    ui,
    ui_template,
)
from app.interface_catalog_remaining_ui_actions import (
    REMAINING_ACTIONS_CATALOGS,
)
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.scripts.audit_interface_copy import audit_paths
from app.states.auth_state import AuthState

EXPECTED_KEYS = (
    "Saved search alerts",
    "Private note",
    "Only you can see this note. Jot down what to ask, or why you saved this request.",
    "Bookmarked help requests",
    "Open on map",
    "e.g. Ask if tools are provided, offer Saturday morning.",
    "255 characters max",
    "Alerts on",
    "Filters saved with this search",
    "Run this saved search on the map",
    "Enable or disable alerts for this saved search",
    "Delete this saved search",
    "Saving...",
    "Save note",
    "Save your private note for this help request",
    "Open this bookmarked help request on the map",
    "Remove this request from your bookmarked help requests",
    "No saved search alerts yet.",
    "No bookmarked help requests yet.",
    "Saved {date}",
)
EXPECTED_EXTRA_KEYS = (
    "Paused",
    "Turn on",
    "Turn off",
    "Delete",
    "Remove",
    "Get notified with matching help requests",
    "Help requests you bookmarked in map or list view.",
)


def slots(value: str) -> Counter[str]:
    return Counter(name for _, name, _, _ in Formatter().parse(value) if name)


def fixture_expression(value: rx.Var[str]) -> str:
    return str(value).replace(
        str(AuthState.interface_text), "interfaceTextFixture"
    )


class SavedItemsTranslationTests(unittest.TestCase):
    def test_literal_coverage_shape_native_phrases_and_slots(self):
        offered = {code for code, _ in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertEqual(len(offered), 38)
        self.assertEqual(SAVED_ITEMS_KEYS, EXPECTED_KEYS)
        self.assertEqual(SAVED_ITEMS_EXTRA_KEYS, EXPECTED_EXTRA_KEYS)
        self.assertEqual(set(SAVED_ITEMS_ROWS), offered)
        self.assertEqual(set(SAVED_ITEMS_CATALOGS), offered)
        self.assertEqual(set(SAVED_ITEMS_EXTRA_ROWS), {"ru", "ur"})
        self.assertEqual(set(SAVED_ITEMS_EXTRA_CATALOGS), {"ru", "ur"})
        tree = ast.parse(
            Path("app/interface_catalog_saved_items.py").read_text()
        )
        definitions = {
            node.target.id: node.value
            for node in tree.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
        }
        for symbol, expected in (
            ("SAVED_ITEMS_KEYS", EXPECTED_KEYS),
            ("SAVED_ITEMS_EXTRA_KEYS", EXPECTED_EXTRA_KEYS),
            ("SAVED_ITEMS_ROWS", SAVED_ITEMS_ROWS),
            ("SAVED_ITEMS_EXTRA_ROWS", SAVED_ITEMS_EXTRA_ROWS),
        ):
            self.assertEqual(ast.literal_eval(definitions[symbol]), expected)
        for symbol in ("SAVED_ITEMS_ROWS", "SAVED_ITEMS_EXTRA_ROWS"):
            self.assertIsInstance(definitions[symbol], ast.Dict)
            self.assertTrue(
                all(
                    isinstance(value, ast.Constant)
                    and isinstance(value.value, str)
                    for value in definitions[symbol].values
                )
            )
        imports = {
            node.module
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        } | {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        self.assertEqual(
            imports, {"reflex", "collections", "string", "app.models"}
        )
        for keys, rows, catalogs, total in (
            (SAVED_ITEMS_KEYS, SAVED_ITEMS_ROWS, SAVED_ITEMS_CATALOGS, 760),
            (
                SAVED_ITEMS_EXTRA_KEYS,
                SAVED_ITEMS_EXTRA_ROWS,
                SAVED_ITEMS_EXTRA_CATALOGS,
                14,
            ),
        ):
            self.assertEqual(
                sum(len(entries) for entries in catalogs.values()), total
            )
            for locale, entries in catalogs.items():
                self.assertEqual(tuple(entries), keys)
                self.assertEqual(len(rows[locale].split("|")), len(keys))
                self.assertEqual(
                    entries,
                    dict(zip(keys, rows[locale].split("|"), strict=True)),
                )
                for source, value in entries.items():
                    with self.subTest(locale=locale, source=source):
                        self.assertTrue(value.strip())
                        self.assertNotEqual(value.casefold(), source.casefold())
                        self.assertFalse(value.startswith(f"{locale}:"))
                        self.assertEqual(slots(value), slots(source))
                        self.assertEqual(
                            re.findall(r"\d+", value),
                            re.findall(r"\d+", source),
                        )
                        if source == "Saved {date}":
                            self.assertEqual(value.count("{date}"), 1)
                        if source == "255 characters max":
                            self.assertIn("255", value)

    def test_runtime_registration_identity_direction_and_merge_preservation(
        self,
    ):
        offered = {code for code, _ in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertTrue(
            set(EXPECTED_KEYS + EXPECTED_EXTRA_KEYS) <= set(COMPLETE_KEYS)
        )
        for locale in offered:
            target = (
                ADDITIONAL_SETTINGS_CATALOGS[locale]
                if locale in {"ru", "ur"}
                else CATALOGS[locale]
            )
            for source in EXPECTED_KEYS:
                self.assertEqual(
                    target[source], SAVED_ITEMS_CATALOGS[locale][source]
                )
                self.assertEqual(catalog(locale)[source], target[source])
                self.assertEqual(translate(locale, source), target[source])
            for source in EXPECTED_EXTRA_KEYS:
                self.assertIn(source, target)
                self.assertTrue(target[source].strip())
                if locale in {"ru", "ur"}:
                    self.assertEqual(
                        target[source],
                        SAVED_ITEMS_EXTRA_CATALOGS[locale][source],
                    )
            if locale not in {"ru", "ur"}:
                self.assertEqual(
                    translate(locale, "Turn off"),
                    REMAINING_ACTIONS_CATALOGS[locale]["Turn off"],
                )
        for source in EXPECTED_KEYS + EXPECTED_EXTRA_KEYS:
            self.assertEqual(translate("en", source), source)
        for locale, source, value in (
            ("fr", "Turn on", "Activer"),
            ("es", "Turn on", "Activar"),
            ("de", "Turn on", "Aktivieren"),
            ("fr", "Continue", "Continuer"),
            ("ru", "Continue", "Продолжить"),
            ("ur", "Continue", "جاری رکھیں"),
        ):
            self.assertEqual(translate(locale, source), value)
        tree = ast.parse(Path("app/interface_i18n.py").read_text())
        merge = next(
            node
            for node in tree.body
            if isinstance(node, ast.For)
            and isinstance(node.iter, ast.Tuple)
            and [ast.unparse(item) for item in node.iter.elts]
            == ["SAVED_ITEMS_CATALOGS", "SAVED_ITEMS_EXTRA_CATALOGS"]
        )
        self.assertIn(
            "_target_catalog.setdefault(_key, _value)", ast.unparse(merge)
        )
        baseline = {
            "CATALOGS": copy.deepcopy(CATALOGS),
            "ADDITIONAL_SETTINGS_CATALOGS": copy.deepcopy(
                ADDITIONAL_SETTINGS_CATALOGS
            ),
        }
        for locale in offered:
            target = (
                baseline["ADDITIONAL_SETTINGS_CATALOGS"][locale]
                if locale in {"ru", "ur"}
                else baseline["CATALOGS"][locale]
            )
            for source in EXPECTED_KEYS:
                target.pop(source)
            if locale in {"ru", "ur"}:
                for source in EXPECTED_EXTRA_KEYS:
                    target.pop(source)
        before = copy.deepcopy(baseline)
        namespace = {
            **baseline,
            "SAVED_ITEMS_CATALOGS": SAVED_ITEMS_CATALOGS,
            "SAVED_ITEMS_EXTRA_CATALOGS": SAVED_ITEMS_EXTRA_CATALOGS,
        }
        program = compile(
            ast.Module(body=[merge], type_ignores=[]),
            "saved-item-merge",
            "exec",
        )
        exec(program, namespace)
        for group in before:
            for locale, entries in before[group].items():
                for source, value in entries.items():
                    self.assertEqual(
                        namespace[group][locale][source],
                        value,
                        (locale, source),
                    )
        for locale in ("fr", "ru", "ur"):
            group = (
                "ADDITIONAL_SETTINGS_CATALOGS"
                if locale in {"ru", "ur"}
                else "CATALOGS"
            )
            for source in EXPECTED_KEYS + EXPECTED_EXTRA_KEYS:
                namespace[group][locale][source] = "existing native variant"
        protected = copy.deepcopy({group: namespace[group] for group in before})
        exec(program, namespace)
        for group in protected:
            self.assertEqual(namespace[group], protected[group])
        auth_tree = ast.parse(Path("app/states/auth_state.py").read_text())
        direction = next(
            node
            for node in ast.walk(auth_tree)
            if isinstance(node, ast.FunctionDef)
            and node.name == "interface_direction"
        )
        expression = compile(
            ast.Expression(body=direction.body[0].value), "direction", "eval"
        )
        for locale, _ in SETTINGS_LANGUAGE_OPTIONS:
            self.assertEqual(
                eval(
                    expression,
                    {"self": SimpleNamespace(preferred_language=locale)},
                ),
                "rtl" if locale in {"ar", "he", "fa", "ur"} else "ltr",
            )

    def test_compiled_reactive_lookup_and_literal_date_across_all_locales(self):
        node = shutil.which("node")
        self.assertIsNotNone(
            node, "Node is required for compiled-expression validation"
        )
        date = "31–12–2026 {date} $& 東京"
        expressions = {
            "label": fixture_expression(ui("Private note")),
            "lookup": fixture_expression(
                ui(rx.Var(_js_expr="sourceFixture", _var_type=str).to(str))
            ),
            "date": fixture_expression(
                ui_template(
                    "Saved {date}",
                    "date",
                    rx.Var(_js_expr="dateFixture", _var_type=str).to(str),
                )
            ),
        }
        self.assertTrue(
            all(
                "interfaceTextFixture" in value
                for value in expressions.values()
            )
        )
        self.assertIn('.split("{date}").join(dateFixture)', expressions["date"])
        fixtures = []
        for locale, _ in SETTINGS_LANGUAGE_OPTIONS:
            native = (
                {key: key for key in EXPECTED_KEYS + EXPECTED_EXTRA_KEYS}
                if locale == "en"
                else {
                    key: catalog(locale)[key]
                    for key in EXPECTED_KEYS + EXPECTED_EXTRA_KEYS
                }
            )
            fixtures.append({"locale": locale, "catalog": native})
        script = """
const fs = require('fs');
const isTrue = Boolean;
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
const dateFixture = payload.date;
const results = payload.fixtures.map(fixture => {
  let interfaceTextFixture = fixture.catalog;
  const values = payload.keys.map(sourceFixture => eval(payload.expressions.lookup));
  const label = eval(payload.expressions.label);
  const date = eval(payload.expressions.date);
  return {locale: fixture.locale, values, label, date};
});
process.stdout.write(JSON.stringify(results));
"""
        result = subprocess.run(
            [node, "-e", script],
            input=json.dumps(
                {
                    "expressions": expressions,
                    "date": date,
                    "fixtures": fixtures,
                    "keys": EXPECTED_KEYS + EXPECTED_EXTRA_KEYS,
                },
                ensure_ascii=False,
            ),
            text=True,
            capture_output=True,
            timeout=45,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        outputs = json.loads(result.stdout)
        self.assertEqual(len(outputs), 39)
        for output, fixture in zip(outputs, fixtures, strict=True):
            native = fixture["catalog"]
            self.assertEqual(
                output["values"],
                [native[key] for key in EXPECTED_KEYS + EXPECTED_EXTRA_KEYS],
            )
            self.assertEqual(output["label"], native["Private note"])
            self.assertEqual(
                output["date"], native["Saved {date}"].replace("{date}", date)
            )
            self.assertEqual(output["date"].count("{date}"), 1)
            self.assertIn("$&", output["date"])
            self.assertIn("東京", output["date"])

    def test_unchanged_component_contracts_render_and_bounded_audit(self):
        path = Path("app/components/saved_items.py")
        tree = ast.parse(path.read_text())
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        lookups = [
            node
            for node in calls
            if isinstance(node.func, ast.Name)
            and node.func.id in {"ui", "ui_template"}
        ]
        self.assertTrue(
            all(isinstance(node.args[0], ast.Constant) for node in lookups)
        )
        sources = {node.args[0].value for node in lookups}
        self.assertTrue(set(EXPECTED_KEYS + EXPECTED_EXTRA_KEYS) <= sources)
        templates = [node for node in lookups if node.func.id == "ui_template"]
        self.assertEqual(len(templates), 2)
        self.assertEqual(
            {ast.unparse(node) for node in templates},
            {
                "ui_template('Saved {date}', 'date', alert['created'])",
                "ui_template('Saved {date}', 'date', request['saved'])",
            },
        )
        textarea = next(
            node for node in calls if ast.unparse(node.func) == "rx.el.textarea"
        )
        props = {
            keyword.arg: ast.unparse(keyword.value)
            for keyword in textarea.keywords
        }
        for key, expected in {
            "default_value": "request['note']",
            "name": "'note'",
            "rows": "'2'",
            "max_length": "'255'",
            "id": "f\"saved-note-{request['id']}\"",
            "key": "f\"saved-note-{request['id']}-{request['note']}\"",
            "aria_describedby": "f\"saved-note-help-{request['id']}\"",
            "placeholder": "ui('e.g. Ask if tools are provided, offer Saturday morning.')",
        }.items():
            self.assertEqual(props[key], expected)
        self.assertNotIn("on_change", props)
        callbacks = {
            ast.unparse(keyword.value)
            for node in calls
            for keyword in node.keywords
            if keyword.arg in {"on_click", "on_submit"}
        }
        self.assertEqual(
            callbacks,
            {
                "lambda: SavedSearchState.apply_alert(alert['id'])",
                "lambda: SavedSearchState.toggle_alert(alert['id'])",
                "lambda: SavedSearchState.delete_alert(alert['id'])",
                "lambda form_data: BookmarkState.save_note(request['id'], form_data)",
                "rx.noop().stop_propagation",
                "lambda: BookmarkState.open_on_map(request['id'])",
                "lambda: BookmarkState.toggle_bookmark(request['id'])",
            },
        )
        disabled = {
            ast.unparse(keyword.value)
            for node in calls
            for keyword in node.keywords
            if keyword.arg == "disabled"
        }
        self.assertEqual(
            disabled,
            {
                "SavedSearchState.busy_id == alert['id']",
                "BookmarkState.note_busy_id == request['id']",
                "BookmarkState.busy_id == request['id']",
            },
        )
        pressed = [
            ast.unparse(keyword.value)
            for node in calls
            for keyword in node.keywords
            if keyword.arg == "aria_pressed"
        ]
        self.assertEqual(
            pressed, ["rx.cond(alert['is_enabled'], 'true', 'false')"]
        )
        functions = {
            node.name: ast.unparse(node)
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
        }
        self.assertIn("message,", functions["_notice"])
        self.assertNotIn("ui(", functions["_notice"])
        self.assertNotIn("ui(", functions["alert_chip"])
        self.assertNotIn("ui(", functions["saved_request_summary"])
        self.assertIn("alert['summary']", functions["alert_card"])
        self.assertIn(
            "rx.foreach(alert['chips'], alert_chip)", functions["alert_card"]
        )
        for section, expected in (
            (
                "saved_searches_section",
                "SavedSearchState.is_loading & ~SavedSearchState.has_loaded",
            ),
            (
                "saved_requests_section",
                "BookmarkState.is_loading & ~BookmarkState.has_loaded",
            ),
        ):
            self.assertIn(expected, functions[section])
        findings = audit_paths([path])
        self.assertEqual(
            [item for item in findings if item["source"] in EXPECTED_KEYS], []
        )
        for source in EXPECTED_KEYS:
            self.assertTrue(
                all(
                    source in catalog(locale)
                    for locale, _ in SETTINGS_LANGUAGE_OPTIONS
                    if locale != "en"
                )
            )
        from app.components.saved_items import (
            saved_searches_section,
            saved_requests_section,
        )

        for component in (saved_searches_section(), saved_requests_section()):
            self.assertTrue(component.render())


if __name__ == "__main__":
    unittest.main()
