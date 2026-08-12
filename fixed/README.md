# Fixed-version verification gate

No fixed `langgraph-checkpoint-sqlite` release has been independently verified by XBSTACK as of 2026-08-12.

A candidate release should only be marked fixed here after the exact reproduction in `repro/repro_sync.py` changes from:

```text
partial_commit_reproduced True
```

to a rollback result where the batch still raises but `actual_expiration` remains equal to `original_expiration`.

When upstream publishes a candidate fix, record the package version, Python version, output log, and upstream PR/release reference before changing any article wording from "open/reproduced" to "fixed/verified".
