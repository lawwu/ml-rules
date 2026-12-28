# ml-rules

Rules for machine learning projects, kept as data and apart from the tools that check them.
[plumb](https://github.com/lawwu/plumb) reads them; any other tool can.

| File | What it holds |
| --- | --- |
| `sources/rules-of-ml.toml` | The headings of Google's 43 [Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml), as published |
| `sources/ml-test-score.toml` | The numbering and scoring of the 28 tests in the [ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) (Breck et al., 2017), with our own labels |
| `sources/leakage-types.toml` | The 8 kinds of [data leakage](https://doi.org/10.1016/j.patter.2023.100804) (Kapoor and Narayanan, 2023), as published |
| `sources/ml-pitfalls.toml` | The numbering of the 36 do's and don'ts in [How to avoid machine learning pitfalls](https://arxiv.org/abs/2108.02497v5) (Lones, 2024), with our own labels |
| `sources/se4ml.toml` | The numbering of the 57 [SE4ML engineering practices](https://se-ml.github.io/practices.html), with our own labels, and why 15 are skipped |
| `sources/interpretation-pitfalls.toml` | The 13 [pitfalls of explaining a model](https://arxiv.org/abs/2007.04131) (Molnar et al., 2022), as published |
| `rules.toml` | Our 46 rules: one entry per idea, in our words, citing every published rule that says it |
| `checks.toml` | 45 checks that tools run, each with a permanent ID such as `MLR201` |
| `ml-rules.json` | All of the above in one file, which tools copy. Generated: don't edit it |
| `CHECKS.md` | The checks as a page, one heading per ID to link to. Generated too |

The 185 published items come down to 46 rules, because the sources overlap and 19 items are left out
(each source file says why under `[skipped]`):

- **33 are for every project.**
- **5 are only for models in live use.**
- **8 are only for some kinds of model**, such as ranking, or a model whose predictions are
  explained with a method like SHAP. `only_for` says which.

For example:

```toml
[[rule]]
id = "gains-beat-chance"
says = "Repeat the scoring, say how much it varies, and call a model better only when the gain is larger than chance would explain."
sources = ["ml-pitfalls#4.4", "ml-pitfalls#5.3", "ml-pitfalls#6.4"]
judged_by = "measurement"
weight = 2
```

The comment at the top of `rules.toml` explains each field.

## Check IDs

A rule says what to do. A check looks for one way of breaking it, and `checks.toml` gives each check
an ID, the rule it tests, and a level: an *issue* is something wrong, a *tip* is worth knowing before
you act on the results, and *info* can't fail. The first digit of the ID is the kind of check:

| IDs | Kind |
| --- | --- |
| `MLR1xx` | Data |
| `MLR2xx` | A fair test |
| `MLR3xx` | Building the model |
| `MLR4xx` | Judging the result |
| `MLR5xx` | Live use |
| `MLR6xx` | Explaining the model |

An ID never changes and is never reused, so it is safe in a config file, a commit message or a
search. The code that runs a check, its thresholds and its advice live in each tool.
[CHECKS.md](CHECKS.md) lists them all.

The idea of numbered checks, and 17 of the things to look for, come from
[skore](https://docs.skore.probabl.ai/stable/user_guide/automated_checks.html). `like` names the
skore check that looks for the same thing. The IDs, wording and code are ours, and a check here can
judge the same thing by another method.

## What earns a place

A new rule should catch a real mistake that no other rule catches. An early draft had
101 rules. Trying them on three real projects (a text classifier, a crime forecast and a hospital
alert) showed that 29 made no difference in any of them, and that many said the same thing, so 0.1.0
merged them. Before adding a rule, look for one to widen instead. Three projects is a small sample, so the
rules for ranking, ensembles and large linear models are kept untested. So are the three for
explanations, added in 0.2.0, apart from a small trial on one example model.

## Changing a rule

1. Edit `rules.toml`. To add a rule from a new publication, add a file to `sources/` first. If its
   license doesn't allow reuse, give each item your own short label and set `wording = "ours"`. If no
   rule should cover an item, say why under `[skipped]`. A rule of your own has `sources = []` and a
   `note` saying why it is there.
2. Raise `version`:
   - **last number** for wording that changes no score
   - **middle number** for a new rule or check, or a weight or source change
   - **first number** when a rule is removed or renamed, or a check is retired or renamed, since
     tools refer to them.
     Until 1.0.0, raise the middle number for this too
   To add a check, take the next free number of its kind in `checks.toml`. To drop one, keep its
   entry and say why in `retired`.
3. Run `./ml_rules.py build`, then copy the result into each tool:

```bash
./ml_rules.py export ../plumb/src/plumb/ml-rules.json
```

Each tool keeps its own copy, so its scores change only when you update that copy, and its reports
print the version they used. `export` refuses to replace a copy if the rules changed but the version
didn't.

## Checks

```bash
./ml_rules.py check        # every item covered or skipped, no broken references, built files up to date
./ml_rules.py list         # every rule with its sources, and every check
uv run pytest
uv run ruff check
uv run ty check
uvx zizmor .github/        # the workflows
```

GitHub runs all but `list` on every pull request, and the tests on the oldest and newest Python
supported. `.github/workflows/actions.lock` records the exact commit of every action. After changing
a workflow, relock with `gh actions-lock` (a GitHub CLI extension:
`gh extension install github/gh-actions-lock`). Dependabot proposes updates weekly, each at least 7
days old. Patch updates merge themselves once every other check passes; larger ones wait for a person.

## Credit and licenses

The rule headings in `sources/rules-of-ml.toml` are from
[Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) by
Martin Zinkevich, created and shared by Google and used under the
[Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/).
`rules.toml` restates them in other words.

The leakage types in `sources/leakage-types.toml` are from *Leakage and the reproducibility crisis in
machine-learning-based science* (Kapoor and Narayanan, Patterns, 2023), also under the
[Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/).

The titles in `sources/interpretation-pitfalls.toml` are the section headings of *General Pitfalls of
Model-Agnostic Interpretation Methods for Machine Learning Models* (Molnar and others, 2022), also
under the [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/).
Two more papers are linked from the notes of the rules they support.

`sources/ml-pitfalls.toml` follows the numbering of Michael Lones's guide, which is under a
non-commercial license (CC BY-NC 4.0). Its labels are ours; read the guide for the original wording.

`sources/se4ml.toml` follows the numbering of the SE4ML catalogue (Serban, van der Blom, Visser),
which states no license. Its labels are ours too.

`sources/ml-test-score.toml` follows the numbering and scoring of *The ML Test Score: A Rubric for ML
Production Readiness and Technical Debt Reduction* (Breck, Cai, Nielsen, Salib, Sculley; IEEE Big
Data 2017), which is copyright IEEE. Its labels are ours; read the paper for the original wording.

Everything else is under the MIT license.
