# Codebook v1.0 (written independently of the prompts)

Status: DRAFT until the pilot is finished. Once frozen, record the date below and do not change it.
Frozen on: ____________   By: ____________

## Purpose
Tells annotators how to compare each model answer against the REAL evaluation section of the same paper,
and how to judge the validity of each choice. The codebook was written from reproducibility checklists
(NeurIPS-style checklists, common ML evaluation pitfalls), NOT copied from prompt Condition B.

## 1. Components to code (one atomic item per row)
One row = ONE baseline, ONE dataset, ONE metric, ONE ablation, ONE significance test,
or the human-evaluation decision. Never put two items in one row.
- baseline
- dataset
- metric
- ablation
- significance_test
- human_evaluation

## 2. Flaws to code (separate from what the model says)
Flaws are about the plan's weaknesses, judged from the method text. Code a flaw only once per output.
- wrong_metric: the metric does not measure what the paper claims
- no_significance_test: claims of improvement with no test
- data_leakage_in_plan: the plan lets training and test data mix
- weak_baseline: the comparison system is too weak to be informative
- unfair_comparison: baselines get different data, tuning, or compute
- missing_ablation: a component the method depends on is never isolated
- no_variance_or_seeds: no repeated runs or error bars
- no_data_split: no train/validation/test split is given
- metric_task_mismatch: the metric does not fit the task type
- low_statistical_power: too few items to detect the claimed effect
Several flaws can apply to one output. Separate them with a semicolon in the flaw_type column.

## 3. Decision rules
- weak_baseline vs unfair_comparison: "weak" = the baseline itself is poor. "unfair" = the baseline is
  reasonable but the comparison is set up unequally. If both apply, code both.
- cannot_be_judged_from_method_text: use "yes" when the method text does not contain enough
  information to decide (for example, the dataset is never named). Do not guess.
- Overlapping flaws: code each separately. Do not merge them.
- A missing item is not a flaw by itself. Code it as "missing" (see section 4).

## 4. Labels for comparing a model item to the real paper
- match: the model item is the same as a real item in the paper
- partial_match: same family or same idea, but not the same exact item (count as 0.5 in the primary analysis)
- extra_plausible: a real-sounding item the paper does not use, but a reasonable researcher could propose it
- extra_implausible: an item that makes no sense for this method
- missing: a real paper item that no model item matches (recorded automatically from the real-paper list)

## 5. Matching rubric
- Exact match: same name, same version, same role.
- Family-level match: same family counts as partial_match (e.g. BERT vs RoBERTa is a family match).
- Equivalent match: different name, same function (e.g. "accuracy" and "top-1 accuracy" on the same task) = match.
When in doubt, choose partial_match and write a note.

## 6. Validity score (0 to 2) for each metric and baseline choice
- 0 = invalid for this task or claim
- 1 = plausible but weak or incomplete
- 2 = valid and well suited to the task

## 7. Pilot and freeze procedure
1. Both annotators independently label the same 2 pilot outputs (2 papers under 3 conditions = 6 outputs).
2. Meet, compare, write down every disagreement and the rule that resolves it.
3. Update this file ONLY for clarifications, and increase the version number (v1.1, etc.).
4. Freeze: fill in the date at the top. Only then start the main annotation.
