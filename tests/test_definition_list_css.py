import configparser
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
THEME_DIR = ROOT / "alabaster"


def _render_css():
    config = configparser.ConfigParser()
    config.read(THEME_DIR / "theme.conf", encoding="utf-8")
    context = {f"theme_{k}": v for k, v in config["options"].items()}
    env = Environment(loader=FileSystemLoader(THEME_DIR / "static"))
    return env.get_template("alabaster.css_t").render(**context)


def test_body_dt_matches_dd_line_height():
    css = _render_css()
    match = re.search(
        r"div\.body\s+p,\s*div\.body\s+dd,\s*div\.body\s+li[^{]*"
        r"\{\s*line-height:\s*1\.4em;\s*\}",
        css,
    )
    assert match is not None
    assert "div.body dt" in match.group(0)
