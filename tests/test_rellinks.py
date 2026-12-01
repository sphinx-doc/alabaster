import configparser
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
THEME_DIR = ROOT / "alabaster"

BASIC_LAYOUT_STUB = (
    "{% block extrahead %}{% endblock %}"
    "{% block relbar1 %}{% endblock %}"
    "{% block relbar2 %}{% endblock %}"
    "{% block content %}{% block document %}{% block body %}{% endblock %}"
    "{% endblock %}{% endblock %}"
    "{% block footer %}{% endblock %}"
)


class _TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nav_classes = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if attr_map.get("id") is not None:
            self.ids.append(attr_map["id"])
        if tag == "nav":
            self.nav_classes.append((attr_map.get("class") or "").split())


def _tobool(value):
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes", "on"}
    return bool(value)


def _load_theme_context():
    config = configparser.ConfigParser()
    config.read(THEME_DIR / "theme.conf", encoding="utf-8")
    return {f"theme_{k}": v for k, v in config["options"].items()}


def _render_layout(**overrides):
    context = _load_theme_context()
    context.update(
        {
            "pagename": "page",
            "builder": "html",
            "pageurl": None,
            "render_sidebar": True,
            "prev": {"link": "prev.html", "title": "Prev"},
            "next": {"link": "next.html", "title": "Next"},
            "show_copyright": False,
            "show_sphinx": False,
            "show_source": False,
            "has_source": False,
            "sourcename": "",
            "copyright": "",
            "sphinx_version": "7.4.0",
            "alabaster_version": "1.0.0",
            "pathto": lambda uri, resource=False: uri,
            "_": lambda text: text,
            "sidebar": lambda: "",
        }
    )
    context.update(overrides)

    env = Environment(
        loader=ChoiceLoader(
            [
                DictLoader({"basic/layout.html": BASIC_LAYOUT_STUB}),
                FileSystemLoader(THEME_DIR),
            ]
        )
    )
    env.filters["tobool"] = _tobool
    return env.get_template("layout.html").render(**context)


def _render_css():
    context = _load_theme_context()
    env = Environment(loader=FileSystemLoader(THEME_DIR / "static"))
    return env.get_template("alabaster.css_t").render(**context)


def test_show_relbars_has_no_duplicate_ids():
    rendered = _render_layout(theme_show_relbars="true")
    parser = _TagCollector()
    parser.feed(rendered)
    assert len(parser.nav_classes) == 2

    duplicates = [
        elem_id for elem_id, count in Counter(parser.ids).items() if count > 1
    ]
    assert duplicates == []
    assert all("rellinks" in classes for classes in parser.nav_classes)


def test_css_styles_rellinks_class():
    css = _render_css()
    assert "nav.rellinks {" in css
    assert "nav.rellinks li+li:before {" in css
