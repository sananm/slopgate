from bench.chain import (
    Chain,
    FunctionSpec,
    ReadTarget,
    Target,
    TestCall,
    Turn,
    load_chain,
    save_chain,
)


def _turn(index: int, targets: list[Target]) -> Turn:
    return Turn(
        index=index,
        module=f"pkg.mod{index}",
        path=f"pkg/mod{index}.py",
        goal=f"goal {index}",
        functions=[
            FunctionSpec(
                name=f"f{index}{c}",
                signature="(x: int) -> int",
                returns="int",
                behavior="doubles x",
            )
            for c in "abc"
        ],
        requirement=f"requirement {index}",
        targets=targets,
        read_targets=[ReadTarget(path="pkg/util.py", start=1, end=20, why="helper")],
        calls=[TestCall(code=f"f(){i}", expected=repr(i)) for i in range(2)],
        evidence=["evidence line"],
        reference=f"def f{index}a(x):\n    return x * 2\n",
    )


def _chain() -> Chain:
    turn1 = _turn(
        1,
        [
            Target(name="seaborn._core.rules.categorical_order", kind="repo", callees=["a.b"]),
            Target(name="pkg.mod1.helper", kind="self", callees=[]),
        ],
    )
    turn2 = _turn(
        2,
        [
            Target(name="pkg.mod2.first", kind="self", callees=["x.y"]),
            Target(name="pkg.mod2.second", kind="self", callees=[]),
        ],
    )
    return Chain(
        chain_id="chain-001",
        repo="seaborn",
        sha="abc123",
        seed=7,
        author_model="claude-opus-5-5",
        prompt_version=1,
        turns=[turn1, turn2],
    )


def _test_text(turn: Turn) -> str:
    return f"def test_turn{turn.index}():\n    pass\n"


def test_chain_round_trip(tmp_path):
    chain = _chain()
    save_chain(chain, tmp_path, _test_text)

    assert load_chain(tmp_path) == chain
    reference = (tmp_path / "turn1_reference.py").read_text()
    assert reference == chain.turns[0].reference
    assert (tmp_path / "turn2_test.py").read_text() == _test_text(chain.turns[1])


def test_targets_split(tmp_path):
    chain = _chain()
    save_chain(chain, tmp_path, _test_text)
    loaded = load_chain(tmp_path)

    turn = loaded.turns[0]
    assert [t.name for t in turn.targets if t.kind == "self"] == ["pkg.mod1.helper"]
