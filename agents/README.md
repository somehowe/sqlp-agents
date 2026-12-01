# Teammate handoff

Start with **SQLP QueryLab: Inspecting the Cost and Correctness of Model-Generated Queries**. This is the four-page November 6 working draft, including its references. The November 13–17 experiments came later. [Read the paper](paper/paper.pdf) · [Edit the TeX](paper/paper.tex) · [Read the follow-up results](../docs/STUDY_RESULTS.md)

## Build the paper

The [paper directory](paper/) contains the bibliography, results table, plotted figure and three Path Studio screenshots. From the repository root, with pdfLaTeX, BibTeX, IEEEtran and latexmk installed, run

```sh
mkdir -p build/paper
(cd agents/paper && latexmk -pdf -halt-on-error -outdir=../../build/paper paper.tex)
pdfinfo build/paper/paper.pdf
```

The rebuilt PDF should have four pages. To edit in Overleaf, upload the contents of `agents/paper/` with its subdirectories and select `paper.tex` as the main document.

To regenerate the table and chart, the [generator](paper/build_results.py) reads the four [saved study summaries](paper/inputs/). The following commands reproduce the archived `results.tex`, figure PDF and [claim totals](paper/claims-machine.json) with Python 3.12 on Linux.

```sh
python3.12 -m venv build/paper-env
build/paper-env/bin/pip install -r agents/paper/plot-requirements.txt
build/paper-env/bin/python agents/paper/build_results.py
```

## Run the demo shown in the paper

From the repository root, run

```sh
make -j2
python3 -m tools.demo_server --bundle agents/demo/bundle.json --port 8765
```

Open `http://127.0.0.1:8765/`. The bundle includes all six SQLite snapshots and the recorded measurements. It runs offline without credentials. The two Chinook snapshots use Luis Rocha's sample data. [Captioned walkthrough (2m 12s)](demo/walkthrough.mp4) · [Demo controls](../docs/DEMO_LAB.md) · [Chinook license](../examples/chinook/LICENSE.txt)

1. In the Canadian-author/Danish-publisher scenario, select `w.paper.publisher.country`. Its two joins lead to a different university alias than the author's affiliation. Replace that path with `w.author.university.country` and run the edit. The two answer rows disappear.
2. In the recorded album-title scenario, switch to **Another album shares a title**. The saved query returns two rows against three expected. Removing `DISTINCT` restores the missing duplicate.
3. In the recorded measurements, compare Sol's JSON batches of one and twelve. SQLP uses more total tokens at one and fewer at twelve. Changing presets leaves the current query intact.

## Review the evidence

The [evidence index](evidence/README.md) maps each study to its protocols, downloadable scored reports, and inputs. The [ARM and SQLP references](references/README.md) identify Enamul Haque's foundational work. Use the [project context](../docs/AGENTS.md) for the compiler contracts and [root README](../README.md) for build requirements and test commands.

For teammate review, check the intended relationship and duplicate rule against the question text, then compare the expected rows on both snapshots. Human interpretation review is still pending. The thirty reserved Chinook questions remain unrun, and Astra's wider public SQL run has partial coverage. The named authors still need to confirm the manuscript and affiliations before submission.
