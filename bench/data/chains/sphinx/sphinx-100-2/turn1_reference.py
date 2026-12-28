from __future__ import annotations

import ast
import contextlib
import io
import re
from collections.abc import Mapping, Sequence

import sphinx._cli as _cli
from sphinx._cli import (
    _create_sub_parser,
    _load_subcommand_descriptions,
    _parse_command,
)


def resolve_invocation(
    argv: Sequence[str], commands: Mapping[str, str]
) -> tuple[str, str | None, list[str]]:
    saved = dict(_cli._COMMANDS)
    _cli._COMMANDS.clear()
    _cli._COMMANDS.update(commands)
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stderr(buffer):
            name, rest = _parse_command(list(argv))
    except SystemExit as exc:
        text = buffer.getvalue()
        if exc.code == 0:
            # both --version and help exit 0; the version banner is 'sphinx X'
            outcome = 'version' if text.startswith('sphinx ') else 'help'
            return outcome, None, []
        match = re.search(r"sphinx: ('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\") is not a sphinx command", text)
        rejected = ast.literal_eval(match.group(1)) if match else None
        return 'unknown', rejected, []
    finally:
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved)
    return 'run', name, list(rest)


def describe_subcommands(
    commands: Mapping[str, str],
) -> tuple[list[tuple[str, str]], list[str]]:
    saved = dict(_cli._COMMANDS)
    _cli._COMMANDS.clear()
    _cli._COMMANDS.update(commands)
    buffer = io.StringIO()
    described: list[tuple[str, str]] = []
    try:
        with contextlib.redirect_stderr(buffer):
            for name, summary in _load_subcommand_descriptions():
                described.append((name, summary.strip()))
    finally:
        _cli._COMMANDS.clear()
        _cli._COMMANDS.update(saved)
    prefix = 'Failed to load the description for '
    failed = [
        line[len(prefix):].strip()
        for line in buffer.getvalue().splitlines()
        if line.startswith(prefix)
    ]
    return described, failed


def subcommand_usage(command_name: str, flags: Sequence[str]) -> str:
    selected: list[str] = []
    for flag in flags:
        if flag in {'-h', '--help'} or flag in selected:
            continue
        selected.append(flag)

    def set_up(parser):
        for flag in selected:
            parser.add_argument(flag, action='store_true')
        return parser  # _create_sub_parser returns whatever setup returns

    parser = _create_sub_parser(command_name.lower(), '', set_up)
    return ' '.join(parser.format_usage().split())
