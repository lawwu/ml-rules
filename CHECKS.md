# Checks

<!-- Generated from checks.toml by ./ml_rules.py build. Don't edit it. -->

Each check has an ID that never changes and means the same thing in every tool.

- **Issue:** something is wrong.
- **Tip:** worth knowing before you act on the results.
- **Info:** a measurement that can't fail.

## 1: Data

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR101](#mlr101) | schema-conformance | Issue | New data breaks the types, ranges or categories seen in training. |
| [MLR102](#mlr102) | null-rate-shift | Issue | A column is missing far more or less often than it was in training. |
| [MLR103](#mlr103) | duplicate-rows | Issue | Training rows are repeated. |
| [MLR104](#mlr104) | degenerate-features | Issue | A feature is constant, or nearly unique to each row. |
| [MLR105](#mlr105) | pii-columns | Issue | Columns look like personal data. |
| [MLR106](#mlr106) | data-in-git | Issue | Data or model files are committed to git. |

### MLR101

**schema-conformance** (issue). New data breaks the types, ranges or categories seen in training. A model gives an answer for input it has never seen the like of, and nothing says so.

Rule `data-checked`: Check data against what valid input looks like, notice when it quietly changes, and stop what is built from it when a check fails.

### MLR102

**null-rate-shift** (issue). A column is missing far more or less often than it was in training. This is often the first sign of a broken join or a field that is no longer filled in.

Rule `data-checked`: Check data against what valid input looks like, notice when it quietly changes, and stop what is built from it when a check fails.

### MLR103

**duplicate-rows** (issue). Training rows are repeated. Repeats count some examples more than others, and a random split puts copies on both sides.

Rule `data-cleaned`: Find missing, repeated and impossible values, and ordinary-looking ones that stand for unknown.

Similar: SKD017

### MLR104

**degenerate-features** (issue). A feature is constant, or nearly unique to each row. The first tells the model nothing. The second is usually an identifier it can memorize.

Rule `features-earn-their-place`: Every feature is documented and improves the model by more than it costs; drop the ones that don't.

### MLR105

**pii-columns** (issue). Columns look like personal data. Personal data needs a decision that the model may use it, and limits on who can read it.

Rule `private-and-secure`: Decide which data the model may use, and protect personal data and the application from people who shouldn't reach them.

### MLR106

**data-in-git** (issue). Data or model files are committed to git. They are copied to every clone and stay in the history, beyond any access control.

Rule `private-and-secure`: Decide which data the model may use, and protect personal data and the application from people who shouldn't reach them.

## 2: A fair test

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR201](#mlr201) | train-test-overlap | Issue | Test rows are copies of training rows. |
| [MLR202](#mlr202) | single-feature-leakage | Issue | One feature alone nearly gives the answer. |
| [MLR203](#mlr203) | preprocessing-before-split | Issue | A scaler, imputer or encoder is fitted before the data is split. |
| [MLR204](#mlr204) | temporal-split | Issue | Test data overlaps the training period. |

### MLR201

**train-test-overlap** (issue). Test rows are copies of training rows. The model can get those right from memory, so the score is too high.

Rule `no-overlap-across-split`: No row, and no person, place or thing the model must handle unseen, is on both sides of the split.

Similar: SKD017

### MLR202

**single-feature-leakage** (issue). One feature alone nearly gives the answer. It is usually the label in disguise, such as a field filled in after the outcome.

Rule `no-answer-in-features`: No feature gives away the answer, or holds something you wouldn't know when predicting.

Similar: SKD011

### MLR203

**preprocessing-before-split** (issue). A scaler, imputer or encoder is fitted before the data is split. The training data then holds something of the test data, so the score is too high.

Rule `test-set-separate`: Keep the test data out of everything that shapes the model: exploring, choosing features, scaling, filling in and training.

### MLR204

**temporal-split** (issue). Test data overlaps the training period. The model has seen the future, which it won't have in use.

Rule `time-ordered-test`: Test on data from after the training data, once its outcomes have settled, using only what was known when each prediction was due.

Similar: SKD013

## 3: Building the model

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR301](#mlr301) | overfitting | Issue | The model scores much better on its training rows than on test rows. |
| [MLR302](#mlr302) | underfitting | Issue | The model does no better than guessing, even on its training rows. |
| [MLR303](#mlr303) | beats-baselines | Issue | A trivial guess or a linear model does as well or better. |
| [MLR304](#mlr304) | strong-baseline | Tip | Gradient boosting with default settings does clearly better. |
| [MLR305](#mlr305) | slower-than-baseline | Issue | The model is much slower than a linear one and no better. |
| [MLR306](#mlr306) | feature-minimization | Issue | Some features can go without losing quality. |
| [MLR307](#mlr307) | correlated-features | Tip | Pairs of features move almost exactly together. |
| [MLR308](#mlr308) | search-edge | Issue | The best setting found is at the edge of the values tried. |
| [MLR309](#mlr309) | search-gaps | Tip | The search left out settings that usually matter for this kind of model. |
| [MLR310](#mlr310) | default-settings | Tip | The model was trained with default settings. |
| [MLR311](#mlr311) | training-reproducible | Issue | Training twice on the same data gives different models. |
| [MLR312](#mlr312) | finite-predictions | Issue | Some predictions are missing or infinite. |
| [MLR313](#mlr313) | model-loads | Issue | The saved model doesn't load and predict outside the training process. |
| [MLR314](#mlr314) | ds-lint | Issue | The code has common pandas and NumPy mistakes. |

### MLR301

**overfitting** (issue). The model scores much better on its training rows than on test rows. It has learned details that don't carry over. Some models, such as random forests, always show a gap, so judge them by the test score.

Rule `model-suits-problem`: Try several kinds of model whose assumptions fit the data, and tune each one systematically. A person has to judge this rule, so the check is only a hint.

Similar: SKD001

### MLR302

**underfitting** (issue). The model does no better than guessing, even on its training rows. It hasn't learned anything, so the fault is in the features, the settings or the training, not in the test.

Rule `beats-simple-baselines`: Start simple; anything more complex must clearly beat a trivial guess and a simple, readable model.

Similar: SKD002

### MLR303

**beats-baselines** (issue). A trivial guess or a linear model does as well or better. The extra complexity costs work and buys nothing.

Rule `beats-simple-baselines`: Start simple; anything more complex must clearly beat a trivial guess and a simple, readable model.

### MLR304

**strong-baseline** (tip). Gradient boosting with default settings does clearly better. There is more to learn from these features than the model has learned.

Rule `model-suits-problem`: Try several kinds of model whose assumptions fit the data, and tune each one systematically. A person has to judge this rule, so the check is only a hint.

Similar: SKD009

### MLR305

**slower-than-baseline** (issue). The model is much slower than a linear one and no better. The time is spent at every training run or prediction, for nothing.

Rule `beats-simple-baselines`: Start simple; anything more complex must clearly beat a trivial guess and a simple, readable model.

Similar: SKD010

### MLR306

**feature-minimization** (issue). Some features can go without losing quality. Each feature costs work to compute, serve, watch and explain.

Rule `features-earn-their-place`: Every feature is documented and improves the model by more than it costs; drop the ones that don't.

Similar: SKD012

### MLR307

**correlated-features** (tip). Pairs of features move almost exactly together. They make a linear model's coefficients unstable and split the credit in feature importance. One of each pair may be enough.

Rule `features-earn-their-place`: Every feature is documented and improves the model by more than it costs; drop the ones that don't.

Similar: SKD008

### MLR308

**search-edge** (issue). The best setting found is at the edge of the values tried. A better one may lie just outside.

Rule `model-suits-problem`: Try several kinds of model whose assumptions fit the data, and tune each one systematically. A person has to judge this rule, so the check is only a hint.

Similar: SKD014

### MLR309

**search-gaps** (tip). The search left out settings that usually matter for this kind of model. The result is the best of what was tried, not of what the model can do.

Rule `model-suits-problem`: Try several kinds of model whose assumptions fit the data, and tune each one systematically. A person has to judge this rule, so the check is only a hint.

Similar: SKD015

### MLR310

**default-settings** (tip). The model was trained with default settings. Defaults suit an average problem. If it was tuned and the defaults won, that is fine.

Rule `model-suits-problem`: Try several kinds of model whose assumptions fit the data, and tune each one systematically. A person has to judge this rule, so the check is only a hint.

Similar: SKD016

### MLR311

**training-reproducible** (issue). Training twice on the same data gives different models. You can't rebuild the model you shipped, or tell a real change from a random one.

Rule `data-and-model-versioned`: Version the data, code, settings and model together, so any model can be rebuilt and any prediction traced.

### MLR312

**finite-predictions** (issue). Some predictions are missing or infinite. Whatever reads them may fail, or treat them as ordinary numbers.

Rule `pipeline-tested`: Test the pipeline from start to finish and in parts, including the parts around the model, and stop on missing or infinite numbers.

### MLR313

**model-loads** (issue). The saved model doesn't load and predict outside the training process. Nobody else can use it or check it.

Rule `pipeline-tested`: Test the pipeline from start to finish and in parts, including the parts around the model, and stop on missing or infinite numbers.

### MLR314

**ds-lint** (issue). The code has common pandas and NumPy mistakes. Many of them give a wrong number instead of an error.

No rule covers it: static analysis is good practice for any code, not just machine learning.

## 4: Judging the result

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR401](#mlr401) | rare-classes | Issue | Some classes are rare, and the model is judged by accuracy. |
| [MLR402](#mlr402) | uneven-folds | Issue | The model does much better or worse on one part of the data than on the rest, by more than chance. |
| [MLR403](#mlr403) | dominant-feature | Tip | One feature alone scores about as well as the whole model. |
| [MLR404](#mlr404) | alert-budget | Info | What the highest-scored rows catch, when people can only follow up so many. |
| [MLR405](#mlr405) | slice-quality | Issue | The model does worse for some groups of rows. |
| [MLR406](#mlr406) | fairness-gap | Issue | The model does worse for some groups of people. |
| [MLR407](#mlr407) | bad-dates | Issue | A few dates drag the score down. |
| [MLR408](#mlr408) | time-or-overfitting | Info | How much of the loss on test data is overfitting, and how much is change over time. |
| [MLR409](#mlr409) | model-delta | Issue | The new model is worse than the one it replaces. |

### MLR401

**rare-classes** (issue). Some classes are rare, and the model is judged by accuracy. A model that never predicts a rare class can still have high accuracy.

Rule `metric-suits-problem`: Use more than one measure, and none that looks good by default, as accuracy does when one class is rare.

Similar: SKD004, SKD005

### MLR402

**uneven-folds** (issue). The model does much better or worse on one part of the data than on the rest, by more than chance. One score hides that, and rows that differ from the rest may be a fault in the data.

Rule `gains-beat-chance`: Repeat the scoring, say how much it varies, and call a model better only when the gain is larger than chance would explain.

Similar: SKD003

### MLR403

**dominant-feature** (tip). One feature alone scores about as well as the whole model. It may be a leak, or the other features may add little. Either way the model depends on it.

Rule `reasons-make-sense`: Look at what drives the predictions, and check that it isn't a coincidence or a fault in the data. A person has to judge this rule, so the check is only a hint.

Similar: SKD011

### MLR404

**alert-budget** (info). What the highest-scored rows catch, when people can only follow up so many. It says what the model is worth to them, which an overall score doesn't.

Rule `usefulness-over-accuracy`: Judge the decisions the model leads to, including the cut-off, the false alarms and the work they cause. A person has to judge this rule, so the check is only a hint.

### MLR405

**slice-quality** (issue). The model does worse for some groups of rows. A good overall score can hide a group the model fails.

Rule `errors-studied-by-group`: Measure where the model goes wrong or treats people unfairly, group by group, before trying to fix it.

### MLR406

**fairness-gap** (issue). The model does worse for some groups of people. Those people bear more of its mistakes.

Rule `errors-studied-by-group`: Measure where the model goes wrong or treats people unfairly, group by group, before trying to fix it.

### MLR407

**bad-dates** (issue). A few dates drag the score down. A holiday or a day of broken data can look like an ageing model.

Rule `errors-studied-by-group`: Measure where the model goes wrong or treats people unfairly, group by group, before trying to fix it.

### MLR408

**time-or-overfitting** (info). How much of the loss on test data is overfitting, and how much is change over time. The first calls for a simpler model or more data, the second for newer data.

Rule `stale-models-caught`: Know how fast quality falls, and raise an alarm when the model ages, its sources change or a fault is found in what it learned from.

### MLR409

**model-delta** (issue). The new model is worse than the one it replaces. Everyone who uses it gets worse predictions.

Rule `compared-like-for-like`: Compare models on the same rows, target and tuning effort, changing one thing at a time, and see where their predictions differ.

## 5: Live use

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR501](#mlr501) | feature-drift | Issue | Many features have shifted since training. |
| [MLR502](#mlr502) | staleness-curve | Info | How quality changes over the test period. |
| [MLR503](#mlr503) | prediction-latency | Issue | Predictions take longer than the limit you set. |
| [MLR504](#mlr504) | pipeline-validates-data | Issue | A pipeline trains on data that no step has checked. |
| [MLR505](#mlr505) | pipeline-gates-deploy | Issue | A pipeline can release a model that didn't pass evaluation. |
| [MLR506](#mlr506) | pipeline-pinned-images | Issue | Pipeline steps run container images that can change between runs. |
| [MLR507](#mlr507) | pipeline-caching | Info | Which pipeline steps reuse cached results. |

### MLR501

**feature-drift** (issue). Many features have shifted since training. The model is being used on data it wasn't trained for, or a feature is computed differently.

Rule `serving-skew-measured`: Log the inputs the live model uses, and measure how they differ from the training data.

### MLR502

**staleness-curve** (info). How quality changes over the test period. It shows how long a model stays good, and so how often to retrain.

Rule `stale-models-caught`: Know how fast quality falls, and raise an alarm when the model ages, its sources change or a fault is found in what it learned from.

### MLR503

**prediction-latency** (issue). Predictions take longer than the limit you set. The answer may come too late to use.

Rule `cost-and-speed-tracked`: Track what the model costs to train and run, and how fast it is, and set limits.

### MLR504

**pipeline-validates-data** (issue). A pipeline trains on data that no step has checked. Bad data becomes a model instead of stopping the run.

Rule `data-checked`: Check data against what valid input looks like, notice when it quietly changes, and stop what is built from it when a check fails.

### MLR505

**pipeline-gates-deploy** (issue). A pipeline can release a model that didn't pass evaluation. A bad model reaches users with nobody deciding that it should.

Rule `quality-gate-before-export`: Check quality before a model is released, and stop the release if it falls short.

### MLR506

**pipeline-pinned-images** (issue). Pipeline steps run container images that can change between runs. The same pipeline can give a different model tomorrow.

Rule `data-and-model-versioned`: Version the data, code, settings and model together, so any model can be rebuilt and any prediction traced.

### MLR507

**pipeline-caching** (info). Which pipeline steps reuse cached results. A cached step that reads a fixed path won't see new data written there.

Rule `data-and-model-versioned`: Version the data, code, settings and model together, so any model can be rebuilt and any prediction traced.

## 6: Explaining the model

| ID | Check | Level | Finds |
| --- | --- | --- | --- |
| [MLR601](#mlr601) | coefficient-scale | Tip | A linear model's inputs are on different scales. |
| [MLR602](#mlr602) | impurity-importance | Tip | The model's built-in feature importance favors features with many different values. |
| [MLR603](#mlr603) | related-features | Issue | Important features stand in for each other. |
| [MLR604](#mlr604) | explanation-stability | Issue | The model's reasons change when it is retrained. |
| [MLR605](#mlr605) | row-reasons | Issue | The top reason for a single prediction changes when the model is retrained. |

### MLR601

**coefficient-scale** (tip). A linear model's inputs are on different scales. The size of a coefficient then says more about the feature's units than its importance.

Rule `explanations-answer-a-question`: Say which question an explanation answers: it shows what the model used, not what would happen if you changed that feature. A person has to judge this rule, so the check is only a hint.

Similar: SKD006

### MLR602

**impurity-importance** (tip). The model's built-in feature importance favors features with many different values. Trees get more chances to split on them, so even noise can look important.

Rule `reasons-make-sense`: Look at what drives the predictions, and check that it isn't a coincidence or a fault in the data. A person has to judge this rule, so the check is only a hint.

Similar: SKD007

### MLR603

**related-features** (issue). Important features stand in for each other. They share the credit, so each looks less important than it is.

Rule `related-features-explained-together`: Read features that stand in for each other, or work together, as a group: an explanation splits or hides their share.

### MLR604

**explanation-stability** (issue). The model's reasons change when it is retrained. A reason that depends on which rows were sampled says little about the world.

Rule `explanations-hold-up`: Explain only a model that does well on unseen data, then retrain on resampled data, explain again, and report only what holds up.

### MLR605

**row-reasons** (issue). The top reason for a single prediction changes when the model is retrained. People act on that reason, and another training run would have given them a different one.

Rule `explanations-hold-up`: Explain only a model that does well on unseen data, then retrain on resampled data, explain again, and report only what holds up.
