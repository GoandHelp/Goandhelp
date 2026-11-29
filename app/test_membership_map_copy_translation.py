import ast
import json
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx

from app.components import member_map, paywall
from app.interface_catalog_membership_map_copy import (
    MEMBERSHIP_MAP_COPY_CATALOGS,
    MEMBERSHIP_MAP_COPY_KEYS,
    MEMBERSHIP_MAP_COPY_ROWS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.auth_state import AuthState


class MembershipMapCopyTranslationTests(unittest.TestCase):
    def test_literal_catalog_coverage_and_copy_integrity(self):
        locales = {code for code, _ in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertEqual(len(MEMBERSHIP_MAP_COPY_KEYS), 16)
        self.assertEqual(len(set(MEMBERSHIP_MAP_COPY_KEYS)), 16)
        self.assertEqual(set(MEMBERSHIP_MAP_COPY_ROWS), locales)
        self.assertEqual(len(locales), 38)
        self.assertEqual(
            sum(
                len(row.split("|")) for row in MEMBERSHIP_MAP_COPY_ROWS.values()
            ),
            608,
        )
        self.assertEqual(set(MEMBERSHIP_MAP_COPY_CATALOGS), locales)
        self.assertTrue(set(MEMBERSHIP_MAP_COPY_KEYS) <= set(COMPLETE_KEYS))
        for locale, entries in MEMBERSHIP_MAP_COPY_CATALOGS.items():
            with self.subTest(locale=locale):
                self.assertEqual(tuple(entries), MEMBERSHIP_MAP_COPY_KEYS)
                self.assertEqual(len(set(entries.values())), 16)
                self.assertEqual(
                    catalog(locale), {**catalog(locale), **entries}
                )
                for source, value in entries.items():
                    self.assertTrue(value.strip())
                    self.assertNotEqual(value.casefold(), source.casefold())
                    self.assertEqual(translate(locale, source), value)
                    self.assertEqual(
                        Counter(
                            name
                            for _, name, _, _ in Formatter().parse(source)
                            if name
                        ),
                        Counter(
                            name
                            for _, name, _, _ in Formatter().parse(value)
                            if name
                        ),
                    )
                self.assertIn("10", entries[MEMBERSHIP_MAP_COPY_KEYS[9]])
                self.assertIn("1", entries[MEMBERSHIP_MAP_COPY_KEYS[9]])
                self.assertIn("2", entries[MEMBERSHIP_MAP_COPY_KEYS[10]])
                self.assertIn("1", entries[MEMBERSHIP_MAP_COPY_KEYS[10]])
                self.assertIn("Stripe", entries[MEMBERSHIP_MAP_COPY_KEYS[7]])
                self.assertIn(
                    "Go and Help", entries[MEMBERSHIP_MAP_COPY_KEYS[11]]
                )
        for source in MEMBERSHIP_MAP_COPY_KEYS:
            self.assertEqual(translate("en", source), source)
        self.assertIn(
            "año",
            MEMBERSHIP_MAP_COPY_CATALOGS["es"][MEMBERSHIP_MAP_COPY_KEYS[9]],
        )
        self.assertIn(
            "mes",
            MEMBERSHIP_MAP_COPY_CATALOGS["es"][MEMBERSHIP_MAP_COPY_KEYS[10]],
        )

    def test_compiled_reactive_lookup_for_all_locales(self):
        source_fixture = rx.Var(_js_expr="messageFixture", _var_type=str).to(
            str
        )
        expression = str(ui(source_fixture)).replace(
            str(AuthState.interface_text), "interfaceTextFixture"
        )
        locales = [*sorted(MEMBERSHIP_MAP_COPY_CATALOGS), "en"]
        catalogs = {locale: catalog(locale) for locale in locales}
        payload = {
            "expression": expression,
            "locales": locales,
            "catalogs": catalogs,
            "sources": MEMBERSHIP_MAP_COPY_KEYS,
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
let interfaceTextFixture = {};
let messageFixture = '';
const output = {};
for (const locale of p.locales) {
  interfaceTextFixture = p.catalogs[locale];
  output[locale] = p.sources.map((source) => {
    messageFixture = source;
    return eval(p.expression);
  });
}
process.stdout.write(JSON.stringify(output));
"""
        result = subprocess.run(
            ["node", "-e", script],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        for locale in locales:
            with self.subTest(locale=locale):
                self.assertEqual(
                    output[locale],
                    [
                        translate(locale, source)
                        for source in MEMBERSHIP_MAP_COPY_KEYS
                    ],
                )

    def test_map_and_membership_components_preserve_behavior(self):
        map_source = Path("app/components/member_map.py").read_text()
        map_tree = ast.parse(map_source)
        functions = {
            node.name: node
            for node in ast.walk(map_tree)
            if isinstance(node, ast.FunctionDef)
        }
        expected_map_lookups = {
            "member_brand_lockup": Counter(
                {"Go and Help — back to the map": 2}
            ),
            "member_control_stack": Counter({"Map tools": 1}),
            "member_group_sheet": Counter(
                {
                    "Close this poster's requests": 2,
                    "Help requests from one poster": 1,
                }
            ),
            "tour_map_controls": Counter({"Go give, or Get help": 1}),
        }
        for function_name, expected in expected_map_lookups.items():
            node = functions[function_name]
            found = Counter(
                call.args[0].value
                for call in ast.walk(node)
                if isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == "ui"
                and call.args
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
                and call.args[0].value in MEMBERSHIP_MAP_COPY_KEYS
            )
            self.assertEqual(found, expected)

        paywall_source = Path("app/components/paywall.py").read_text()
        paywall_tree = ast.parse(paywall_source)
        required_paywall_sources = {
            "Upgrade",
            "Open the premium membership panel",
            "Dismiss this membership notice",
            "Membership notices",
            "Your premium membership is active.",
            "See Premium Membership",
            "Manage or cancel",
            "Manage or cancel your membership in Stripe",
            "Free member",
            "Up to 10 open requests · visible 1 year",
            "Up to 2 open requests · visible 1 month",
        }
        bound_paywall_sources = {
            call.args[0].value
            for call in ast.walk(paywall_tree)
            if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Name)
            and call.func.id == "ui"
            and call.args
            and isinstance(call.args[0], ast.Constant)
            and isinstance(call.args[0].value, str)
        }
        self.assertTrue(required_paywall_sources <= bound_paywall_sources)
        self.assertTrue(required_paywall_sources <= set(COMPLETE_KEYS))
        self.assertIn("on_click=ProfileState.return_to_map", map_source)
        self.assertIn("on_click=DiscoveryState.close_poster_group", map_source)
        self.assertIn(
            'on_click=lambda: DiscoveryState.select_post_from_group(post["id"])',
            map_source,
        )
        for raw_member_field in (
            'post["title"]',
            'post["reward_label"]',
            'post["category_label"]',
            'post["id"]',
        ):
            self.assertIn(raw_member_field, map_source)
        for preserved_class in (
            "gah-brand-home pointer-events-auto",
            "gah-map-utility isolate pointer-events-auto",
            "gah-screen-scroll pointer-events-auto",
            "gah-segment-group fixed left-4 top-24",
        ):
            self.assertIn(preserved_class, map_source)

        components = (
            member_map.member_brand_lockup(),
            member_map.member_control_stack(),
            member_map.member_group_sheet(),
            member_map.tour_map_controls(),
            paywall.membership_status_card(),
            paywall.membership_notices_panel(),
            paywall.paywall_modal(),
        )
        for component in components:
            self.assertIsInstance(component, rx.Component)
            self.assertTrue(component.render())


if __name__ == "__main__":
    unittest.main()
