# Sphinx configuration. Layout, theme and settings follow the AthenaK VET radiation documentation
# (athenak-vet-docs), itself modelled on the IAS AthenaK documentation
# (https://github.com/IAS-Astrophysics/athenak-docs).
from __future__ import annotations

project = "AthenaK GCM"
author = "Jing-Ze Ma with Claude Opus 5.5, and AthenaK contributors"
copyright = "2026, Jing-Ze Ma with Claude Opus 5.5, and AthenaK contributors"
release = "c3ee3a77c"

extensions = [
    "sphinx.ext.mathjax",
    "sphinx.ext.extlinks",
]

# every code statement cites the production commit of the dhj runs (dhjF binary)
CODE_SHA = "c3ee3a77c62dd669b293b1a63555517342ad6312"
CODE_URL = "https://github.com/jing-ze-ma/athenak/blob/" + CODE_SHA
# usage: :src:`deep_hot_jupiter_rt.cpp:120 <src/pgen/deep_hot_jupiter_rt.cpp#L120>`
extlinks = {"src": (CODE_URL + "/%s", "%s")}

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "furo"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_title = "AthenaK GCM documentation"

html_theme_options = {
    "footer_icons": [
        {
            "name": "Code on GitHub",
            "url": "https://github.com/jing-ze-ma/athenak/tree/" + CODE_SHA,
            "html": "Code: github.com/jing-ze-ma/athenak @ c3ee3a77c",
            "class": "",
        },
    ],
}

linkcheck_ignore = [r"https?://"]
