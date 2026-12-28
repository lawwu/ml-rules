from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ml_rules


@pytest.fixture
def spec():
    return copy.deepcopy(ml_rules.load())


def rule(spec, rid):
    return next(r for r in spec["rules"] if r["id"] == rid)


def test_the_published_rules_are_all_here_and_consistent(spec):
    items = {sid: list(s["items"]) for sid, s in spec["sources"].items()}
    assert items["rules-of-ml"] == [str(n) for n in range(1, 44)]
    assert len(items["ml-test-score"]) == 28
    assert len(items["leakage-types"]) == 8
    assert len(items["ml-pitfalls"]) == 36
    assert len(items["interpretation-pitfalls"]) == 13
    assert items["se4ml"] == [str(n) for n in range(1, 58)]
    assert ml_rules.problems(spec) == []


def test_the_committed_bundle_is_up_to_date():
    assert ml_rules.main(["check"]) == 0


def check(spec, cid):
    return next(c for c in spec["checks"] if c["id"] == cid)


@pytest.mark.parametrize("change,complaint", [
    (lambda s: s["checks"].append(dict(check(s, "MLR201"), name="x")), "MLR201: id used twice"),
    (lambda s: s["checks"].append(dict(check(s, "MLR201"), id="MLR205")),
     "MLR205: name 'train-test-overlap' used twice"),
    (lambda s: check(s, "MLR201").update(id="MLR901"), "MLR901: a check's id is"),
    (lambda s: check(s, "MLR201").update(name="Train test"), "MLR201: a name is"),
    (lambda s: s["checks"].remove(check(s, "MLR202")), "MLR202: missing"),
    (lambda s: check(s, "MLR201").update(rule="no-such-rule"), "MLR201: no such rule"),
    (lambda s: check(s, "MLR201").pop("rule"), "MLR201: a check without a rule"),
    (lambda s: check(s, "MLR201").update(level="error"), "MLR201: level must be"),
    (lambda s: check(s, "MLR201").pop("why"), "MLR201: why is missing"),
    (lambda s: check(s, "MLR201").update(retired=""), "MLR201: retired must say why"),
    (lambda s: check(s, "MLR201").update(lvl="tip"), "MLR201: unknown field lvl"),
    (lambda s: s["rules"].remove(rule(s, "model-changes-reviewed")),
     "ml-test-score#model-1: no rule covers it"),
    (lambda s: s["sources"]["se4ml"]["skipped"].pop("4"), "se4ml#4: no rule covers it"),
    (lambda s: s["sources"]["se4ml"]["skipped"].update({"5": "x"}),
     "se4ml#5: skipped, but a rule covers it"),
    (lambda s: s["sources"]["se4ml"]["skipped"].update({"99": "x"}),
     "se4ml#99: skipped, but there is no such item"),
    (lambda s: rule(s, "time-ordered-test")["sources"].append("rules-of-ml#99"),
     "time-ordered-test: no such source item rules-of-ml#99"),
    (lambda s: s["rules"].append(dict(rule(s, "goal-agreed"))), "goal-agreed: id used twice"),
    (lambda s: rule(s, "goal-agreed").pop("weight"), "goal-agreed: weight is for"),
    (lambda s: rule(s, "goal-agreed").update(sources=["ml-test-score#data-1"]),
     "goal-agreed: weight is for"),
    (lambda s: rule(s, "use-planned").pop("ask"), "use-planned: ask is for"),
    (lambda s: rule(s, "goal-agreed").update(wieght=1), "goal-agreed: unknown field wieght"),
    (lambda s: rule(s, "safe-rollout").update(only_for=""), "safe-rollout: only_for is empty"),
    (lambda s: s["rules"].append({"id": "ours", "says": "x", "sources": [], "weight": 1,
                                  "judged_by": "evidence"}), "ours: a rule of your own"),
])
def test_mistakes_are_named(spec, change, complaint):
    change(spec)
    assert any(p.startswith(complaint) for p in ml_rules.problems(spec))


def test_a_rule_of_our_own_needs_only_a_note(spec):
    spec["rules"].append({"id": "ours", "says": "x", "sources": [], "judged_by": "evidence",
                          "weight": 1, "note": "learned the hard way"})
    assert ml_rules.problems(spec) == []


def test_export_refuses_changed_rules_under_the_same_version(tmp_path, capsys):
    root = tmp_path / "rules"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", ".venv", "tests"))
    copy_in_tool = tmp_path / "tool.json"
    assert ml_rules.main(["export", str(copy_in_tool)], root) == 0
    text = (root / "rules.toml").read_text()

    (root / "rules.toml").write_text(text.replace("weight = 3", "weight = 1"))
    assert ml_rules.main(["check"], root) == 1
    assert ml_rules.main(["export", str(copy_in_tool)], root) == 1
    assert "Raise the version" in capsys.readouterr().err

    (root / "rules.toml").write_text(text.replace("weight = 3", "weight = 1")
                                     .replace(f'"{ml_rules.load()["version"]}"', '"9.0.0"'))
    assert ml_rules.main(["export", str(copy_in_tool)], root) == 0
    assert json.loads(copy_in_tool.read_text())["version"] == "9.0.0"


def test_every_check_has_a_heading_to_link_to(spec):
    check(spec, "MLR104")["retired"] = "It never found anything."
    page = ml_rules.page(spec)
    for c in spec["checks"]:
        assert page.count(f"\n### {c['id']}\n") == 1
    assert "Retired: It never found anything." in page
    assert ml_rules.problems(spec) == []


def test_an_edited_page_is_noticed(tmp_path, capsys):
    root = tmp_path / "rules"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", ".venv", "tests"))
    (root / "CHECKS.md").write_text("edited")
    assert ml_rules.main(["check"], root) == 1
    assert "CHECKS.md is out of date" in capsys.readouterr().err
