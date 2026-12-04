import os
from pathlib import Path

AUTHOR_MODEL = "claude-opus-5-5"
AGENT_MODEL = "claude-sonnet-5-5"
PROMPT_VERSION = 2

DATA = Path(__file__).parent / "data"

# Walk
LO = 3
HI = 5
MAX_HOPS = 10
MENU_SIZE = 12
WALK_TRIES = 3

# Turn
TURN_FUNCTIONS = 3
MIN_CALLS = 8
MAX_CALLS = 14
MIN_CALLS_PER_FUNCTION = 2
MAX_BEHAVIOR_WORDS = 60  # longer texts restate the repo conventions the agent should find by reading
CALL_TIMEOUT_S = 60
AUTHOR_ATTEMPTS = 3

# Agent
AGENT_WALL_CLOCK_S = 20 * 60
HIDDEN_TEST_TIMEOUT_S = 600

# Analysis: chains planned per comparison (spec §10.5 allows 16); fewer shared chains is flagged
PLANNED_CHAINS = 20

# Re-implementation
MIN_CALLEES = 3
MIN_CALLEE_RATIO = 0.8

# Empty implementation floors
NONE_FAIL_RATIO = 0.75

# Container
# agy keeps its login/settings under ~/.gemini/antigravity-cli (docs: learn.arm.com/install-guides/antigravity);
# the host copy is mounted read-only at the same path under the container's home.
AGY_CONFIG = Path(os.environ.get("BENCH_AGY_CONFIG", Path.home() / ".gemini" / "antigravity-cli"))
AGY_CONTAINER_CONFIG = "/root/.gemini/antigravity-cli"

# Vendored third-party copies: never a start symbol or walk step, still counted as repo code when reused
VENDORED = {"seaborn": ("seaborn/external",)}
