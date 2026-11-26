# Version matrix

| Date | Python | langgraph-checkpoint-sqlite | Path | Result |
| --- | --- | --- | --- | --- |
| 2026-08-12 | 3.10.2 | 3.1.1 | `SqliteStore.batch()` | Reproduced: later `TypeError`, earlier TTL refresh remained committed |

| 2026-11-26 | 3.11.15 | 3.1.3 | `SqliteStore.batch()` | Reproduced: later `TypeError`, earlier TTL refresh remained committed (SQLite 3.53.2) |

## Interpretation

`3.1.1` and `3.1.3` are confirmed affected by the synchronous reproduction in this repository.

No later fixed package version has been independently verified by XBSTACK yet. Add a new row only after running the same fixture against the candidate version and confirming that the batch raises while `expires_at` remains equal to the original value.
