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


def test_canonical_url_html_builder():
    rendered = _render_layout(
        theme_canonical_url="https://www.example.com/en/latest/",
        builder="html",
        pagename="tutorial",
    )
    assert (
        '<link rel="canonical" '
        'href="https://www.example.com/en/latest/tutorial.html" />'
    ) in rendered


def test_canonical_url_dirhtml_builder():
    base = "https://www.example.com/en/latest/"
    cases = [
        ("index", base),
        ("tutorial", f"{base}tutorial/"),
        ("sub/index", f"{base}sub/"),
        ("sub/tutorial", f"{base}sub/tutorial/"),
    ]
    for pagename, expected_href in cases:
        rendered = _render_layout(
            theme_canonical_url=base,
            builder="dirhtml",
            pagename=pagename,
        )
        assert f'<link rel="canonical" href="{expected_href}" />' in rendered
