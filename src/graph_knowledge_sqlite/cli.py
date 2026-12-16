"""CLI for graph-knowledge-sqlite."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import TripleStore


def build_parser():
    p = argparse.ArgumentParser(
        prog="graph-knowledge-sqlite", description="SQLite triple store queries."
    )
    sub = p.add_subparsers(dest="command", required=True)
    load = sub.add_parser("load", help="load JSON triples into a db file")
    load.add_argument("triples")
    load.add_argument("--db", required=True)
    query = sub.add_parser("query", help="query triples in a db file")
    query.add_argument("--db", required=True)
    query.add_argument("--subject")
    query.add_argument("--predicate")
    query.add_argument("--object")
    query.add_argument("--neighbors")
    query.add_argument("--depth", type=int, default=1)
    for cmd in (load, query):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "load":
            data = json.loads(Path(args.triples).read_text(encoding="utf-8"))
            triples = data.get("triples", data) if isinstance(data, dict) else data
            with TripleStore(args.db) as store:
                store.add_many([tuple(t) for t in triples])
                result = {"count": store.count()}
        else:
            with TripleStore(args.db) as store:
                if args.neighbors:
                    result = {"neighbors": store.neighbors(args.neighbors, depth=args.depth)}
                else:
                    result = {"triples": store.query(args.subject, args.predicate, args.object)}
        print(json.dumps(result, indent=2) if args.json else result)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
