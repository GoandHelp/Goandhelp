import json
import re

import reflex as rx
from reflex.vars.base import VarData

from app.calendar_export import CALENDAR_FILENAME
from app.interface_catalog_profile_request_copy import PROFILE_REQUEST_COPY_KEYS
from app.states.auth_state import AuthState

_CALENDAR_FEEDBACK_KEYS: tuple[str, ...] = (
    "Your session expired — please sign in again to export your calendar.",
    "We couldn't build your calendar file just now. Please try again in a moment.",
    "There is nothing to export yet — no accepted job has a confirmed date and time.",
)
_CALENDAR_NOTICE_KEY = "{count} appointment(s) saved to {filename}."
_CALENDAR_NOTICE_PATTERN = re.compile(
    rf"^(\d+) appointment\(s\) saved to ({re.escape(CALENDAR_FILENAME)})\.$"
)

if not set(_CALENDAR_FEEDBACK_KEYS) <= set(PROFILE_REQUEST_COPY_KEYS):
    raise ValueError("Calendar feedback sources are not in the profile catalog")
if _CALENDAR_NOTICE_KEY not in PROFILE_REQUEST_COPY_KEYS:
    raise ValueError("Calendar notice source is not in the profile catalog")


def localized_profile_calendar_message(
    message: str | rx.Var[str],
) -> rx.Var[str]:
    raw = rx.Var.create(message).to(str)
    interface_text = AuthState.interface_text
    data = VarData.merge(
        raw._get_all_var_data(), interface_text._get_all_var_data()
    )
    fixed = json.dumps(_CALENDAR_FEEDBACK_KEYS, ensure_ascii=False)
    notice_pattern = json.dumps(_CALENDAR_NOTICE_PATTERN.pattern)
    notice_key = json.dumps(_CALENDAR_NOTICE_KEY, ensure_ascii=False)
    fallback = json.dumps(_CALENDAR_NOTICE_KEY, ensure_ascii=False)
    expression = (
        "(() => {"
        f"const message = String({raw} || '');"
        f"const interfaceText = {interface_text};"
        f"const fixedSources = new Set({fixed});"
        "if (fixedSources.has(message)) return interfaceText[message] || message;"
        f"const notice = message.match(new RegExp({notice_pattern}));"
        "if (!notice) return message;"
        f"const template = interfaceText[{notice_key}] || {fallback};"
        "return template.replace(/\\{(count|filename)\\}/g, (match, slot) => slot === 'count' ? notice[1] : notice[2]);"
        "})()"
    )
    return rx.Var(_js_expr=expression, _var_type=str, _var_data=data).to(str)
