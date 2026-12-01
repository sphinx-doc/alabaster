import configparser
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


def _tobool(value):
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes", "on"}
    return bool(value)


def _render_layout(**overrides):
    config = configparser.ConfigParser()
    config.read(THEME_DIR / "theme.conf", encoding="utf-8")
    context = {f"theme_{k}": v for k, v in config["options"].items()}
    context.update(
        {
            "pagename": "index",
            "builder": "html",
            "pageurl": None,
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


def test_ga4_analytics_id_renders_gtag_snippet():
    rendered = _render_layout(theme_analytics_id="G-3ZFF0CWSJN")
    assert "https://www.googletagmanager.com/gtag/js?id=G-3ZFF0CWSJN" in rendered
    assert "gtag('config', 'G-3ZFF0CWSJN');" in rendered
    assert "google-analytics.com/ga.js" not in rendered


def test_legacy_ua_analytics_id_renders_ga_snippet():
    rendered = _render_layout(theme_analytics_id="UA-1234567-1")
    assert "_gaq.push(['_setAccount', 'UA-1234567-1']);" in rendered
    assert "google-analytics.com/ga.js" in rendered
    assert "googletagmanager.com/gtag/js" not in rendered
