# The bench's whole environment: every converter, the renderer, the reference compiler
# and the fonts, at pinned versions. A run in this image matches CI's.
#
#   docker build -t typst-to-word-bench .
#   docker run --rm -v "$PWD:/bench" -w /bench typst-to-word-bench \
#     bench run --converter pandoc --cases tuning,probe --edit

ARG UBUNTU=24.04

FROM rust:1-bookworm AS rust-tools
ARG TYPLITE_VERSION=0.15.2
ARG TYP2DOCX_VERSION=0.8.0
RUN cargo install typlite --version "${TYPLITE_VERSION}" --locked --root /opt/typlite
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip python3-venv \
 && python3 -m venv /opt/maturin && /opt/maturin/bin/pip install "maturin>=1,<2" \
 && /opt/maturin/bin/pip download --no-deps --no-binary :all: "typ2docx==${TYP2DOCX_VERSION}" -d /tmp/src \
 && cd /tmp && tar xzf src/typ2docx-*.tar.gz \
 && cd typ2docx-* && /opt/maturin/bin/maturin build --release -i python3.11 --compatibility manylinux_2_28 --auditwheel skip -o /opt/wheels

FROM ubuntu:${UBUNTU}
ARG TYPLITE_VERSION=0.15.2
ARG TYP2DOCX_VERSION=0.8.0
ARG PANDOC_VERSION=3.10.1
ARG TYPST_VERSION=0.15.1
ARG NODE_MAJOR=22
ARG QUILLMARK_NPM=0.202.0
ARG QMDOCX_VERSION=1.0.0
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 TYPLITE_VERSION=${TYPLITE_VERSION} TYP2DOCX_VERSION=${TYP2DOCX_VERSION} QMDOCX_VERSION=${QMDOCX_VERSION}

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git xz-utils unzip zip rsync python3 python3-venv \
      libreoffice-writer-nogui libreoffice-math poppler-utils fontconfig \
      fonts-liberation fonts-crosextra-carlito fonts-crosextra-caladea fonts-dejavu-core \
      fonts-texgyre \
 && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://github.com/jgm/pandoc/releases/download/${PANDOC_VERSION}/pandoc-${PANDOC_VERSION}-1-amd64.deb" -o /tmp/pandoc.deb \
 && dpkg -i /tmp/pandoc.deb && rm /tmp/pandoc.deb

RUN curl -fsSL "https://github.com/typst/typst/releases/download/v${TYPST_VERSION}/typst-x86_64-unknown-linux-musl.tar.xz" \
    | tar xJ -C /usr/local/bin --strip-components=1 typst-x86_64-unknown-linux-musl/typst

RUN mkdir /tmp/qmdocx && curl -fsSL "https://github.com/birdorbs/quillmark/releases/download/quillmark-docx-v${QMDOCX_VERSION}/quillmark-docx-cli-x86_64-unknown-linux-musl-v${QMDOCX_VERSION}.tar.gz" \
    | tar xz -C /tmp/qmdocx && find /tmp/qmdocx -type f -name qmdocx -exec install -m 755 {} /usr/local/bin/qmdocx \; \
 && rm -rf /tmp/qmdocx && qmdocx --version

RUN curl -fsSL "https://deb.nodesource.com/setup_${NODE_MAJOR}.x" | bash - \
 && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/* \
 && npm install -g "quillmark@${QUILLMARK_NPM}"

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
COPY --from=rust-tools /opt/typlite/bin/typlite /usr/local/bin/typlite
COPY --from=rust-tools /opt/wheels /opt/wheels
RUN uv tool install --python 3.11 /opt/wheels/typ2docx-*.whl \
 && ln -s /root/.local/bin/typ2docx /usr/local/bin/typ2docx

# The bench's dependencies only: its code is the checkout mounted at /bench.
COPY pyproject.toml /opt/bench/pyproject.toml
RUN uv venv --python 3.12 /opt/venv \
 && VIRTUAL_ENV=/opt/venv uv pip install -r /opt/bench/pyproject.toml \
 && printf '#!/bin/sh\nexec python -m bench.cli "$@"\n' > /usr/local/bin/bench && chmod +x /usr/local/bin/bench
ENV PATH=/opt/venv/bin:$PATH PYTHONPATH=/bench BENCH_QUILLMARK_CMD=quillmark

WORKDIR /bench
