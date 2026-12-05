# Teammate handoff

## Run the recorded demo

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

For teammate review, check the intended relationship and duplicate rule against the question text, then compare the expected rows on both snapshots. Human interpretation review is still pending. The thirty reserved Chinook questions remain unrun, and Astra's wider public SQL run has partial coverage.
