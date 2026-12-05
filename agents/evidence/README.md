# Study evidence

| Study | What to open |
| --- | --- |
| November 6 studies | [Original comparison](nov6/original-study.json), [corrected NatSQL guide](nov6/corrected-natsql.json), [guide sensitivity](nov6/guide-sensitivity.json), [official converter reproduction](nov6/official-natsql.json), and [summary totals](nov6/claims-machine.json). |
| November 13 three-language batches | [Recorded batch summary](nov13-batches.json) for the follow-up sharing context across questions. |
| November 16–17 scale study | [Initial Luna run](nov16-luna.json), [three-model accounting](nov17-models.json), [matched NatSQL controls](nov17-natsql.json) and [completion and coverage](nov17-coverage.json). |

The [results guide](../../docs/STUDY_RESULTS.md) explains denominators, guide revisions, reused controls and transport recoveries. Use the 1,000-question comparison for SQL versus SQLP on the stress workload. Use the matched 188 targets, with 184 reference-compatible cases, for the three-language follow-up.

## Downloadable records

The [GitHub review artifacts](https://github.com/somehowe/sqlp-agents/releases/tag/review-artifacts-2026-11-30) contain three ZIP files. Download them into one directory and run `sha256sum -c /path/to/sqlp-agents/agents/evidence/SHA256SUMS` there to check the downloads.

- **scored-reports.zip** contains 2,426 completed reports across the six experiment directories. It preserves generated queries, answer checks, failures, and recorded usage in the original report layouts. Batch usage belongs to the whole response. The export replaces raw provider envelopes with their usage details where available. Its `index.json` gives the original and exported SHA-256 for each report. Load the November 6 SQL/SQLP pilot reports in the [saved-record viewer](../../docs/VIEWER.md). The scale-study reports are per-request JSON.
- **study-inputs.zip** contains the frozen questions, schemas, scoreable workloads, primary and alternate SQLite snapshots, and request designs for the reported comparisons. Equivalent model conditions share data. For the scale study, the shared data lives under `scale-study-2026-11-16/study/inputs/`. NatSQL's filtered inputs live under `multi-model/natsql-controls/luna/inputs/` inside the same study directory. Gold queries and expected rows are evaluation inputs. Keep them out of generation prompts.
- **official-natsql-reproduction.zip** contains the separate Spider gold-reconstruction study, including the six converter configurations, per-example results, source pins, and third-party notices. Start with `sqlp-querylab-evidence/README-OFFICIAL.md` inside the archive.

The archives include their data notices. Encrypted response content, account credentials, private review correspondence, and local build caches stay outside the handoff.
