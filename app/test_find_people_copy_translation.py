import ast
import json
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from string import Formatter

import reflex as rx
from reflex.vars.object import ObjectVar

from app.components import find_people_panel, header, map_utilities
from app.components.feedback import field_label
from app.interface_catalog_find_people_copy import (
    FIND_PEOPLE_COPY_CATALOGS,
    FIND_PEOPLE_COPY_EXTRA_CATALOGS,
    FIND_PEOPLE_COPY_EXTRA_KEYS,
    FIND_PEOPLE_COPY_EXTRA_ROWS,
    FIND_PEOPLE_COPY_KEYS,
    FIND_PEOPLE_COPY_ROWS,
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
from app.states.contacts_state import PersonResult
from app.states.notification_state import NotificationItem


EXPECTED_KEYS = (
    "Say hello",
    "optional — a line about why you're reaching out",
    "Pin a name or a city to the noticeboard",
    "Type someone's name, or the city you're heading to, and the travellers who can help will appear here.",
    "Nobody on the board matches that yet",
    "Try a shorter name, or search by city only — new neighbours join every day.",
    "Name",
    "who are you looking for?",
    "where in the world?",
    "Neighbours are listed with the most kindness points first.",
    "Report profile",
    "Find fellow travellers",
    "Search by name or city",
    "Refresh board",
    "Request sent — waiting for a reply",
    "They'd like to connect with you",
    "Already in your contacts",
    "Request was declined — you can ask again",
    "You were contacts before",
    "Not connected yet",
    "Hi! I'm in town for a fortnight and would love to swap language practice for a bike repair lesson.",
    "City not shared yet",
    "Not listed",
    "Ask them directly",
    "New to Go and Help",
    "Hide profile",
    "View profile details",
    "The traveller noticeboard.",
    "Search neighbours by name or city, read what they can offer, and send a contact request to start swapping help.",
    "A Go and Help neighbour with a story to swap.",
    "No contacts yet",
    "Open profile details",
    "Open section menu",
    "Go and Help sections",
    "Open messages",
    "Sign up & start helping",
    "Delete notification",
    "Delete grouped requests in my field notification",
    "given {count}",
    "received {count}",
    "Go and Help logo: a circular multicolour community helping-hands emblem",
    "{count} on the board",
    "Send contact request to {name}",
    "{count} waiting on you",
    "{count} sent",
    "Based in",
    "Skills",
    "Availability",
    "{count} contact",
    "{count} contacts",
)
EXPECTED_EXTRA_KEYS = (
    "Your profile photo",
    "City",
    "Open the profile of {name}",
    "Joined {date}",
    "Clear search",
    "Sending request…",
    "Send contact request",
    "Report",
    "Find people",
    "{count} kindness point",
    "{count} kindness points",
    "{rating} · {count} review",
    "{rating} · {count} reviews",
)


class FindPeopleCopyTranslationTests(unittest.TestCase):
    def test_literal_catalog_coverage_slots_and_native_entries(self):
        offered = {code for code, _ in SETTINGS_LANGUAGE_OPTIONS} - {"en"}
        self.assertEqual(FIND_PEOPLE_COPY_KEYS, EXPECTED_KEYS)
        self.assertEqual(FIND_PEOPLE_COPY_EXTRA_KEYS, EXPECTED_EXTRA_KEYS)
        self.assertEqual(len(FIND_PEOPLE_COPY_KEYS), 50)
        self.assertEqual(len(set(FIND_PEOPLE_COPY_KEYS)), 50)
        self.assertEqual(set(FIND_PEOPLE_COPY_ROWS), offered)
        self.assertEqual(
            sum(len(row.split("|")) for row in FIND_PEOPLE_COPY_ROWS.values()),
            1900,
        )
        self.assertEqual(set(FIND_PEOPLE_COPY_EXTRA_ROWS), {"ru", "ur"})
        self.assertEqual(len(FIND_PEOPLE_COPY_EXTRA_KEYS), 13)
        self.assertEqual(
            sum(map(len, FIND_PEOPLE_COPY_EXTRA_CATALOGS.values())), 26
        )
        self.assertEqual(set(FIND_PEOPLE_COPY_CATALOGS), offered)
        self.assertEqual(set(FIND_PEOPLE_COPY_EXTRA_CATALOGS), {"ru", "ur"})
        self.assertEqual(
            set(FIND_PEOPLE_COPY_KEYS + FIND_PEOPLE_COPY_EXTRA_KEYS)
            & set(COMPLETE_KEYS),
            set(FIND_PEOPLE_COPY_KEYS + FIND_PEOPLE_COPY_EXTRA_KEYS),
        )

        scripts = {
            "am": r"[\u1200-\u137f]",
            "ar": r"[\u0600-\u06ff]",
            "fa": r"[\u0600-\u06ff]",
            "ur": r"[\u0600-\u06ff]",
            "he": r"[\u0590-\u05ff]",
            "bn": r"[\u0980-\u09ff]",
            "gu": r"[\u0a80-\u0aff]",
            "hi": r"[\u0900-\u097f]",
            "mr": r"[\u0900-\u097f]",
            "ne": r"[\u0900-\u097f]",
            "kn": r"[\u0c80-\u0cff]",
            "ml": r"[\u0d00-\u0d7f]",
            "ta": r"[\u0b80-\u0bff]",
            "te": r"[\u0c00-\u0c7f]",
            "my": r"[\u1000-\u109f]",
            "zh": r"[\u4e00-\u9fff]",
            "ja": r"[\u3040-\u30ff\u4e00-\u9fff]",
            "ko": r"[\uac00-\ud7af]",
            "th": r"[\u0e00-\u0e7f]",
            "el": r"[\u0370-\u03ff]",
            "ru": r"[\u0400-\u04ff]",
        }
        slot_counts = lambda text: Counter(
            name for _, name, _, _ in Formatter().parse(text) if name
        )
        expected_native_entries = {
            ("de", "Name"): "Name",
            ("nl", "{count} contact"): "{count} contact",
            ("fr", "{count} contact"): "{count} contact",
            ("fr", "{count} contacts"): "{count} contacts",
            ("ro", "{count} contact"): "{count} contact",
        }
        self.assertEqual(
            sum(
                slot_counts(key) == Counter({"count": 1})
                for key in FIND_PEOPLE_COPY_KEYS
            ),
            7,
        )
        self.assertEqual(
            sum(
                slot_counts(key) == Counter({"name": 1})
                for key in FIND_PEOPLE_COPY_KEYS
            ),
            1,
        )
        for locale, entries in FIND_PEOPLE_COPY_CATALOGS.items():
            self.assertEqual(tuple(entries), FIND_PEOPLE_COPY_KEYS)
            for source, value in entries.items():
                with self.subTest(locale=locale, source=source):
                    self.assertTrue(value.strip())
                    self.assertEqual(slot_counts(value), slot_counts(source))
                    if (locale, source) in expected_native_entries:
                        expected_value = expected_native_entries[
                            (locale, source)
                        ]
                        self.assertEqual(value, expected_value)
                        self.assertIn(source, catalog(locale))
                        self.assertEqual(
                            catalog(locale)[source], expected_value
                        )
                    else:
                        self.assertNotEqual(value.casefold(), source.casefold())
                    if locale in scripts:
                        self.assertRegex(value, scripts[locale])
                        literal_prose = "".join(
                            literal
                            for literal, slot, format_spec, conversion in Formatter().parse(
                                value
                            )
                        ).replace("Go and Help", "")
                        self.assertNotRegex(literal_prose, r"[A-Za-z]")
        for locale, entries in FIND_PEOPLE_COPY_EXTRA_CATALOGS.items():
            self.assertEqual(tuple(entries), FIND_PEOPLE_COPY_EXTRA_KEYS)
            for source, value in entries.items():
                with self.subTest(locale=locale, helper=source):
                    self.assertTrue(value.strip())
                    self.assertEqual(slot_counts(value), slot_counts(source))
                    self.assertNotEqual(value.casefold(), source.casefold())
                    self.assertRegex(value, scripts[locale])

    def test_runtime_registration_and_compiled_reactive_copy(self):
        all_keys = (*FIND_PEOPLE_COPY_KEYS, *FIND_PEOPLE_COPY_EXTRA_KEYS)
        self.assertTrue(set(all_keys) <= set(COMPLETE_KEYS))
        for locale, entries in FIND_PEOPLE_COPY_CATALOGS.items():
            target = catalog(locale)
            for source, value in entries.items():
                self.assertEqual(target[source], value)
                self.assertEqual(translate(locale, source), value)
                self.assertEqual(translate("en", source), source)
                self.assertEqual(catalog("en").get(source, source), source)
        for locale, entries in FIND_PEOPLE_COPY_EXTRA_CATALOGS.items():
            for source, value in entries.items():
                self.assertEqual(catalog(locale)[source], value)
                self.assertEqual(translate(locale, source), value)
                self.assertEqual(translate("en", source), source)
                self.assertEqual(catalog("en").get(source, source), source)

        for locale, preserved in (
            ("fr", "Languages"),
            ("ru", "Accept their request"),
            ("ur", "Already contacts"),
        ):
            self.assertTrue(catalog(locale).get(preserved))
        self.assertTrue(
            {
                "Languages",
                "Accept their request",
                "Already contacts",
                "Go and Help — back to the map",
            }.isdisjoint(all_keys)
        )
        for locale in set(FIND_PEOPLE_COPY_CATALOGS) - {"ru", "ur"}:
            for source in FIND_PEOPLE_COPY_EXTRA_KEYS:
                self.assertIn(source, catalog(locale))
                self.assertNotEqual(
                    translate(locale, source).casefold(), source.casefold()
                )
        return_to_map = "Go and Help — back to the map"
        self.assertTrue(
            all(
                return_to_map in catalog(locale)
                for locale in FIND_PEOPLE_COPY_CATALOGS
            )
        )
        self.assertEqual(translate("en", return_to_map), return_to_map)
        registration_tree = ast.parse(
            Path("app/interface_i18n.py").read_text(encoding="utf-8")
        )
        registration_loops = [
            node
            for node in registration_tree.body
            if isinstance(node, ast.For)
            and ast.unparse(node.iter)
            in {
                "FIND_PEOPLE_COPY_CATALOGS.items()",
                "FIND_PEOPLE_COPY_EXTRA_CATALOGS.items()",
            }
        ]
        self.assertEqual(len(registration_loops), 2)
        self.assertTrue(
            all(
                "setdefault" in ast.unparse(node) for node in registration_loops
            )
        )

        source_fixture = rx.Var(_js_expr="sourceFixture", _var_type=str).to(str)
        lookup_expression = str(ui(source_fixture)).replace(
            str(AuthState.interface_text), "interfaceTextFixture"
        )
        count_fixture = rx.Var(_js_expr="countFixture", _var_type=str).to(str)
        name_fixture = rx.Var(_js_expr="nameFixture", _var_type=str).to(str)
        date_fixture = rx.Var(_js_expr="dateFixture", _var_type=str).to(str)
        rating_fixture = rx.Var(_js_expr="ratingFixture", _var_type=str).to(str)
        main_templates = (
            ("given {count}", "count", count_fixture),
            ("received {count}", "count", count_fixture),
            ("{count} on the board", "count", count_fixture),
            ("Send contact request to {name}", "name", name_fixture),
            ("{count} waiting on you", "count", count_fixture),
            ("{count} sent", "count", count_fixture),
            ("{count} contact", "count", count_fixture),
            ("{count} contacts", "count", count_fixture),
        )
        extra_templates = (
            ("Open the profile of {name}", "name", name_fixture),
            ("Joined {date}", "date", date_fixture),
            ("{count} kindness point", "count", count_fixture),
            ("{count} kindness points", "count", count_fixture),
        )
        template_expressions = [
            str(ui_template(source, parameter, value)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for source, parameter, value in (*main_templates, *extra_templates)
        ]
        multi_templates = (
            (
                "{rating} · {count} review",
                {"rating": rating_fixture, "count": count_fixture},
            ),
            (
                "{rating} · {count} reviews",
                {"rating": rating_fixture, "count": count_fixture},
            ),
        )
        multi_expressions = [
            str(ui_template_multi(source, values)).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for source, values in multi_templates
        ]
        status_sources = (
            "Request sent — waiting for a reply",
            "They'd like to connect with you",
            "Already in your contacts",
            "Request was declined — you can ask again",
            "You were contacts before",
            "Not connected yet",
            "Member-authored status {status} $&",
        )
        from app.components.find_people_panel import localized_person_status

        status_expressions = [
            str(localized_person_status(rx.Var.create(source).to(str))).replace(
                str(AuthState.interface_text), "interfaceTextFixture"
            )
            for source in status_sources
        ]
        sequence = [*FIND_PEOPLE_COPY_CATALOGS, "en"]
        payload = {
            "sequence": sequence,
            "catalogs": {locale: catalog(locale) for locale in sequence},
            "allKeys": all_keys,
            "lookup": lookup_expression,
            "templates": template_expressions,
            "multi": multi_expressions,
            "statuses": status_expressions,
            "statusSources": status_sources,
            "mainTemplates": [source for source, _, _ in main_templates],
            "extraTemplates": [source for source, _, _ in extra_templates],
            "multiTemplates": [source for source, _ in multi_templates],
        }
        script = """
const p = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const isTrue = Boolean;
const pyAnd = (a, b) => (isTrue(a) ? b() : a);
let interfaceTextFixture = {};
let sourceFixture = '';
let countFixture = '';
let nameFixture = '';
let dateFixture = '';
let ratingFixture = '';
const output = {};
for (const locale of p.sequence) {
  interfaceTextFixture = p.catalogs[locale];
  const lookup = p.allKeys.map(source => { sourceFixture = source; return eval(p.lookup); });
  const templates = p.templates.map((expression, i) => {
    sourceFixture = [...p.mainTemplates, ...p.extraTemplates][i];
    countFixture = '7 {count} $&';
    nameFixture = 'Maya $& {name} 東京';
    dateFixture = '01 {date} $&/2030';
    return eval(expression);
  });
  const multi = p.multi.map((expression, i) => {
    sourceFixture = p.multiTemplates[i];
    ratingFixture = '4.8 $& {member_rating}';
    countFixture = '5 {member_count} $&';
    return eval(expression);
  });
  const statuses = p.statuses.map((expression, i) => { sourceFixture = p.statusSources[i]; return eval(expression); });
  output[locale] = {lookup, templates, multi, statuses};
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
        fixture_values = {
            "count": "7 {count} $&",
            "name": "Maya $& {name} 東京",
            "date": "01 {date} $&/2030",
        }
        rating_value = "4.8 $& {member_rating}"
        count_value = "5 {member_count} $&"
        for locale in sequence:
            with self.subTest(locale=locale):
                self.assertEqual(
                    output[locale]["lookup"],
                    [translate(locale, key) for key in all_keys],
                )
                expected_templates = []
                for source, parameter, _ in (*main_templates, *extra_templates):
                    expected_templates.append(
                        translate(locale, source).replace(
                            f"{{{parameter}}}", fixture_values[parameter]
                        )
                    )
                self.assertEqual(
                    output[locale]["templates"], expected_templates
                )
                self.assertEqual(
                    output[locale]["multi"],
                    [
                        translate(locale, source)
                        .replace("{rating}", rating_value)
                        .replace("{count}", count_value)
                        for source, _ in multi_templates
                    ],
                )
                self.assertEqual(
                    output[locale]["statuses"],
                    [translate(locale, source) for source in status_sources[:6]]
                    + [status_sources[6]],
                )
                for result_text in (
                    *output[locale]["templates"],
                    *output[locale]["multi"],
                ):
                    self.assertTrue(
                        any(
                            marker in result_text
                            for marker in (
                                "{count}",
                                "{name}",
                                "{date}",
                                "{member_count}",
                                "{member_rating}",
                            )
                        )
                    )
                    self.assertTrue("$&" in result_text)

    def test_existing_component_bindings_member_content_callbacks_and_rendering(
        self,
    ):
        person = ObjectVar(_js_expr="personFixture", _var_type=PersonResult)
        item = ObjectVar(
            _js_expr="notificationFixture", _var_type=NotificationItem
        )
        components = (
            field_label("Name", "who are you looking for?"),
            find_people_panel.search_panel(),
            find_people_panel.start_state(),
            find_people_panel.empty_state(),
            find_people_panel.results_section(),
            find_people_panel.find_people_panel(),
            find_people_panel.request_form(person),
            find_people_panel.person_details(person),
            find_people_panel.person_card(person),
            header.signed_in_nav_menu(),
            header.brand_mark(),
            header.account_badge(),
            header.header(),
            header.minimal_header(),
            map_utilities.notification_row(item),
            map_utilities.field_notification_row(),
        )
        for component in components:
            with self.subTest(component=type(component).__name__):
                self.assertIsInstance(component, rx.Component)
                self.assertTrue(component.render())
                self.assertTrue(str(component))

        panel_path = Path("app/components/find_people_panel.py")
        panel_source = panel_path.read_text(encoding="utf-8")
        panel_tree = ast.parse(panel_source)
        functions = {
            node.name: node
            for node in ast.walk(panel_tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        field_tree = ast.parse(
            Path("app/components/feedback.py").read_text(encoding="utf-8")
        )
        field_label_node = next(
            node
            for node in ast.walk(field_tree)
            if isinstance(node, ast.FunctionDef) and node.name == "field_label"
        )
        localized_arguments = {
            node.args[0].id
            for node in ast.walk(field_label_node)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "ui"
            and node.args
            and isinstance(node.args[0], ast.Name)
        }
        self.assertEqual(localized_arguments, {"label", "hint"})
        self.assertIn(
            'field_label("Name", "who are you looking for?")', panel_source
        )
        self.assertIn(
            'field_label("City", "where in the world?")', panel_source
        )

        call_nodes = [
            node for node in ast.walk(panel_tree) if isinstance(node, ast.Call)
        ]
        input_nodes = [
            node
            for node in call_nodes
            if ast.unparse(node.func) == "rx.el.input"
        ]
        self.assertEqual(len(input_nodes), 2)
        self.assertEqual(
            [
                ast.unparse(
                    next(
                        keyword.value
                        for keyword in node.keywords
                        if keyword.arg == "on_change"
                    )
                )
                for node in input_nodes
            ],
            [
                "ContactsState.set_search_query.debounce(500)",
                "ContactsState.set_search_city.debounce(500)",
            ],
        )
        self.assertIn("on_submit=FindPeopleState.submit_request", panel_source)
        self.assertIn('name="note"', panel_source)
        self.assertIn("FindPeopleState.quick_request", panel_source)
        self.assertIn("FindPeopleState.toggle_expanded", panel_source)
        self.assertIn("ContactsState.accept_request", panel_source)
        self.assertIn('person["can_request"]', panel_source)
        self.assertIn('person["can_respond"]', panel_source)
        self.assertIn('person["is_contact"]', panel_source)
        member_field_keys = {
            node.slice.value
            for node in ast.walk(panel_tree)
            if isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id == "person"
            and isinstance(node.slice, ast.Constant)
            and isinstance(node.slice.value, str)
        }
        self.assertTrue(
            {
                "name",
                "headline",
                "city",
                "languages",
                "skills",
                "availability",
                "joined",
                "rating",
                "status_label",
                "avatar_path",
                "avatar_seed",
            }
            <= member_field_keys
        )
        status_node = functions["localized_person_status"]
        expected_statuses = {
            "Request sent — waiting for a reply",
            "They'd like to connect with you",
            "Already in your contacts",
            "Request was declined — you can ask again",
            "You were contacts before",
            "Not connected yet",
        }
        status_literals = {
            node.value
            for node in ast.walk(status_node)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }
        self.assertTrue(expected_statuses <= status_literals)
        status_matches = [
            node
            for node in ast.walk(status_node)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "rx"
            and node.func.attr == "match"
        ]
        self.assertEqual(len(status_matches), 1)
        self.assertIsInstance(status_matches[0].args[0], ast.Name)
        self.assertEqual(status_matches[0].args[0].id, "status")
        self.assertIsInstance(status_matches[0].args[-1], ast.Name)
        self.assertEqual(status_matches[0].args[-1].id, "status")

        header_source = Path("app/components/header.py").read_text(
            encoding="utf-8"
        )
        header_tree = ast.parse(header_source)
        header_calls = [
            node for node in ast.walk(header_tree) if isinstance(node, ast.Call)
        ]
        template_calls = [
            node
            for node in header_calls
            if ast.unparse(node.func) == "ui_template"
        ]
        self.assertEqual(
            Counter(
                ast.literal_eval(node.args[0])
                for node in template_calls
                if isinstance(node.args[0], ast.Constant)
            ),
            Counter({"given {count}": 1, "received {count}": 1}),
        )
        ui_sources = Counter(
            ast.literal_eval(node.args[0])
            for node in ast.walk(header_tree)
            if isinstance(node, ast.Call)
            and ast.unparse(node.func) == "ui"
            and node.args
            and isinstance(node.args[0], ast.Constant)
        )
        self.assertEqual(ui_sources["Open section menu"], 2)
        self.assertEqual(ui_sources["Open profile details"], 2)
        self.assertEqual(ui_sources["Open messages"], 2)
        self.assertEqual(ui_sources["Go and Help — back to the map"], 4)
        self.assertEqual(ui_sources["Go and Help sections"], 1)
        self.assertEqual(ui_sources["Sign up & start helping"], 1)
        self.assertEqual(ui_sources["Your profile photo"], 1)
        self.assertIn('title=ui("Open section menu")', header_source)
        self.assertIn('aria_label=ui("Open section menu")', header_source)
        self.assertIn("alt=ui(BRAND_LOGO_ALT)", header_source)
        self.assertIn(
            'title=ui("Go and Help — back to the map")', header_source
        )
        self.assertIn(
            'aria_label=ui("Go and Help — back to the map")', header_source
        )
        self.assertIn('title=ui("Open messages")', header_source)
        self.assertIn('aria_label=ui("Open messages")', header_source)
        self.assertIn('title=ui("Open profile details")', header_source)
        self.assertIn('aria_label=ui("Open profile details")', header_source)
        self.assertIn('ui("Sign up & start helping")', header_source)
        self.assertIn("ProfileState.return_to_map", header_source)
        self.assertIn("member_avatar(", header_source)
        self.assertIn(
            'BRAND_LOGO_SRC = "/GO%20AND%20HELP%20LOGO.png"', header_source
        )
        self.assertIn('ui("Your profile photo")', header_source)

        utilities_source = Path("app/components/map_utilities.py").read_text(
            encoding="utf-8"
        )
        utilities_tree = ast.parse(utilities_source)
        delete_aria = [
            keyword.value
            for node in ast.walk(utilities_tree)
            if isinstance(node, ast.Call)
            for keyword in node.keywords
            if keyword.arg == "aria_label"
            and isinstance(keyword.value, ast.Call)
            and ast.unparse(keyword.value.func) == "ui"
            and keyword.value.args
            and isinstance(keyword.value.args[0], ast.Constant)
            and keyword.value.args[0].value
            in {
                "Delete notification",
                "Delete grouped requests in my field notification",
            }
        ]
        self.assertEqual(len(delete_aria), 2)
        self.assertEqual(
            {ast.literal_eval(node.args[0]) for node in delete_aria},
            {
                "Delete notification",
                "Delete grouped requests in my field notification",
            },
        )
        self.assertIn(
            'NotificationState.delete_notification(item["id"])',
            utilities_source,
        )
        self.assertIn("NotificationState.delete_field_group", utilities_source)
        self.assertIn('item["title"]', utilities_source)
        self.assertIn('item["actor_name"]', utilities_source)


if __name__ == "__main__":
    unittest.main()
