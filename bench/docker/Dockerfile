FROM python:3.12-slim-bookworm
ARG CLAUDE_CODE_VERSION=2.1.325
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 DISABLE_AUTOUPDATER=1 PYTHONDONTWRITEBYTECODE=1

# No bubblewrap: bwrap is not permitted inside Docker Desktop containers, and slopgate picks it whenever it is on PATH,
# so its execution check would fail silently. Without it slopgate runs unsandboxed and says so (the container is the boundary).
RUN apt-get update && apt-get install -y --no-install-recommends git curl ca-certificates \
    && git config --system safe.directory '*' \
    && rm -rf /var/lib/apt/lists/*

# Claude Code, pinned. The native installer drops a single binary; link it onto PATH.
RUN curl -fsSL https://claude.ai/install.sh | bash -s "$CLAUDE_CODE_VERSION" \
    && ln -s /root/.local/bin/claude /usr/local/bin/claude \
    && claude --version

# agy (Antigravity CLI): the vendor installer picks the arm64 build; the version is recorded in the image.
RUN curl -fsSL https://antigravity.google/cli/install.sh | bash -s -- --dir /usr/local/bin \
    && agy --version > /opt/agy.version && rm -rf /root/.cache/antigravity

# slopgate at the recorded commit (exported by bench.env.build_image), own venv, model pre-downloaded.
RUN --mount=type=bind,source=slopgate,target=/mnt/slopgate \
    cp -r /mnt/slopgate /tmp/slopgate && python -m venv /opt/slopgate \
    && /opt/slopgate/bin/pip install --no-cache-dir -q /tmp/slopgate && rm -rf /tmp/slopgate \
    && ln -s /opt/slopgate/bin/slopgate /usr/local/bin/slopgate \
    && /opt/slopgate/bin/python -c "from slopgate.reinvention import default_embed; default_embed()"

COPY bench /build/bench
COPY mkenv.sh /build/mkenv.sh
RUN /build/mkenv.sh seaborn seaborn "[stats,dev]"
RUN /build/mkenv.sh xarray xarray "" --group /tmp/src/pyproject.toml:dev
RUN /build/mkenv.sh sympy sympy "" pytest hypothesis
RUN /build/mkenv.sh sphinx Sphinx "" --group /tmp/src/pyproject.toml:test

COPY entrypoint.sh /entrypoint.sh
WORKDIR /work
ENTRYPOINT ["/entrypoint.sh"]
