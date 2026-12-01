import json
import re

import reflex as rx
from reflex.vars.base import VarData

from app.interface_catalog_contact_feedback import (
    CONTACT_FEEDBACK_LITERAL_KEYS,
    CONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_catalog_message_media_feedback import (
    MESSAGE_MEDIA_FEEDBACK_KEYS,
)
from app.interface_i18n import ui


def _contact_template_regex(source: str) -> str:
    escaped = re.escape(source)
    slot = "name" if "{name}" in source else "limit"
    capture = r"([\s\S]*)" if slot == "name" else r"(\d+)"
    escaped = escaped.replace(re.escape(f"{{{slot}}}"), capture, 1)
    return f"^{escaped}$"


def contact_feedback(message: rx.Var[str] | str) -> rx.Var[str]:
    source = rx.Var.create(message).to(str)
    exact = ui(source).to(str)
    localized_templates = [
        ui(template).to(str) for template in CONTACT_FEEDBACK_TEMPLATE_KEYS
    ]
    patterns = [
        (template, _contact_template_regex(template))
        for template in CONTACT_FEEDBACK_TEMPLATE_KEYS
    ]
    branches = []
    for index, (template, pattern) in enumerate(patterns):
        slot = "name" if "{name}" in template else "limit"
        values = "{" + f"{json.dumps(slot)}: match[1]" + "}"
        localized = localized_templates[index]
        branches.append(
            f"((match = new RegExp({json.dumps(pattern)}).exec(source))"
            f" ? {localized}.replace(/\\{{(name|limit)\\}}/g, "
            f"(_token, slot) => Object.prototype.hasOwnProperty.call({values}, slot) ? {values}[slot] : _token) : null)"
        )
    literal_keys = json.dumps(
        (*CONTACT_FEEDBACK_LITERAL_KEYS, *MESSAGE_MEDIA_FEEDBACK_KEYS),
        ensure_ascii=False,
    )
    expression = (
        "(() => { const source = "
        f"{source}; let match; const translated = "
        + " ?? ".join(branches)
        + f"; if (translated !== null) return translated; "
        f"if ({literal_keys}.includes(source)) return {exact}; "
        "return source; })()"
    )
    data = VarData.merge(
        source._get_all_var_data(),
        exact._get_all_var_data(),
        *(template._get_all_var_data() for template in localized_templates),
    )
    return rx.Var(_js_expr=expression, _var_type=str, _var_data=data).to(str)
