import json

import reflex as rx
from reflex.vars.base import VarData

from app.interface_catalog_message_media_feedback import (
    MESSAGE_MEDIA_FEEDBACK_KEYS,
)
from app.interface_i18n import ui


def message_media_feedback(message: rx.Var[str] | str) -> rx.Var[str]:
    source = rx.Var.create(message).to(str)
    exact = ui(source).to(str)
    literal_keys = json.dumps(MESSAGE_MEDIA_FEEDBACK_KEYS, ensure_ascii=False)
    expression = (
        "(() => { const source = "
        f"{source}; if ({literal_keys}.includes(source)) return {exact}; "
        "return source; })()"
    )
    data = VarData.merge(
        source._get_all_var_data(),
        exact._get_all_var_data(),
    )
    return rx.Var(_js_expr=expression, _var_type=str, _var_data=data).to(str)
