"""Local SQLite triple store with multi-hop pattern queries."""

from __future__ import annotations

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS triples (
    subject TEXT NOT NULL,
    predicate TEXT NOT NULL,
    object TEXT NOT NULL,
    PRIMARY KEY (subject, predicate, object)
);
CREATE INDEX IF NOT EXISTS idx_triples_s ON triples(subject);
CREATE INDEX IF NOT EXISTS idx_triples_p ON triples(predicate);
CREATE INDEX IF NOT EXISTS idx_triples_o ON triples(object);
"""


class TripleStore:
    def __init__(self, path=":memory:"):
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def add(self, subject, predicate, object):
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO triples VALUES (?, ?, ?)",
                (str(subject), str(predicate), str(object)),
            )

    def add_many(self, triples):
        with self.conn:
            self.conn.executemany(
                "INSERT OR IGNORE INTO triples VALUES (?, ?, ?)",
                [(str(s), str(p), str(o)) for s, p, o in triples or []],
            )

    def query(self, subject=None, predicate=None, object=None):
        clauses, params = [], []
        if subject is not None:
            clauses.append("subject = ?")
            params.append(str(subject))
        if predicate is not None:
            clauses.append("predicate = ?")
            params.append(str(predicate))
        if object is not None:
            clauses.append("object = ?")
            params.append(str(object))
        sql = "SELECT subject, predicate, object FROM triples"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY subject, predicate, object"
        return [dict(row) for row in self.conn.execute(sql, params)]

    def neighbors(self, entity, depth=1, direction="out"):
        frontier = {str(entity)}
        seen = {str(entity)}
        reached = []
        for _ in range(int(depth)):
            nxt = set()
            for node in frontier:
                if direction == "out":
                    rows = self.conn.execute(
                        "SELECT object AS n FROM triples WHERE subject = ?", (node,)
                    )
                elif direction == "in":
                    rows = self.conn.execute(
                        "SELECT subject AS n FROM triples WHERE object = ?", (node,)
                    )
                else:
                    rows = list(
                        self.conn.execute(
                            "SELECT object AS n FROM triples WHERE subject = ?", (node,)
                        )
                    )
                    rows += list(
                        self.conn.execute(
                            "SELECT subject AS n FROM triples WHERE object = ?", (node,)
                        )
                    )
                for row in rows:
                    if row["n"] not in seen:
                        seen.add(row["n"])
                        nxt.add(row["n"])
                        reached.append(row["n"])
            frontier = nxt
            if not frontier:
                break
        return sorted(reached)

    def path_exists(self, start, goal, predicates=None, max_depth=10):
        predicates = [str(p) for p in predicates] if predicates else None
        frontier = {str(start)}
        seen = {str(start)}
        for _step in range(int(max_depth)):
            nxt = set()
            for node in frontier:
                if predicates:
                    marks = ",".join("?" for _ in predicates)
                    rows = self.conn.execute(
                        f"SELECT object AS n FROM triples WHERE subject = ? "
                        f"AND predicate IN ({marks})",
                        (node, *predicates),
                    )
                else:
                    rows = self.conn.execute(
                        "SELECT object AS n FROM triples WHERE subject = ?", (node,)
                    )
                for row in rows:
                    if row["n"] == str(goal):
                        return True
                    if row["n"] not in seen:
                        seen.add(row["n"])
                        nxt.add(row["n"])
            frontier = nxt
            if not frontier:
                break
        return False

    def count(self):
        return int(self.conn.execute("SELECT COUNT(*) FROM triples").fetchone()[0])
