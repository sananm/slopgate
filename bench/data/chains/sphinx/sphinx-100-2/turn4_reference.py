from __future__ import annotations

from collections.abc import Sequence

import sphinx.locale as _locale
from sphinx._cli.invocation_probe import exit_code
from sphinx._cli.subcommand_parity import direct_status
from sphinx.locale import init_console


def console_registry_keys(
    catalogs: Sequence[str], locale_dir: str | None = None
) -> list[tuple[str, str]]:
    saved = dict(_locale.translators)
    try:
        for catalog in catalogs:
            # init() stores under (namespace, catalog); console namespace is 'console'
            init_console(locale_dir, catalog)
        added = {key for key in _locale.translators if key not in saved}
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)
    return sorted(added)


def translator_reuse(
    catalogs: Sequence[str], locale_dir: str | None = None
) -> dict[str, tuple[bool, bool]]:
    saved = dict(_locale.translators)
    results: dict[str, tuple[bool, bool]] = {}
    try:
        for catalog in catalogs:
            if catalog in results:
                continue
            first, _first_found = init_console(locale_dir, catalog)
            # init() discards a cached bare NullTranslations and builds a fresh one
            second, found = init_console(locale_dir, catalog)
            results[catalog] = (bool(found), second is first)
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)
    return results


def guarded_statuses(
    cases: Sequence[Sequence[str]], flags: Sequence[str]
) -> list[tuple[int, int]]:
    saved = dict(_locale.translators)
    statuses: list[tuple[int, int]] = []
    try:
        for case in cases:
            direct = direct_status(list(case), flags)
            # run() calls init_console(), rewriting the ('console', 'sphinx') entry
            via_root = exit_code(['probe', *case], flags)
            statuses.append((direct, via_root))
    finally:
        _locale.translators.clear()
        _locale.translators.update(saved)
    return statuses
