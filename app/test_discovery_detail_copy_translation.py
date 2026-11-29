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

from app.components import discover_panel
from app.interface_catalog_discovery_detail_copy import (
    DISCOVERY_DETAIL_COPY_CATALOGS,
    DISCOVERY_DETAIL_COPY_EXTRA_CATALOGS,
    DISCOVERY_DETAIL_COPY_EXTRA_KEYS,
    DISCOVERY_DETAIL_COPY_KEYS,
    DISCOVERY_DETAIL_COPY_ROWS,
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
from app.states.discovery_state import DirectRequest, ListPostGroup


class DiscoveryDetailCopyTranslationTests(unittest.TestCase):
    def test_static_catalog_shape_native_scripts_and_placeholder_integrity(
        self,
    ):
        locales = {
            code for code, _ in SETTINGS_LANGUAGE_OPTIONS if code != "en"
        }
        self.assertEqual(len(DISCOVERY_DETAIL_COPY_KEYS), 34)
        self.assertEqual(len(set(DISCOVERY_DETAIL_COPY_KEYS)), 34)
        self.assertEqual(set(DISCOVERY_DETAIL_COPY_ROWS), locales)
        self.assertEqual(len(locales), 38)
        self.assertEqual(
            sum(
                len(row.split("|"))
                for row in DISCOVERY_DETAIL_COPY_ROWS.values()
            ),
            1292,
        )
        self.assertEqual(set(DISCOVERY_DETAIL_COPY_CATALOGS), locales)
        self.assertTrue(
            set(DISCOVERY_DETAIL_COPY_KEYS)
            | set(DISCOVERY_DETAIL_COPY_EXTRA_KEYS)
            <= set(COMPLETE_KEYS)
        )
        self.assertEqual(
            set(DISCOVERY_DETAIL_COPY_EXTRA_CATALOGS), {"ru", "ur"}
        )
        self.assertEqual(
            sum(
                len(entries)
                for entries in DISCOVERY_DETAIL_COPY_EXTRA_CATALOGS.values()
            ),
            4,
        )

        count_suffixes = {
            " people who need help",
            " person who needs help",
        }
        script_ranges = {
            "am": ((0x1200, 0x137F),),
            "ar": ((0x0600, 0x06FF),),
            "bn": ((0x0980, 0x09FF),),
            "my": ((0x1000, 0x109F),),
            "zh": ((0x4E00, 0x9FFF),),
            "el": ((0x0370, 0x03FF),),
            "gu": ((0x0A80, 0x0AFF),),
            "he": ((0x0590, 0x05FF),),
            "hi": ((0x0900, 0x097F),),
            "ja": ((0x3040, 0x30FF), (0x4E00, 0x9FFF)),
            "kn": ((0x0C80, 0x0CFF),),
            "ko": ((0xAC00, 0xD7AF),),
            "ml": ((0x0D00, 0x0D7F),),
            "mr": ((0x0900, 0x097F),),
            "ne": ((0x0900, 0x097F),),
            "fa": ((0x0600, 0x06FF),),
            "ta": ((0x0B80, 0x0BFF),),
            "te": ((0x0C00, 0x0C7F),),
            "th": ((0x0E00, 0x0E7F),),
            "ur": ((0x0600, 0x06FF),),
        }
        for locale, entries in DISCOVERY_DETAIL_COPY_CATALOGS.items():
            with self.subTest(locale=locale):
                self.assertEqual(tuple(entries), DISCOVERY_DETAIL_COPY_KEYS)
                self.assertTrue(
                    all(value.strip() for value in entries.values())
                )
                self.assertTrue(
                    all(
                        value.casefold() != source.casefold()
                        for source, value in entries.items()
                    )
                )
                non_count_values = [
                    value
                    for source, value in entries.items()
                    if source not in count_suffixes
                ]
                self.assertEqual(
                    len(set(non_count_values)), len(non_count_values)
                )
                self.assertTrue(
                    entries[" people who need help"].startswith(" ")
                )
                self.assertTrue(
                    entries[" person who needs help"].startswith(" ")
                )
                for source, value in entries.items():
                    self.assertEqual(
                        Counter(
                            slot
                            for _, slot, _, _ in Formatter().parse(source)
                            if slot
                        ),
                        Counter(
                            slot
                            for _, slot, _, _ in Formatter().parse(value)
                            if slot
                        ),
                    )
                if locale in script_ranges:
                    self.assertTrue(
                        any(
                            lower <= ord(character) <= upper
                            for value in entries.values()
                            for character in value
                            for lower, upper in script_ranges[locale]
                        )
                    )
                merged = catalog(locale)
                self.assertEqual({key: merged[key] for key in entries}, entries)
                for source, value in entries.items():
                    self.assertEqual(translate(locale, source), value)
        for locale, entries in DISCOVERY_DETAIL_COPY_EXTRA_CATALOGS.items():
            for source, value in entries.items():
                self.assertIn(source, COMPLETE_KEYS)
                self.assertEqual(translate(locale, source), value)
        for source in (
            *DISCOVERY_DETAIL_COPY_KEYS,
            *DISCOVERY_DETAIL_COPY_EXTRA_KEYS,
        ):
            self.assertEqual(translate("en", source), source)

    def test_compiled_reactive_lookup_and_templates_in_node_for_all_locales(
        self,
    ):
        node = shutil.which("node")
        self.assertIsNotNone(
            node, "Node is required for compiled Var execution"
        )
        source_fixture = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
        member_name = rx.Var(_js_expr="memberNameFixture", _var_type=str).to(
            str
        )
        member_title = rx.Var(_js_expr="memberTitleFixture", _var_type=str).to(
            str
        )
        lookup_expression = str(ui(source_fixture)).replace(
            str(AuthState.interface_text), "interfaceTextFixture"
        )
        template_sources = (
            "Open {title}",
            "Open {title} from {name}",
            "A conversation with {name} is open — agree the details there.",
            "Message to {name}",
            "Photo of {title}",
        )
        template_expressions = [
            str(
                ui_template(template_sources[0], "title", member_title)
            ).replace(str(AuthState.interface_text), "interfaceTextFixture"),
            *[
                str(
                    ui_template_multi(
                        source,
                        {
                            "title": member_title,
                            "name": member_name,
                        },
                    )
                ).replace(str(AuthState.interface_text), "interfaceTextFixture")
                for source in template_sources[1:4]
            ],
            str(
                ui_template(template_sources[4], "title", member_title)
            ).replace(str(AuthState.interface_text), "interfaceTextFixture"),
        ]
        locales = [*sorted(DISCOVERY_DETAIL_COPY_CATALOGS), "en"]
        payload = {
            "lookup": lookup_expression,
            "locales": locales,
            "catalogs": {locale: catalog(locale) for locale in locales},
            "sources": DISCOVERY_DETAIL_COPY_KEYS,
            "templates": template_expressions,
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
let interfaceTextFixture = {};
let sourceFixture = '';
const memberNameFixture = 'Māya {title} 東京 $8.50 $&';
const memberTitleFixture = '東京 {name} $42.00 $&';
const output = {};
for (const locale of p.locales) {
  interfaceTextFixture = p.catalogs[locale];
  output[locale] = {
    lookup: p.sources.map((source) => {
      sourceFixture = source;
      return eval(p.lookup);
    }),
    templates: p.templates.map((expression) => eval(expression)),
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
        name = "Māya {title} 東京 $8.50 $&"
        title = "東京 {name} $42.00 $&"
        for locale in locales:
            with self.subTest(locale=locale):
                self.assertEqual(
                    output[locale]["lookup"],
                    [
                        translate(locale, source)
                        for source in DISCOVERY_DETAIL_COPY_KEYS
                    ],
                )
                substitutions = {"name": name, "title": title}
                self.assertEqual(
                    output[locale]["templates"],
                    [
                        "".join(
                            literal + substitutions.get(slot, "")
                            for literal, slot, _, _ in Formatter().parse(
                                translate(locale, source)
                            )
                        )
                        for source in template_sources
                    ],
                )
                self.assertEqual(
                    f"1{translate(locale, ' person who needs help')}",
                    f"1 {translate(locale, ' person who needs help').lstrip()}",
                )
                self.assertTrue(
                    f"2{translate(locale, ' people who need help')}".startswith(
                        "2 "
                    )
                )

    def test_discovery_components_keep_raw_data_numeric_structure_and_behavior(
        self,
    ):
        source = Path("app/components/discover_panel.py").read_text()
        tree = ast.parse(source)
        functions = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        expected_ui = {
            "group_request_choice": {"Viewing this request"},
            "job_list": {
                "No people need help nearby",
                " people who need help",
                " person who needs help",
                "in your selected area",
                "No jobs nearby right now",
                "Move the map to find more requests in view.",
                "Waiting for the map to locate visible requests.",
            },
            "request_action_stack": {"Share or bookmark this help request"},
            "accept_section": {
                "You accepted this job",
                "Your offer is waiting for a response",
                "This is your request",
            },
            "offer_estimates": {
                "Give your cost estimate",
                "Give your duration estimate",
                "Hours of help",
                "Minutes of help",
                "For",
                "Number of days, weeks or months",
                "Duration period unit",
            },
            "offer_help_section": {"Offer how you can help"},
            "direct_help_section": {
                "Ask this helper directly",
                "Close the direct request composer",
                "Which help request?",
                "Your active requests – required",
                "Choose a help request",
                "Post a help request",
                "Request Direct help",
            },
            "passport_photos": {"Request photos — swipe to browse"},
            "detail_panel": {
                "Close details",
                "Choose another request from this poster",
                "Member and request details",
            },
        }
        for function_name, expected in expected_ui.items():
            node = functions[function_name]
            found = {
                call.args[0].value
                for call in ast.walk(node)
                if isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == "ui"
                and call.args
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
            }
            self.assertTrue(expected <= found, function_name)

        template_calls = {
            function_name: {
                call.args[0].value
                for call in ast.walk(functions[function_name])
                if isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id in {"ui_template", "ui_template_multi"}
                and call.args
                and isinstance(call.args[0], ast.Constant)
            }
            for function_name in (
                "group_request_choice",
                "job_row",
                "accept_section",
                "detail_body",
                "passport_photo",
            )
        }
        self.assertEqual(
            template_calls["group_request_choice"], {"Open {title}"}
        )
        self.assertEqual(
            template_calls["job_row"], {"Open {title} from {name}"}
        )
        self.assertEqual(
            template_calls["accept_section"],
            {"A conversation with {name} is open — agree the details there."},
        )
        self.assertEqual(template_calls["detail_body"], {"Message to {name}"})
        self.assertEqual(template_calls["passport_photo"], {"Photo of {title}"})

        job_list = functions["job_list"]
        match_nodes = [
            node
            for node in ast.walk(job_list)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "match"
        ]
        self.assertTrue(match_nodes)
        source_text = ast.get_source_segment(source, job_list)
        self.assertIn('class_name="text-[#e08b12]"', source_text)
        self.assertIn("DiscoveryState.list_post_groups.length()", source_text)
        self.assertIn("DiscoveryState.visible_posts.length()", source_text)
        for required in (
            'post["title"]',
            'group["post"]["title"]',
            'group["poster_name"]',
            'group["post"]["poster_languages"]',
        ):
            self.assertIn(
                required,
                source_text
                + ast.get_source_segment(source, functions["job_row"])
                + ast.get_source_segment(
                    source, functions["group_request_choice"]
                ),
            )
        estimates_source = ast.get_source_segment(
            source, functions["offer_estimates"]
        )
        for unchanged in (
            'id="offer-price"',
            'id="offer-hours"',
            'id="offer-minutes"',
            "DiscoveryState.offer_period_count",
            "DiscoveryState.offer_period_unit",
            'value="days"',
            'value="weeks"',
            'value="months"',
            "DiscoveryState.set_offer_price_number",
            "DiscoveryState.set_offer_period_unit",
        ):
            self.assertIn(unchanged, estimates_source)
        self.assertIn('DiscoveryState.selected_post["description"]', source)
        self.assertIn(
            "DiscoveryState.thread_with",
            ast.get_source_segment(source, functions["detail_body"]),
        )
        self.assertIn(
            'DiscoveryState.selected_post["title"]',
            ast.get_source_segment(source, functions["passport_photo"]),
        )
        self.assertIn(
            "rx.get_upload_url(photo_path)",
            ast.get_source_segment(source, functions["passport_photo"]),
        )
        self.assertIn(
            "DiscoveryState.select_post",
            ast.get_source_segment(source, functions["group_request_choice"]),
        )
        self.assertIn(
            "DiscoveryState.select_post",
            ast.get_source_segment(source, functions["job_row"]),
        )
        self.assertIn(
            "DiscoveryState.send_direct_help",
            ast.get_source_segment(source, functions["direct_help_section"]),
        )

        group = ObjectVar(_js_expr="groupFixture", _var_type=ListPostGroup)
        post = ObjectVar(_js_expr="postFixture", _var_type=dict[str, str])
        direct_request = ObjectVar(
            _js_expr="directRequestFixture", _var_type=DirectRequest
        )
        for component in (
            discover_panel.job_list(),
            discover_panel.accept_section(),
            discover_panel.offer_estimates(),
            discover_panel.offer_help_section(),
            discover_panel.direct_help_section(),
            discover_panel.detail_panel(),
            discover_panel.group_request_choice(post),
            discover_panel.job_row(group),
            discover_panel.direct_request_option(direct_request),
        ):
            self.assertIsInstance(component, rx.Component)
            self.assertTrue(component.render())


if __name__ == "__main__":
    unittest.main()
