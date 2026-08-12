from __future__ import annotations

from importlib.metadata import version

from langgraph.store.base import GetOp, PutOp
from langgraph.store.sqlite import SqliteStore


ORIGINAL_EXPIRATION = "2000-01-01 00:00:00"


def main() -> int:
    print("langgraph-checkpoint-sqlite", version("langgraph-checkpoint-sqlite"))

    with SqliteStore.from_conn_string(
        ":memory:",
        ttl={"default_ttl": 10, "refresh_on_read": True},
    ) as store:
        store.setup()
        store.put(("test",), "key", {"value": "original"})
        store.conn.execute(
            "UPDATE store SET expires_at = ? WHERE prefix = ? AND key = ?",
            (ORIGINAL_EXPIRATION, "test", "key"),
        )

        try:
            store.batch(
                [
                    GetOp(("test",), "key", refresh_ttl=True),
                    PutOp(("test",), "invalid", {"value": object()}),
                ]
            )
        except TypeError:
            print("caught TypeError")
        else:
            raise AssertionError("Expected the invalid PutOp to raise TypeError")

        actual_expiration = store.conn.execute(
            "SELECT expires_at FROM store WHERE prefix = ? AND key = ?",
            ("test", "key"),
        ).fetchone()[0]

    print("original_expiration", ORIGINAL_EXPIRATION)
    print("actual_expiration", actual_expiration)
    partial_commit_reproduced = actual_expiration != ORIGINAL_EXPIRATION
    print("partial_commit_reproduced", partial_commit_reproduced)

    return 0 if partial_commit_reproduced else 1


if __name__ == "__main__":
    raise SystemExit(main())
