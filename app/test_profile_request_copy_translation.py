import ast
import json
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx

from app.components.profile_calendar_feedback import (
    localized_profile_calendar_message,
)
from app.components.feedback import field_label
from app.components import profile_tabs, reviews_section, top_search
from app.interface_catalog_profile_request_copy import (
    PROFILE_REQUEST_COPY_CATALOGS,
    PROFILE_REQUEST_COPY_EXTRA_CATALOGS,
    PROFILE_REQUEST_COPY_EXTRA_KEYS,
    PROFILE_REQUEST_COPY_KEYS,
    PROFILE_REQUEST_COPY_ROWS,
)
from app.interface_i18n import COMPLETE_KEYS, catalog, translate, ui_template
from app.models import SETTINGS_LANGUAGE_OPTIONS
from app.scripts.audit_interface_copy import analyze_source
from app.states.auth_state import AuthState


class ProfileRequestCopyTranslationTests(unittest.TestCase):
    def test_catalog_literal_coverage_locales_slots_and_technical_copy(self):
        locales = {code for code, _ in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertEqual(len(PROFILE_REQUEST_COPY_KEYS), 34)
        self.assertEqual(len(set(PROFILE_REQUEST_COPY_KEYS)), 34)
        self.assertEqual(set(PROFILE_REQUEST_COPY_ROWS), locales)
        self.assertEqual(
            sum(
                len(row.split("|"))
                for row in PROFILE_REQUEST_COPY_ROWS.values()
            ),
            1292,
        )
        self.assertEqual(set(PROFILE_REQUEST_COPY_EXTRA_CATALOGS), {"ru", "ur"})
        self.assertEqual(len(PROFILE_REQUEST_COPY_EXTRA_KEYS), 4)
        self.assertEqual(
            sum(map(len, PROFILE_REQUEST_COPY_EXTRA_CATALOGS.values())), 8
        )
        self.assertIn("Where", PROFILE_REQUEST_COPY_EXTRA_KEYS)
        for locale, entries in PROFILE_REQUEST_COPY_CATALOGS.items():
            self.assertEqual(tuple(entries), PROFILE_REQUEST_COPY_KEYS)
            for source, value in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(value.strip())
                    self.assertNotEqual(value.casefold(), source.casefold())
                    slots = lambda text: Counter(
                        name
                        for _, name, _, _ in Formatter().parse(text)
                        if name
                    )
                    self.assertEqual(slots(source), slots(value))
            self.assertTrue(entries["Get verified - "].endswith(" - "))
            self.assertIn("(.ics)", entries["Export calendar (.ics)"])
            self.assertIn("ICS", entries["Export calendar as an ICS file"])
        for locale, entries in PROFILE_REQUEST_COPY_EXTRA_CATALOGS.items():
            self.assertEqual(tuple(entries), PROFILE_REQUEST_COPY_EXTRA_KEYS)
            self.assertTrue(all(value.strip() for value in entries.values()))
        self.assertIn(
            "9",
            PROFILE_REQUEST_COPY_EXTRA_CATALOGS["ru"][
                PROFILE_REQUEST_COPY_EXTRA_KEYS[3]
            ],
        )
        self.assertIn(
            "9",
            PROFILE_REQUEST_COPY_EXTRA_CATALOGS["ur"][
                PROFILE_REQUEST_COPY_EXTRA_KEYS[3]
            ],
        )
        self.assertIn("Go and Help", PROFILE_REQUEST_COPY_KEYS[11])
        self.assertIn(".ics", PROFILE_REQUEST_COPY_KEYS[0])
        self.assertIn("ICS", PROFILE_REQUEST_COPY_KEYS[2])

    def test_runtime_registration_english_identity_and_compiled_reactive_copy(
        self,
    ):
        self.assertTrue(set(PROFILE_REQUEST_COPY_KEYS) <= set(COMPLETE_KEYS))
        self.assertTrue(
            set(PROFILE_REQUEST_COPY_EXTRA_KEYS) <= set(COMPLETE_KEYS)
        )
        for locale, entries in PROFILE_REQUEST_COPY_CATALOGS.items():
            self.assertEqual(catalog(locale), {**catalog(locale), **entries})
            for source, value in entries.items():
                self.assertEqual(catalog(locale)[source], value)
                self.assertEqual(translate(locale, source), value)
                self.assertEqual(translate("en", source), source)
        for locale, entries in PROFILE_REQUEST_COPY_EXTRA_CATALOGS.items():
            for source, value in entries.items():
                self.assertEqual(translate(locale, source), value)
                self.assertEqual(translate("en", source), source)

        fixture = rx.Var(_js_expr="messageFixture", _var_type=str).to(str)
        template_sources = (
            ("{count} waiting", "count", "3 {filename}"),
            ("Applied {date}", "date", "{count} member text"),
            ("Open Community Reviews — {rating}", "rating", "4.7 / 5"),
        )
        expressions = [
            str(ui_template(source, name, value)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for source, name, value in template_sources
        ]
        calendar_expressions = [
            str(localized_profile_calendar_message(fixture)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for _ in range(5)
        ]
        calendar_sources = (
            "Your session expired — please sign in again to export your calendar.",
            "We couldn't build your calendar file just now. Please try again in a moment.",
            "There is nothing to export yet — no accepted job has a confirmed date and time.",
            "7 appointment(s) saved to go-and-help-tasks.ics.",
            "A member wrote: Confirm helper — unchanged.",
        )
        payload = {
            "templates": expressions,
            "calendar": calendar_expressions,
            "locales": [*PROFILE_REQUEST_COPY_CATALOGS, "en"],
            "catalogs": {
                code: {
                    **catalog(code),
                    **PROFILE_REQUEST_COPY_CATALOGS.get(code, {}),
                    **PROFILE_REQUEST_COPY_EXTRA_CATALOGS.get(code, {}),
                }
                for code in [*PROFILE_REQUEST_COPY_CATALOGS, "en"]
            },
            "sources": [source for source, _, _ in template_sources],
            "calendarSources": calendar_sources,
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
let interfaceTextFixture = {};
let messageFixture = '';
const output = {};
for (const locale of p.locales) {
  interfaceTextFixture = p.catalogs[locale];
  output[locale] = {
    templates: p.templates.map((expression, i) => {
      messageFixture = p.sources[i];
      return eval(expression);
    }),
    calendar: p.calendar.map((expression, i) => {
      messageFixture = p.calendarSources[i];
      return eval(expression);
    }),
  };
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
        for locale in payload["locales"]:
            with self.subTest(locale=locale):
                self.assertEqual(
                    output[locale]["templates"],
                    [
                        translate(locale, source).replace(
                            "{count}", "3 {filename}"
                        )
                        for source, _, _ in template_sources[:1]
                    ]
                    + [
                        translate(locale, "Applied {date}").replace(
                            "{date}", "{count} member text"
                        ),
                        translate(
                            locale, "Open Community Reviews — {rating}"
                        ).replace("{rating}", "4.7 / 5"),
                    ],
                )
                expected_calendar = [
                    translate(locale, source) for source in calendar_sources[:3]
                ]
                notice = translate(
                    locale, "{count} appointment(s) saved to {filename}."
                )
                expected_calendar.extend(
                    [
                        notice.replace("{count}", "7").replace(
                            "{filename}", "go-and-help-tasks.ics"
                        ),
                        calendar_sources[4],
                    ]
                )
                self.assertEqual(output[locale]["calendar"], expected_calendar)

    def test_component_copy_raw_member_fields_callbacks_render_and_bounded_audit(
        self,
    ):
        components = (
            profile_tabs.upcoming_jobs_section(),
            profile_tabs.pending_requests_section(),
            profile_tabs.verification_guidance(),
            profile_tabs.identity_portrait(),
            reviews_section.received_reviews_section(),
            top_search.member_top_search(),
        )
        for component in components:
            self.assertIsInstance(component, rx.Component)
            self.assertTrue(component.render())
            self.assertTrue(str(component))

        profile_source = Path("app/components/profile_tabs.py").read_text()
        review_source = Path("app/components/reviews_section.py").read_text()
        search_source = Path("app/components/top_search.py").read_text()
        source = "\n".join((profile_source, review_source, search_source))
        tree = ast.parse(source)
        functions = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertIn('ui("Export calendar (.ics)")', source)
        self.assertIn('ui("Get verified - ")', source)
        self.assertIn('ui("World search results")', source)
        self.assertIn('ui("Searching the world…")', source)
        self.assertIn(
            'field_label("Response message", "optional — sent to their inbox")',
            source,
        )
        self.assertIn(
            'ui_template("Applied {date}", "date", app["applied"])', source
        )
        self.assertIn(
            'aria_label=ui("Reload pending and received reviews")', source
        )
        self.assertIn("on_click=ProfileState.export_calendar", source)
        self.assertIn("on_click=ProfileState.open_reviews", source)
        self.assertIn("on_submit=WorldSearchState.submit", source)
        self.assertIn("ui(label)", ast.unparse(functions["detail_line"]))
        self.assertIn("ui(title)", ast.unparse(functions["verification_note"]))
        self.assertIn("ui(body)", ast.unparse(functions["verification_note"]))
        for member_access in (
            'job["title"]',
            'job["location"]',
            'job["scheduled"]',
            'job["proposed_available"]',
            'app["pitch"]',
            'app["helper_name"]',
            'app["post_title"]',
            'review["comment"]',
            'review["response"]',
            'item["title"]',
            'item["subtitle"]',
            'group["label"]',
        ):
            self.assertIn(member_access, source)
        calendar_helper = Path(
            "app/components/profile_calendar_feedback.py"
        ).read_text()
        self.assertIn("_CALENDAR_NOTICE_PATTERN", calendar_helper)
        self.assertIn("if (!notice) return message", calendar_helper)
        profile_method = ast.unparse(
            next(
                node
                for node in ast.walk(
                    ast.parse(Path("app/states/profile_state.py").read_text())
                )
                if isinstance(node, ast.AsyncFunctionDef)
                and node.name == "export_calendar"
            )
        )
        self.assertIn(
            "rx.download(data=build_ics(events), filename=CALENDAR_FILENAME)",
            profile_method,
        )
        helper_tree = ast.parse(Path("app/components/feedback.py").read_text())
        field_label_node = next(
            node
            for node in ast.walk(helper_tree)
            if isinstance(node, ast.FunctionDef) and node.name == "field_label"
        )
        reactive_label_arguments = {
            node.args[0].id
            for node in ast.walk(field_label_node)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "ui"
            and node.args
            and isinstance(node.args[0], ast.Name)
        }
        self.assertIn("label", reactive_label_arguments)
        self.assertIn("hint", reactive_label_arguments)

        response_message_call_lines = {
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "field_label"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "Response message"
        }
        findings = analyze_source(source)
        catalogued_gaps = [
            item
            for item in findings
            if item["source"] in PROFILE_REQUEST_COPY_KEYS
            and item["kind"] in {"raw copy", "catalog gap"}
            and not (
                item["kind"] == "raw copy"
                and item["source"] == "Response message"
                and item["line"] in response_message_call_lines
                and not item["missing"]
            )
        ]
        self.assertEqual(catalogued_gaps, [])


if __name__ == "__main__":
    unittest.main()
