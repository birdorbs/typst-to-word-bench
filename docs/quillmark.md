# Quillmark's dev loop

Quillmark uses the bench as its regression gate. Nothing here changes how other converters are scored. The field table runs `qmdocx`, the standalone command a Typst user installs; the `quillmark` converter below runs Quillmark's own CLI, quills and all, for the gate, on the same projects, fonts and reference as every other.

## Scoring a qmcli you built

```sh
cargo build -p quillmark-cli --release --manifest-path ../quillmark/Cargo.toml
bench run --converter quillmark --quillmark-repo ../quillmark --cases probe,#2658
bench run --converter quillmark --qmcli ../quillmark/target/release/qmcli --cases basic-report --out /tmp/one --no-gate
```

With `--qmcli` (or `--quillmark-repo`, which finds `target/release/qmcli`), qmcli renders; `quillmark adopt` from the npm CLI still makes each project a quill first. Without either, the npm CLI does both.

`bench run --converter quillmark` compares against `results/quillmark/baseline/<renderer>/results.json` when it exists, prints the change per case, and exits 1 when any case loses more than 2 points on any layer (`--threshold`, `--no-gate`).

`--cases` takes ids, splits (`tuning`, `heldout`, `probe`, `quillmark`), sources, issue numbers (`#2658`, issues in birdorbs/quillmark) or `all`. The `quillmark` split holds Quillmark's own fixture quills; it needs `--quillmark-repo`, runs only with this converter, and is never in a published table.

## Scoring a Quillmark branch in CI

Push a branch of this repository whose `QUILLMARK_REF` file names the Quillmark branch, tag or commit (a short sha is resolved through the GitHub API). The `quillmark-gate` job builds qmcli from it, runs the tuning, probe and quillmark cases with `--edit` on LibreOffice in the bench's image, gates against the committed baseline, and commits its results to the `ci-results` branch under `runs/<branch with / as ->/`:

```sh
git switch -c fix/2658 && echo my-quillmark-branch > QUILLMARK_REF
git commit -am "bench: score my-quillmark-branch" && git push -u origin fix/2658
# about 20 minutes later
git fetch origin ci-results && git show origin/ci-results:runs/fix-2658/compare.md
```

A `BENCH_CASES` file names other cases, such as `heldout`. A commit that touches only `results/`, `docs/` or `*.md`, or says `[skip ci]`, starts no run. A new push to the same branch cancels its running jobs.

## The held-out split

The held-out ten were scored once on Quillmark ae26c90, before any fix, in `results/quillmark/v40/heldout-baseline/` (metrics v40, under the old Quillmark-made reference). They are scored again only on a release. Only their summary by layer is shared with work that changes Quillmark, never their per-case detail, so no fix is shaped to one of them.

## Probes and issues

The `probe` cases in `cases/` each isolate a pattern a Quillmark Word export issue names, and their `issues` field names it. They are plain Typst and run for every converter; the issue numbers only say why each was written.

## Baselines

`results/quillmark/baseline/libreoffice/results.json` is Quillmark main at 16f063e (qmcli 0.150.0) under metrics v41, from CI. The gate compares against it. `results/quillmark/v40/` keeps the v40 scores of ae26c90, made before the reference moved to Typst's own compile, as a record; they gate nothing.
