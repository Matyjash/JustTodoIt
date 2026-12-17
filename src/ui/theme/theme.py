from dataclasses import dataclass, field, fields


def _color(default: str, label: str) -> str:
    return field(default=default, metadata={"label": label})


@dataclass
class Theme:
    background_color: str = "#f0f0f0"
    surface_color: str = "white"
    text_color: str = "black"
    button_text_color: str = _color("white", "Button text and icons")
    lead_color: str = _color("#4CAF50", "Accent and title bar")
    accept_color: str = _color("#4CAF50", "Add and complete")
    decline_color: str = _color("#f44336", "Delete")
    neutral_color: str = _color("#9e9e9e", "Neutral buttons")
    border_color: str = "#EBEAEA"

    title_font_size: int = 14

    input_padding: str = "8px"
    input_border_radius: str = "4px"

    add_btn_padding: str = "8px 15px"

    list_border_radius: str = "4px"
    list_item_font_size: int = 10

    task_row_button_size: int = 20
    task_row_button_padding: int = 4
    task_row_button_border_radius: int = 2

    delete_btn_padding: str = "8px 15px"

    save_btn_padding: str = "8px 15px"


DEFAULT_THEME = Theme()
DEFAULT_THEME_NAME = "Default"
THEME_COLOR_FIELDS = {
    item.name: item.metadata.get("label", item.name.removesuffix("_color").replace("_", " ").capitalize())
    for item in fields(Theme)
    if item.name.endswith("_color")
}
