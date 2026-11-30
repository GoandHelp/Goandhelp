import ast
import json
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx
from reflex.vars.object import ObjectVar

from app.components import profile_metrics
from app.interface_catalog_profile_metrics import (
    PROFILE_METRICS_CATALOGS,
    PROFILE_METRICS_EXTRA_CATALOGS,
    PROFILE_METRICS_EXTRA_KEYS,
    PROFILE_METRICS_KEYS,
)
from app.interface_i18n import (
    COMPLETE_KEYS,
    catalog,
    translate,
    ui,
    ui_template,
    ui_template_multi,
)
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.states.auth_state import AuthState
from app.states.profile_metrics_state import (
    ProfileMetricsState,
    RankRow,
    RequestViewRow,
)


class ProfileMetricsTranslationTests(unittest.TestCase):
    def test_catalogs_cover_all_metrics_sources_and_preserve_slots_and_statuses(
        self,
    ):
        locales = {
            code for code, _ in SETTINGS_LANGUAGE_OPTIONS if code != "en"
        }
        self.assertEqual(len(PROFILE_METRICS_KEYS), 47)
        self.assertEqual(len(set(PROFILE_METRICS_KEYS)), 47)
        self.assertEqual(set(PROFILE_METRICS_CATALOGS), locales)
        self.assertEqual(set(PROFILE_METRICS_EXTRA_CATALOGS), {"ru", "ur"})
        self.assertEqual(
            sum(len(entries) for entries in PROFILE_METRICS_CATALOGS.values()),
            47 * 38,
        )
        self.assertEqual(
            sum(
                len(entries)
                for entries in PROFILE_METRICS_EXTRA_CATALOGS.values()
            ),
            8,
        )
        self.assertTrue(
            set(PROFILE_METRICS_KEYS) | set(PROFILE_METRICS_EXTRA_KEYS)
            <= set(COMPLETE_KEYS)
        )
        template_sources = {
            "Within {radius} km",
            "{radius} km radius",
            "Average age of {count} helpers",
            "Average age of {count} helpees",
            "Most common of {sample} helpers who shared one — {count} members.",
            "Most common of {sample} helpees who shared one — {count} members.",
        }
        for locale, entries in PROFILE_METRICS_CATALOGS.items():
            with self.subTest(locale=locale):
                self.assertEqual(tuple(entries), PROFILE_METRICS_KEYS)
                self.assertTrue(
                    all(value.strip() for value in entries.values())
                )
                for source, value in entries.items():
                    self.assertNotEqual(value.casefold(), source.casefold())
                    slots = lambda text: Counter(
                        name
                        for _, name, _, _ in Formatter().parse(text)
                        if name
                    )
                    self.assertEqual(slots(source), slots(value))
                self.assertEqual(
                    {key: catalog(locale)[key] for key in entries}, entries
                )
                self.assertEqual(
                    entries["Metrics information"],
                    entries["Metrics Information"],
                )
                for source in template_sources:
                    self.assertEqual(
                        Counter(
                            name
                            for _, name, _, _ in Formatter().parse(source)
                            if name
                        ),
                        Counter(
                            name
                            for _, name, _, _ in Formatter().parse(
                                entries[source]
                            )
                            if name
                        ),
                    )
        for locale, entries in PROFILE_METRICS_EXTRA_CATALOGS.items():
            self.assertEqual(set(entries), set(PROFILE_METRICS_EXTRA_KEYS))
            for source, value in entries.items():
                self.assertEqual(translate(locale, source), value)
        for source in (*PROFILE_METRICS_KEYS, *PROFILE_METRICS_EXTRA_KEYS):
            self.assertEqual(translate("en", source), source)
        for source in PROFILE_METRICS_EXTRA_KEYS:
            for locale in locales - {"ru", "ur"}:
                self.assertIn(source, catalog(locale))
                self.assertEqual(
                    translate(locale, source), catalog(locale)[source]
                )

    def test_compiled_lookup_and_templates_follow_language_and_preserve_values(
        self,
    ):
        node = shutil.which("node")
        self.assertIsNotNone(
            node, "Node is required for compiled Var execution"
        )
        source_fixture = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
        radius = rx.Var(_js_expr="radiusFixture", _var_type=str).to(str)
        count = rx.Var(_js_expr="countFixture", _var_type=str).to(str)
        sample = rx.Var(_js_expr="sampleFixture", _var_type=str).to(str)
        lookup = str(ui(source_fixture)).replace(
            str(AuthState.interface_text), "interfaceTextFixture"
        )
        template_sources = (
            "Within {radius} km",
            "{radius} km radius",
            "Average age of {count} helpers",
            "Average age of {count} helpees",
            "Most common of {sample} helpers who shared one — {count} members.",
            "Most common of {sample} helpees who shared one — {count} members.",
        )
        expressions = [
            str(ui_template(template_sources[0], "radius", radius)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            ),
            str(ui_template(template_sources[1], "radius", radius)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            ),
            str(ui_template(template_sources[2], "count", count)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            ),
            str(ui_template(template_sources[3], "count", count)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            ),
            str(
                ui_template_multi(
                    template_sources[4], {"sample": sample, "count": count}
                )
            ).replace(str(AuthState.interface_text), "interfaceTextFixture"),
            str(
                ui_template_multi(
                    template_sources[5], {"sample": sample, "count": count}
                )
            ).replace(str(AuthState.interface_text), "interfaceTextFixture"),
        ]
        scope_expression = str(
            profile_metrics.localized_scope(
                ProfileMetricsState.has_location,
                ProfileMetricsState.competitor_radius_km,
            )
        ).replace(str(AuthState.interface_text), "interfaceTextFixture")
        for state_var, fixture in (
            (ProfileMetricsState.has_location, "hasLocationFixture"),
            (ProfileMetricsState.competitor_radius_km, "scopeRadiusFixture"),
        ):
            scope_expression = scope_expression.replace(str(state_var), fixture)
        age_expression = str(
            profile_metrics.age_note(
                ProfileMetricsState.helper_age_label,
                ProfileMetricsState.helper_age_sample,
                "No helper birthdays shared for this category yet.",
                "Average age of {count} helpers",
            )
        ).replace(str(AuthState.interface_text), "interfaceTextFixture")
        for state_var, fixture in (
            (ProfileMetricsState.helper_age_label, "ageLabelFixture"),
            (ProfileMetricsState.helper_age_sample, "ageSampleFixture"),
        ):
            age_expression = age_expression.replace(str(state_var), fixture)
        nationality_expression = str(
            profile_metrics.nationality_note(
                ProfileMetricsState.helper_nationality,
                ProfileMetricsState.helper_nationality_sample,
                ProfileMetricsState.helper_nationality_count,
                "No helper nationality recorded for this category yet.",
                "Most common of {sample} helpers who shared one — {count} members.",
            )
        ).replace(str(AuthState.interface_text), "interfaceTextFixture")
        for state_var, fixture in (
            (ProfileMetricsState.helper_nationality, "nationalityFixture"),
            (
                ProfileMetricsState.helper_nationality_sample,
                "nationalitySampleFixture",
            ),
            (
                ProfileMetricsState.helper_nationality_count,
                "nationalityCountFixture",
            ),
        ):
            nationality_expression = nationality_expression.replace(
                str(state_var), fixture
            )
        locales = [*sorted(PROFILE_METRICS_CATALOGS), "en"]
        payload = {
            "lookup": lookup,
            "expressions": expressions,
            "scope": scope_expression,
            "age": age_expression,
            "nationality": nationality_expression,
            "locales": locales,
            "catalogs": {locale: catalog(locale) for locale in locales},
            "sources": PROFILE_METRICS_KEYS,
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
const pyAnd = (a, b) => (isTrue(a) ? b() : a);
let interfaceTextFixture = {};
let sourceFixture = '';
const radiusFixture = '0';
const countFixture = '23';
const sampleFixture = '17';
let hasLocationFixture = false;
let scopeRadiusFixture = 0;
let ageLabelFixture = '';
let ageSampleFixture = 0;
let nationalityFixture = '';
let nationalitySampleFixture = 0;
let nationalityCountFixture = 0;
const output = {};
for (const locale of p.locales) {
  interfaceTextFixture = p.catalogs[locale];
  output[locale] = {
    lookups: p.sources.map((source) => { sourceFixture = source; return eval(p.lookup); }),
    templates: p.expressions.map((expression) => eval(expression)),
    scopes: [[false, 0], [true, 0], [true, 125]].map(([hasLocation, radius]) => {
      hasLocationFixture = hasLocation;
      scopeRadiusFixture = radius;
      return eval(p.scope);
    }),
    demographics: (() => {
      ageLabelFixture = '';
      ageSampleFixture = 3;
      const emptyAge = eval(p.age);
      ageLabelFixture = '61.4';
      const populatedAge = eval(p.age);
      nationalityFixture = '';
      nationalitySampleFixture = 5;
      nationalityCountFixture = 4;
      const emptyNationality = eval(p.nationality);
      nationalityFixture = 'Portugal';
      const populatedNationality = eval(p.nationality);
      return [emptyAge, populatedAge, emptyNationality, populatedNationality];
    })(),
  };
}
process.stdout.write(JSON.stringify(output));
"""
        result = subprocess.run(
            [node, "-e", script],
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
                    output[locale]["lookups"],
                    [translate(locale, key) for key in PROFILE_METRICS_KEYS],
                )
                values = {"radius": "0", "count": "23", "sample": "17"}
                expected = []
                for source in template_sources:
                    translated = translate(locale, source)
                    expected.append(
                        "".join(
                            literal + values.get(slot, "")
                            for literal, slot, _, _ in Formatter().parse(
                                translated
                            )
                        )
                    )
                self.assertEqual(output[locale]["templates"], expected)
                self.assertEqual(
                    output[locale]["scopes"],
                    [
                        translate(locale, "Worldwide"),
                        translate(locale, "Worldwide"),
                        "".join(
                            part + ({"radius": "125"}.get(slot, ""))
                            for part, slot, _, _ in Formatter().parse(
                                translate(locale, "Within {radius} km")
                            )
                        ),
                    ],
                )
                demographic_sources = (
                    "No helper birthdays shared for this category yet.",
                    "Average age of {count} helpers",
                    "No helper nationality recorded for this category yet.",
                    "Most common of {sample} helpers who shared one — {count} members.",
                )
                expected_demographics = []
                for source in demographic_sources:
                    translated = translate(locale, source)
                    substitutions = {
                        "count": "4"
                        if source.startswith("Most common of")
                        else "3",
                        "sample": "5",
                    }
                    expected_demographics.append(
                        "".join(
                            literal + substitutions.get(slot, "")
                            for literal, slot, _, _ in Formatter().parse(
                                translated
                            )
                        )
                    )
                self.assertEqual(
                    output[locale]["demographics"], expected_demographics
                )

    def test_presentation_wiring_preserves_private_and_member_data_contracts(
        self,
    ):
        source = Path("app/components/profile_metrics.py").read_text()
        tree = ast.parse(source)
        functions = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertTrue(
            {
                "views",
                "similar open requests",
                "Successful keywords",
                "Words used most often in requests that reached matched or completed status, or that had an offer accepted.",
                "Request category for metrics",
                "Metrics Information",
                "Metrics information",
                "These figures are here for one reason: to help your help requests get answered — the right category, the right words and the right moment.",
            }
            <= set(PROFILE_METRICS_KEYS)
        )
        for name in (
            "metrics_block_heading",
            "empty_note",
            "localized_scope",
            "scope_pill",
            "radius_slider",
            "ranked_row",
            "request_row",
            "stat_tile",
            "views_block",
            "searched_categories_block",
            "request_categories_block",
            "category_insights_block",
            "metrics_body",
            "metrics_disclosure_header",
            "metrics_section",
        ):
            self.assertIn(name, functions)
        component_sources = "\n".join(
            ast.get_source_segment(source, functions[name]) or ""
            for name in functions
        )
        for raw_contract in (
            'row["title"]',
            'row["label"]',
            'item["value"]',
            'row["width"]',
            'row["count"]',
            'row["views"]',
            'row["competitors"]',
            "ProfileMetricsState.keywords",
            "translate_label=False",
            "ProfileMetricsState.helper_nationality",
            "ProfileMetricsState.helpee_nationality",
            "ProfileMetricsState.has_location",
            "ProfileMetricsState.competitor_radius_km",
            "ProfileMetricsState.search_radius_km",
            "ProfileMetricsState.request_radius_km",
            "ProfileMetricsState.helper_age_label",
            "ProfileMetricsState.helpee_age_label",
            "ProfileMetricsState.helper_age_sample",
            "ProfileMetricsState.helpee_age_sample",
            "ProfileMetricsState.helper_nationality_sample",
            "ProfileMetricsState.helpee_nationality_sample",
            "ProfileMetricsState.helper_nationality_count",
            "ProfileMetricsState.helpee_nationality_count",
            'id="metrics-category"',
            'aria_controls="gah-my-metrics"',
            "on_mount=ProfileMetricsState.load_metrics",
            "MembershipState.is_premium",
            "MIN_RADIUS_KM",
            "MAX_RADIUS_KM",
            "on_change.throttle(200)",
            'style={"width": row["width"]}',
        ):
            self.assertIn(raw_contract, component_sources)
        self.assertIn('ui(row["status_label"])', component_sources)
        self.assertIn('row["title"]', component_sources)
        self.assertNotIn('ui(row["title"])', component_sources)
        radius_calls = [
            node
            for name in (
                "views_block",
                "searched_categories_block",
                "request_categories_block",
            )
            for node in ast.walk(functions[name])
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "radius_slider"
        ]
        self.assertEqual(
            {
                call.args[0].value
                for call in radius_calls
                if call.args and isinstance(call.args[0], ast.Constant)
            },
            {
                "metrics-competitor-radius",
                "metrics-search-radius",
                "metrics-request-radius",
            },
        )
        radius_label = next(
            node
            for node in ast.walk(functions["radius_slider"])
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "label"
        )
        self.assertIsInstance(radius_label.args[0], ast.Call)
        self.assertIsInstance(radius_label.args[0].func, ast.Name)
        self.assertEqual(radius_label.args[0].func.id, "ui")
        self.assertIsInstance(radius_label.args[0].args[0], ast.Name)
        self.assertEqual(radius_label.args[0].args[0].id, "label")
        helper_age_tile = next(
            node
            for node in ast.walk(functions["category_insights_block"])
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "stat_tile"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "hand-helping"
        )
        self.assertIsInstance(helper_age_tile.args[2], ast.Attribute)
        self.assertEqual(helper_age_tile.args[2].attr, "helper_age_label")
        self.assertIsInstance(helper_age_tile.args[2].value, ast.Name)
        self.assertEqual(
            helper_age_tile.args[2].value.id, "ProfileMetricsState"
        )
        self.assertIsInstance(helper_age_tile.args[3], ast.Call)
        self.assertIsInstance(helper_age_tile.args[3].func, ast.Name)
        self.assertEqual(helper_age_tile.args[3].func.id, "age_note")
        rank = ObjectVar(_js_expr="rankFixture", _var_type=RankRow)
        request = ObjectVar(_js_expr="requestFixture", _var_type=RequestViewRow)
        rendered = (
            profile_metrics.metrics_block_heading(
                "eye", "Title", "Description"
            ),
            profile_metrics.empty_note("Empty"),
            profile_metrics.scope_pill(
                profile_metrics.localized_scope(
                    ProfileMetricsState.has_location,
                    ProfileMetricsState.competitor_radius_km,
                )
            ),
            profile_metrics.scope_pill(rx.Var.create("Worldwide").to(str)),
            profile_metrics.radius_slider(
                "test-radius",
                "Radius",
                rx.Var.create(200).to(int),
                rx.Var.create("Worldwide").to(str),
                ProfileMetricsState.set_competitor_radius,
            ),
            profile_metrics.ranked_row(rank, rx.Var.create(0).to(int)),
            profile_metrics.request_row(request),
            profile_metrics.stat_tile(
                "eye",
                "Label",
                rx.Var.create("42").to(str),
                rx.Var.create("Note").to(str),
            ),
            profile_metrics.views_block(),
            profile_metrics.searched_categories_block(),
            profile_metrics.request_categories_block(),
            profile_metrics.category_insights_block(),
            profile_metrics.metrics_body(),
            profile_metrics.metrics_disclosure_header(),
            profile_metrics.metrics_section(),
        )
        for component in rendered:
            self.assertIsInstance(component, rx.Component)
            self.assertTrue(component.render())
        self.assertIn(
            "ui(ProfileMetricsState.location_note)", component_sources
        )
        self.assertIn(
            'ui_template("Within {radius} km", "radius", radius.to_string())',
            component_sources,
        )
        self.assertIn("ui(ProfileMetricsState.error)", component_sources)
        self.assertIn('ui("No data yet")', component_sources)
        self.assertIn(
            'rx.cond(translate_label, ui(row["label"]), row["label"])',
            component_sources,
        )


if __name__ == "__main__":
    unittest.main()
