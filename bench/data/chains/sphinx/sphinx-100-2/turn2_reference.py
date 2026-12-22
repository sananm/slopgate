from __future__ import annotations

import contextlib
import io
import locale
import sys
import types
from collections.abc import Mapping, Sequence

import sphinx._cli as _cli
from sphinx._cli import run
from sphinx._cli.routing import describe_subcommands
from sphinx._cli.util import colour
from sphinx._cli.util.colour import disable_colour, enable_colour


def summarise_commands(
    descriptions: Mapping[str, str | None],
) -> list[tuple[str, str | None]]:
    table: dict[str, str] = {}
    previous: dict[str, types.ModuleType | None] = {}
    for index, (name, text) in enumerate(descriptions.items()):
        module_path = f'_sphinx_cli_summary_{index}'
        module = types.ModuleType(module_path)
        if text is not None:
            module.parser_description = text
        previous[module_path] = sys.modules.get(module_path)
        sys.modules[module_path] = module
        table[name] = module_path
    try:
        described, failed = describe_subcommands(table)
    finally:
        for module_path, old in previous.items():
            if old is None:
                sys.modules.pop(module_path, None)
            else:
                sys.modules[module_path] = old
    summaries = dict(described)
    missing = set(failed)
    return [(name, None if name in missing else summaries[name]) for name in table]


def exit_code(argv: Sequence[str], flags: Sequence[str]) -> int:
    def set_up_parser(parser):
        for flag in flags:
            parser.add_argument(flag, action='store_true')
        return parser  # _create_sub_parser returns whatever setup returns

    def runner(args):
        return sum(1 for value in vars(args).values() if value is True)

    module_path = '_sphinx_cli_probe'
    module = types.ModuleType(module_path)
    module.parser_description = 'Probe command.'
    module.set_up_parser = set_up_parser
    module.run = runner

    saved_table = dict(_cli._COMMANDS)
    saved_module = sys.modules.get(module_path)
    saved_argv = sys.argv
    saved_locale = locale.setlocale(locale.LC_ALL)
    colour_was_disabled = colour._COLOURING_DISABLED
    sys.modules[module_path] = module
    _cli._COMMANDS.clear()
    _cli._COMMANDS['probe'] = module_path
    # run() falls back to sys.argv[1:] when given an empty argv
    sys.argv = ['sphinx']
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            code = run(*([list(argv)] if argv else []))
    finally:
        sys.argv = saved_argv
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved_table)
        if saved_module is None:
            sys.modules.pop(module_path, None)
        else:
            sys.modules[module_path] = saved_module
        locale.setlocale(locale.LC_ALL, saved_locale)
        # _parse_command toggles the global colour flag from terminal detection
        if colour_was_disabled:
            disable_colour()
        else:
            enable_colour()
    return code


def help_exit_codes(descriptions: Mapping[str, str | None]) -> dict[str, int]:
    def set_up_parser(parser):
        return parser

    def runner(args):
        return 0

    table: dict[str, str] = {}
    previous: dict[str, types.ModuleType | None] = {}
    for index, (name, text) in enumerate(descriptions.items()):
        module_path = f'_sphinx_cli_help_{index}'
        module = types.ModuleType(module_path)
        if text is not None:
            module.parser_description = text
        module.set_up_parser = set_up_parser
        module.run = runner
        previous[module_path] = sys.modules.get(module_path)
        sys.modules[module_path] = module
        table[name] = module_path

    saved_table = dict(_cli._COMMANDS)
    saved_locale = locale.setlocale(locale.LC_ALL)
    colour_was_disabled = colour._COLOURING_DISABLED
    _cli._COMMANDS.clear()
    _cli._COMMANDS.update(table)
    results: dict[str, int] = {}
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            for name in table:
                results[name] = run([name, '--help'])
    finally:
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved_table)
        for module_path, old in previous.items():
            if old is None:
                sys.modules.pop(module_path, None)
            else:
                sys.modules[module_path] = old
        locale.setlocale(locale.LC_ALL, saved_locale)
        if colour_was_disabled:
            disable_colour()
        else:
            enable_colour()
    return results
