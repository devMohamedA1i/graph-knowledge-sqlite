import json

from graph_knowledge_sqlite import TripleStore
from graph_knowledge_sqlite.cli import main

TRIPLES = [
    ("paris", "locatedIn", "france"),
    ("france", "memberOf", "eu"),
    ("berlin", "locatedIn", "germany"),
    ("germany", "memberOf", "eu"),
    ("paris", "capitalOf", "france"),
]


def test_queries_and_hops():
    with TripleStore() as store:
        store.add_many(TRIPLES)
        assert store.count() == 5
        assert {t["object"] for t in store.query(predicate="memberOf")} == {"eu"}
        assert store.neighbors("paris", depth=2) == ["eu", "france"]
        assert store.path_exists("paris", "eu") is True
        assert store.path_exists("paris", "eu", predicates=["locatedIn", "memberOf"]) is True
        assert store.path_exists("paris", "germany") is False


def test_cli(tmp_path, capsys):
    triples = tmp_path / "t.json"
    db = tmp_path / "kb.db"
    triples.write_text(json.dumps({"triples": [list(t) for t in TRIPLES]}))
    assert main(["load", str(triples), "--db", str(db), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["count"] == 5
    assert main(["query", "--db", str(db), "--neighbors", "paris", "--depth", "2", "--json"]) == 0
    assert "eu" in capsys.readouterr().out
