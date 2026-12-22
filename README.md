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
| `rules.toml` | Our rules: one entry per idea, in our words, citing every published rule that says it |
| `ml-rules.json` | All of the above in one file, which tools copy. Generated: don't edit it |

The 172 published items come down to 101 rules, because the sources overlap and 15 are left out. For example:

```toml
[[rule]]
id = "beats-simple-baselines"
says = "The model clearly beats a trivial guess and a simple, readable model."
sources = ["rules-of-ml#1", "rules-of-ml#14", "ml-test-score#model-5", "ml-pitfalls#3.5", "ml-pitfalls#5.2", "se4ml#14"]
judged_by = "measurement"
weight = 2
```

The comment at the top of `rules.toml` explains each field. The checks themselves live in the
tools. A tool says which rule each of its checks tests, using the rule's `id`.

## Changing a rule

1. Edit `rules.toml`. To add a rule from a new publication, add a file to `sources/` first. If its
   license doesn't allow reuse, give each item your own short label and set `wording = "ours"`. If no
   rule should cover an item, say why under `[skipped]`. A rule
   of your own has `sources = []` and a `note` saying why it is there.
2. Raise `version`:
   - **last number** for wording that changes no score
   - **middle number** for a new rule, or a weight or source change
   - **first number** when a rule is removed or renamed, since tools refer to its `id`
3. Run `./ml_rules.py build`, then copy the result into each tool:

```bash
./ml_rules.py export ../plumb/src/plumb/ml-rules.json
```

Each tool keeps its own copy, so its scores change only when you update that copy, and its reports
print the version they used. `export` refuses to replace a copy if the rules changed but the version
didn't.

## Checks

```bash
./ml_rules.py check        # every item covered or skipped, no broken references, bundle up to date
./ml_rules.py list         # every rule with its sources
uvx pytest
```

## Credit and licenses

The rule headings in `sources/rules-of-ml.toml` are from
[Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) by
Martin Zinkevich, created and shared by Google and used under the
[Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/).
`rules.toml` restates them in other words.

The leakage types in `sources/leakage-types.toml` are from *Leakage and the reproducibility crisis in
machine-learning-based science* (Kapoor and Narayanan, Patterns, 2023), also under the
[Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/).

`sources/ml-pitfalls.toml` follows the numbering of Michael Lones's guide, which is under a
non-commercial license (CC BY-NC 4.0). Its labels are ours; read the guide for the original wording.

`sources/se4ml.toml` follows the numbering of the SE4ML catalogue (Serban, van der Blom, Visser),
which states no license. Its labels are ours too.

`sources/ml-test-score.toml` follows the numbering and scoring of *The ML Test Score: A Rubric for ML
Production Readiness and Technical Debt Reduction* (Breck, Cai, Nielsen, Salib, Sculley; IEEE Big
Data 2017), which is copyright IEEE. Its labels are ours; read the paper for the original wording.

Everything else is under the MIT license.
