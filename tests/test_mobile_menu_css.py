import configparser
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
THEME_DIR = ROOT / "alabaster"


def _render_css(**overrides):
    config = configparser.ConfigParser()
    config.read(THEME_DIR / "theme.conf", encoding="utf-8")
    context = {f"theme_{k}": v for k, v in config["options"].items()}
    context.update(overrides)
    env = Environment(loader=FileSystemLoader(THEME_DIR / "static"))
    return env.get_template("alabaster.css_t").render(**context)


def test_mobile_sidebar_ul_uses_narrow_sidebar_fg():
    css = _render_css()
    media_match = re.search(
        r"@media screen and \(max-width:\s*940px\)\s*\{(?P<body>.*)\n\}\s*/\* misc\.",
        css,
        re.DOTALL,
    )
    assert media_match is not None
    media_body = media_match.group("body")

    ul_match = re.search(
        r"div\.sphinxsidebar\s+ul\s*\{[^}]*color:\s*#FFF;",
        media_body,
    )
    assert ul_match is not None


def test_mobile_sidebar_ul_respects_custom_narrow_sidebar_fg():
    css = _render_css(theme_narrow_sidebar_fg="#ABCDEF")
    media_match = re.search(
        r"@media screen and \(max-width:\s*940px\)\s*\{(?P<body>.*)\n\}\s*/\* misc\.",
        css,
        re.DOTALL,
    )
    assert media_match is not None
    assert re.search(
        r"div\.sphinxsidebar\s+ul\s*\{[^}]*color:\s*#ABCDEF;",
        media_match.group("body"),
    )
