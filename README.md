# graph-knowledge-sqlite

Local SQLite subject–predicate–object triple store with multi-hop pattern queries and reachability checks. A Python package for graph algorithms, solvers, and knowledge graphs that runs locally, with a test suite designed to pass completely offline.

## Problem

RDF knowledge graphs deserve indexed local storage, not in-memory lists. This store persists triples in SQLite with subject/predicate/object indexes.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Load triples:

```bash
graph-knowledge-sqlite load triples.json --db kb.db --json
```

3. Multi-hop neighbors:

```bash
graph-knowledge-sqlite query --db kb.db --neighbors paris --depth 2 --json
```

## Architecture

Tables use a composite primary key plus per-column indexes. Multi-hop expansion and path-existence run breadth-first in SQL per level, optionally restricted to predicate sets.

## Usage

```python
from graph_knowledge_sqlite import TripleStore

with TripleStore("kb.db") as store:
    print(store.neighbors("paris", depth=2))
```

CLI commands: `load TRIPLES --db DB` and `query --db DB [--subject|--predicate|--object|--neighbors --depth]`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
