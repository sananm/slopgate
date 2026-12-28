from __future__ import annotations

import contextlib
import io
import locale
import sys
import types
from collections.abc import Mapping, Sequence

import sphinx._cli as _cli
from sphinx._cli import _create_sub_parser, _load_subcommand, run
from sphinx._cli.invocation_probe import exit_code
from sphinx._cli.util import colour
from sphinx._cli.util.colour import disable_colour, enable_colour


def direct_status(argv: Sequence[str], flags: Sequence[str]) -> int:
    def set_up_parser(parser):
        for flag in flags:
            parser.add_argument(flag, action='store_true')
        return parser

    def runner(args):
        return sum(1 for value in vars(args).values() if value is True)

    module_path = '_sphinx_cli_direct'
    module = types.ModuleType(module_path)
    module.parser_description = 'Probe command.'
    module.set_up_parser = set_up_parser
    module.run = runner

    saved_table = dict(_cli._COMMANDS)
    saved_module = sys.modules.get(module_path)
    sys.modules[module_path] = module
    _cli._COMMANDS.clear()
    _cli._COMMANDS['probe'] = module_path
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            description, set_up, run_fn = _load_subcommand('probe')
            parser = _create_sub_parser('probe', description, set_up)
            try:
                return run_fn(parser.parse_args(list(argv)))
            except SystemExit as exc:
                return exc.code
    finally:
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved_table)
        if saved_module is None:
            sys.modules.pop(module_path, None)
        else:
            sys.modules[module_path] = saved_module


def entry_mismatches(
    cases: Sequence[Sequence[str]], flags: Sequence[str]
) -> list[tuple[int, int, int]]:
    mismatches: list[tuple[int, int, int]] = []
    for index, case in enumerate(cases):
        direct = direct_status(case, flags)
        via_root = exit_code(['probe', *case], flags)
        if direct != via_root:
            mismatches.append((index, direct, via_root))
    return mismatches


def loader_failures(
    commands: Mapping[str, str], names: Sequence[str]
) -> list[tuple[str | None, int]]:
    saved_table = dict(_cli._COMMANDS)
    saved_locale = locale.setlocale(locale.LC_ALL)
    colour_was_disabled = colour._COLOURING_DISABLED
    _cli._COMMANDS.clear()
    _cli._COMMANDS.update(commands)
    results: list[tuple[str | None, int]] = []
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            for name in names:
                try:
                    _load_subcommand(name)
                except Exception as exc:  # loader does not normalise names
                    failure = type(exc).__name__
                else:
                    failure = None
                results.append((failure, run([name])))
    finally:
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved_table)
        locale.setlocale(locale.LC_ALL, saved_locale)
        if colour_was_disabled:
            disable_colour()
        else:
            enable_colour()
    return results
