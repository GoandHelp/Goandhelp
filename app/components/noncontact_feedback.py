import json
import re

import reflex as rx
from reflex.vars.base import VarData

from app.interface_catalog_noncontact_feedback import (
    NONCONTACT_FEEDBACK_LITERAL_KEYS,
    NONCONTACT_FEEDBACK_TEMPLATE_KEYS,
)
from app.interface_catalog_message_media_feedback import (
    MESSAGE_MEDIA_FEEDBACK_KEYS,
)
from app.interface_i18n import ui


def _template_regex(source: str) -> str:
    escaped = re.escape(source)
    escaped = escaped.replace(re.escape("{limit}"), r"([0-9]+)", 1)
    return f"^{escaped}$"


def noncontact_feedback(message: rx.Var[str] | str) -> rx.Var[str]:
    source = rx.Var.create(message).to(str)
    exact = ui(source).to(str)
    template = NONCONTACT_FEEDBACK_TEMPLATE_KEYS[0]
    localized_template = ui(template).to(str)
    pattern = _template_regex(template)
    literal_keys = json.dumps(
        (*NONCONTACT_FEEDBACK_LITERAL_KEYS, *MESSAGE_MEDIA_FEEDBACK_KEYS),
        ensure_ascii=False,
    )
    expression = (
        "(() => { const source = "
        f"{source}; const match = new RegExp({json.dumps(pattern)}).exec(source); "
        f"if (match) return {localized_template}.replace(/\\{{limit\\}}/g, () => match[1]); "
        f"if ({literal_keys}.includes(source)) return {exact}; "
        "return source; })()"
    )
    data = VarData.merge(
        source._get_all_var_data(),
        exact._get_all_var_data(),
        localized_template._get_all_var_data(),
    )
    return rx.Var(_js_expr=expression, _var_type=str, _var_data=data).to(str)
