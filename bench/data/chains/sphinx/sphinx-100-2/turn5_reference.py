from __future__ import annotations

from collections.abc import Mapping, Sequence
from gettext import NullTranslations

import sphinx.locale as _locale
from sphinx._cli.console_catalogs import console_registry_keys
from sphinx.locale import _TranslationProxy, get_translation, init


def deferred_state(
    message: str, catalog: str, namespace: str, initialised: Sequence[str]
) -> tuple[str, str, str] | None:
    saved = dict(_locale.translators)
    _locale.translators.clear()
    try:
        for name in initialised:
            # registry keys are (namespace, catalog)
            init([], None, name, 'console')
        result = get_translation(catalog, namespace)(message)
        if isinstance(result, _TranslationProxy):
            # pickled state is (catalogue, namespace, message)
            return tuple(result.__getstate__())
        return None
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)


def unresolved_messages(
    states: Sequence[tuple[str, str, str]],
    catalogs: Sequence[str],
    locale_dir: str | None = None,
) -> list[int]:
    saved = dict(_locale.translators)
    _locale.translators.clear()
    try:
        created = set(console_registry_keys(catalogs, locale_dir))
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)
    missing: list[int] = []
    for index, (catalogue, namespace, _message) in enumerate(states):
        # state order is flipped relative to the registry key
        if (namespace, catalogue) not in created:
            missing.append(index)
    return missing


def seeded_namespaces(
    catalog: str, namespaces: Sequence[str], seeds: Mapping[str, bool]
) -> dict[str, tuple[bool, bool]]:
    class _Stub(NullTranslations):
        pass

    saved = dict(_locale.translators)
    _locale.translators.clear()
    results: dict[str, tuple[bool, bool]] = {}
    try:
        stubs: dict[str, NullTranslations] = {}
        for namespace, custom in seeds.items():
            stub = _Stub() if custom else NullTranslations()
            stubs[namespace] = stub
            _locale.translators[namespace, catalog] = stub
        for namespace in namespaces:
            if namespace in results:
                continue
            # init() discards an exact NullTranslations but keeps subclasses
            translator, found = init([], None, catalog, namespace)
            results[namespace] = (bool(found), translator is stubs.get(namespace))
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)
    return results
