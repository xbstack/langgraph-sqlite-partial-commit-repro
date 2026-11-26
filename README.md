# LangGraph SQLite partial-commit reproduction

This fixture reproduces the transaction-boundary problem reported in LangGraph issue #8590: `SqliteStore.batch()` can raise on a later operation while an earlier mutation in the same batch remains committed.

## Scope

- Packages independently tested: `langgraph-checkpoint-sqlite==3.1.1` and `3.1.3`
- Path tested by XBSTACK: synchronous `SqliteStore.batch()`
- Database: in-memory SQLite
- Network/API/model calls: none
- Dates independently reproduced: 2026-08-12 and 2026-11-26

The upstream issue also reports the equivalent behavior for `AsyncSqliteStore.abatch()`. XBSTACK has not independently rerun the async reproduction in this fixture yet, so this repository does not claim an independent async verification.

## Run

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python repro/repro_sync.py
```

Expected output on the affected version:

```text
langgraph-checkpoint-sqlite 3.1.1
caught TypeError
original_expiration 2000-01-01 00:00:00
actual_expiration <a newer timestamp>
partial_commit_reproduced True
```

The important result is not the exact refreshed timestamp. It is that `actual_expiration` differs from `original_expiration` even though the batch raised `TypeError`.

## Why this matters

A caller can reasonably assume a failed batch did not persist any earlier mutation. On the affected path that assumption is unsafe: an earlier TTL refresh can survive a later serialization failure, leaving the store partially updated.

Until an upstream fixed release is independently verified, do not treat `SqliteStore.batch()` as an atomic transaction boundary for failure-sensitive application logic. Pre-validate fallible inputs where possible, avoid mixing earlier mutations with later operations that can fail when atomicity matters, and add a pinned regression test before upgrading or removing any application-level guard.

## Evidence boundary

This fixture demonstrates one deterministic partial-commit path. It does not prove that every `batch()` workload partially commits, and it does not establish that SQLite itself is at fault. The upstream report identifies the LangGraph SQLite store cursor context managers' unconditional `COMMIT` behavior as the implementation-level cause and proposes rollback-on-exception semantics.

## Related storage failure modes (November 2026)

This pinned fixture covers **one failure class**, not all LangGraph persistence semantics. Three issues require independent verification:

| Failure class | Verification target | XBSTACK evidence |
| --- | --- | --- |
| Partial batch commit ([#8590](https://github.com/langchain-ai/langgraph/issues/8590)) | An earlier mutation persists despite a later batch exception | Independently reproduced here with langgraph-checkpoint-sqlite==3.1.1, synchronous SqliteStore.batch() |
| Deleted SQLite/WAL bytes ([#9362](https://github.com/langchain-ai/langgraph/issues/9362)) | Deleted API data may remain in local SQLite/WAL/backup storage | **Upstream report only**; no erasure benchmark in this repo |
| Checkpoint set[tuple] shape ([#9516](https://github.com/langchain-ai/langgraph/issues/9516)) | Resume may restore a collection in a different shape | **Separate** XBSTACK experiment and upstream discussion; not tested by this fixture |

All three upstream issues were open when checked on November 2, 2026. Do not infer a fixed release or a general SQLite defect from a pinned fixture. In production, pin versions and keep rollback-on-error, API-level deletion, physical retention/backups, and post-resume type assertions separate. Do not run file-erasure or WAL maintenance commands on a live database solely on an upstream report.

- [English: Checkpointer choice, SQLite / Redis / Postgres, recovery and deletion limits](https://www.xbstack.com/en/ai/langgraph-checkpointer-memory-sqlite-redis/?utm_source=github&utm_medium=referral&utm_campaign=langgraph_sqlite_partial_commit&utm_content=storage_related_en)
- [中文：LangGraph Checkpointer 选型、SQLite / Redis / Postgres 与删除边界](https://www.xbstack.com/ai/langgraph-checkpointer-memory-sqlite-redis/?utm_source=github&utm_medium=referral&utm_campaign=langgraph_sqlite_partial_commit&utm_content=storage_related_zh)
## Upstream and write-up

- Upstream issue: https://github.com/langchain-ai/langgraph/issues/8590
- XBSTACK write-up: https://www.xbstack.com/en/ai/langgraph-checkpointer-memory-sqlite-redis/?utm_source=github&utm_medium=referral&utm_campaign=langgraph_sqlite_partial_commit&utm_content=repository_readme
- Status when checked on 2026-08-12: open, no linked pull request or fixed release shown on the issue page.

See `version-matrix.md` and `logs/` for the pinned verification record.

## November 26, 2026 retest

The original, unchanged fixture reproduces the partial TTL commit on 3.1.3 (Python 3.11.15, SQLite 3.53.2, checkpoint 4.3.2). The installed synchronous cursor still commits in its finally block. This is not a claim about async, cancellation, every batch, or 3.1.2. See [recorded result and environment](logs/2026-11-26-sync-3.1.3.json). To repeat the latest check, use an isolated environment, install the versions in [the recorded requirements](requirements-3.1.3.txt), and run the unchanged fixture.
