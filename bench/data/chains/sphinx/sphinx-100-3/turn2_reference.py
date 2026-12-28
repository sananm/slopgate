from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.core import publish_doctree

from sphinx.ext.autosectionlabel import register_sections_as_label
from sphinx.ext.sectionlabels import section_label_names
from sphinx.util.nodes import split_explicit_title


def registered_labels(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> dict[str, tuple[str, str, str]]:
    domain = SimpleNamespace(labels={}, anonlabels={})
    current = SimpleNamespace(docname='')
    env = SimpleNamespace(
        domains=SimpleNamespace(standard_domain=domain),
        current_document=current,
        doc2path=lambda docname: docname,
    )
    config = SimpleNamespace(
        autosectionlabel_maxdepth=maxdepth,
        autosectionlabel_prefix_document=prefix_document,
    )
    app = SimpleNamespace(env=env, config=config)
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        current.docname = docname
        register_sections_as_label(app, doctree)
    return {name: tuple(value) for name, value in domain.labels.items()}


def missing_ref_targets(
    sources: dict[str, str],
    targets: list[str],
    prefix_document: bool = False,
    maxdepth: int = 0,
) -> list[str]:
    known: set[str] = set()
    for docname, text in sources.items():
        known.update(section_label_names(text, docname, prefix_document, maxdepth))
    missing: list[str] = []
    for raw in targets:
        _has_title, _title, target = split_explicit_title(raw)
        key = nodes.fully_normalize_name(target)
        if key in known or raw in missing:
            continue
        missing.append(raw)
    return missing


def overridden_labels(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> list[tuple[str, str, str]]:
    domain = SimpleNamespace(labels={}, anonlabels={})
    current = SimpleNamespace(docname='')
    env = SimpleNamespace(
        domains=SimpleNamespace(standard_domain=domain),
        current_document=current,
        doc2path=lambda docname: docname,
    )
    config = SimpleNamespace(
        autosectionlabel_maxdepth=maxdepth,
        autosectionlabel_prefix_document=prefix_document,
    )
    app = SimpleNamespace(env=env, config=config)
    events: list[tuple[str, str, str]] = []
    for docname, text in sources.items():
        before = {name: value[0] for name, value in domain.labels.items()}
        seen_here: set[str] = set()
        for name in section_label_names(text, docname, prefix_document, maxdepth):
            if name in seen_here:
                events.append((name, docname, docname))
            elif name in before:
                events.append((name, before[name], docname))
            seen_here.add(name)
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        current.docname = docname
        register_sections_as_label(app, doctree)
    return events