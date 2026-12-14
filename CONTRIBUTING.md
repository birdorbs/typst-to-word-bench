# Contributing

The bench is only worth trusting if the people who build converters can check it. Three kinds of contribution help most.

## Add or fix a converter

A converter is a class in [`bench/converters.py`](bench/converters.py) with a name, a `version()` and a `convert(project, entry, docx, log, env)`. It gets a fresh copy of the case's Typst project, the entry file's name, and the environment from [`bench/env.py`](bench/env.py): Typst's package directories pointing at `corpus/packages`, `TYPST_FONT_PATHS` and a fontconfig file with the corpus's fonts, and `SOURCE_DATE_EPOCH` for the bench's fixed date. It runs the tool with its default settings and writes one .docx.

To try one without writing a class:

```sh
bench run --converter 'cmd:mytool {entry} -o {docx}' --cases probe --edit
```

Then add the class, install the tool at a pinned version in the [`Dockerfile`](Dockerfile), and add it to the `field` matrix in [`.github/workflows/bench.yml`](.github/workflows/bench.yml). If the bench runs your tool in a way you would not recommend to a user, say so in an issue: the settings it uses are the ones a user would get by default, and the adapter is yours to correct.

## Challenge a metric

Each layer is described in [`docs/method.md`](docs/method.md), with its code in `bench/metrics/`. If a score rewards or punishes something a Word user would not notice, open an issue with the case and the pages. A metric change bumps `METRICS_VERSION` in `bench/run.py`, and CI lists every case and layer it moves before it is merged.

## Propose a case

A Universe case is one entry in [`corpus/corpus.toml`](corpus/corpus.toml): an id, the package, and `split = "tuning"`. CI pins its version and lays it out under `corpus/projects/`. Prefer a template that shows a kind of document the corpus lacks. The held-out split is closed: it was drawn by hash before any result was published, and no case moves into it.

A probe is a small project in `cases/<id>/main.typ` that isolates one pattern, with `source = "local"` and `split = "probe"`.

## Running locally

The image is the reference environment:

```sh
docker build -t typst-to-word-bench .
docker run --rm -v "$PWD:/bench" -w /bench typst-to-word-bench bench run --converter pandoc --cases probe --edit
```

Without Docker, `uv venv && uv pip install -e .` installs the bench; you then need LibreOffice with its Math module, poppler, and each converter you run on `PATH`. Scores from another LibreOffice or other system fonts differ from CI's.

`python -m pytest tests` runs the unit tests of the layout layers.
