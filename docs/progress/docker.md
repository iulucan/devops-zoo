# Docker · My Learning Progress

[All learning progress](README.md) · [Start practicing](../../docker/exercises/README.md) · [Record a session](automation.md) · [Scoring guide](recording.md) · [Source data](sessions.json) · [All projects](../../PROJECT_INDEX.md)

![Personal learning overview; exact values follow in the tables](assets/overview.svg)

> **Personal learning, measured honestly.** These are self-assessments supplied by iulucan. Authored lessons, GitHub contributions and successful CI runs do not award points.

## At a glance

**No personal assessment recorded yet.** The charts intentionally start empty. This means “not measured”, not “failed” or “completed”.

## Docker · topic map

![Ten Docker stations, with separate knowledge and hands-on columns](assets/topics.svg)

| Station | Points | Questions assessed | Mini challenge |
| --- | --- | --- | --- |
| [01 · Architecture](../../docker/exercises/01-architecture.md) | Not assessed | 0/5 | Not run |
| [02 · Lifecycle](../../docker/exercises/02-lifecycle.md) | Not assessed | 0/5 | Not run |
| [03 · Images/cache](../../docker/exercises/03-images-and-cache.md) | Not assessed | 0/5 | Not run |
| [04 · Dockerfiles](../../docker/exercises/04-dockerfiles.md) | Not assessed | 0/5 | Not run |
| [05 · Networking](../../docker/exercises/05-networking.md) | Not assessed | 0/5 | Not run |
| [06 · Storage](../../docker/exercises/06-storage.md) | Not assessed | 0/5 | Not run |
| [07 · Compose](../../docker/exercises/07-compose.md) | Not assessed | 0/5 | Not run |
| [08 · Registries](../../docker/exercises/08-registries.md) | Not assessed | 0/5 | Not run |
| [09 · Security](../../docker/exercises/09-security.md) | Not assessed | 0/5 | Not run |
| [10 · Troubleshooting](../../docker/exercises/10-troubleshooting.md) | Not assessed | 0/5 | Not run |

**Read both columns:** 6/10 points with 3/5 questions assessed means two questions remain unmeasured. It is not a 60% score on a completed station. Practice states are independent of question scores.

## Your practice history

![Learning points over the latest twelve snapshots; coverage is printed under each date](assets/history.svg)

| Date | Session | Points / 100 | Questions / 50 | Reproduced / 10 |
| --- | --- | --- | --- | --- |
| — | No sessions yet | — | — | — |

The chart and table show the last 12 snapshots; the JSON retains the full history. A drop can reflect harder reassessment or different coverage. Unassessed sessions form gaps, not zero-score points. Notes remain in the source record.

## Make your first entry

1. Answer a station’s questions before opening its explanations.
2. Record each score as `null` (unassessed), `0`, `1` or `2`; mark actual command practice separately.
3. Use the [draft and recording helper](automation.md) to save a snapshot and refresh the dashboard together. For direct JSON edits, validate and regenerate:

```bash
python3 scripts/learning_progress.py
python3 scripts/render_learning_progress.py --write
python3 scripts/render_learning_progress.py --check
```

Review the changed record and charts in a focused PR. [GitHub Actions](automation.md#what-github-actions-does) checks freshness and supplies downloadable previews; it does not commit or award scores. The learning hub lists the available scored workbooks; other projects have no exercise-based personal score yet. GitHub activity is separate and is not aggregated into this learning score.

---

Generated from [sessions.json](sessions.json) by [render_learning_progress.py](../../scripts/render_learning_progress.py). SVG charts contain no scripts, external fonts or external services.
