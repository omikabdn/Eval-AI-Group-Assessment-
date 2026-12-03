# Analysis report

Outputs analysed: 48

## 1. Summary by condition (mean over outputs)

| condition | precision | recall | f1 |
|---|---|---|---|
| A | 0.489 | 0.344 | 0.400 |
| B | 0.467 | 0.349 | 0.394 |
| C | 0.523 | 0.385 | 0.440 |

## 2. Paired comparisons at paper level

Primary: A vs B. Secondary: A vs C and B vs C (Holm-adjusted across secondary tests).

| role | metric | comparison | n_papers | mean_diff | ci95_low | ci95_high | cohens_dz | wilcoxon_p | holm_p |
|---|---|---|---|---|---|---|---|---|---|
| primary | F1 | B minus A | 16 | -0.006 | -0.139 | 0.117 | -0.020 | 0.820 | nan |
| primary | Recall | B minus A | 16 | 0.005 | -0.110 | 0.115 | 0.021 | 0.776 | nan |
| secondary | F1 | C minus A | 16 | 0.041 | -0.080 | 0.164 | 0.155 | 0.495 | 1.000 |
| secondary | F1 | C minus B | 16 | 0.046 | -0.083 | 0.189 | 0.161 | 0.776 | 1.000 |
| secondary | Recall | C minus A | 16 | 0.042 | -0.068 | 0.156 | 0.173 | 0.442 | 1.000 |
| secondary | Recall | C minus B | 16 | 0.036 | -0.083 | 0.162 | 0.143 | 0.754 | 1.000 |

## 3. Item-level McNemar test (A vs B)

| comparison | n_real_items | both_recovered | only_A | only_B | neither | p_exact |
|---|---|---|---|---|---|---|
| A vs B | 96 | 15 | 23 | 23 | 35 | 1.000 |

## 4. Sensitivity checks (F1, A vs B)

| check | comparison | n_papers | mean_diff | ci95_low | ci95_high | cohens_dz | wilcoxon_p |
|---|---|---|---|---|---|---|---|
| partial matches counted as 0 | B minus A | 16 | -0.005 | -0.133 | 0.121 | -0.019 | 0.865 |
| partial matches counted as 1 | B minus A | 16 | -0.005 | -0.149 | 0.131 | -0.018 | 0.649 |
| truncated outputs excluded | B minus A | 16 | -0.006 | -0.139 | 0.117 | -0.020 | 0.820 |
| high-leakage papers excluded | B minus A | 16 | -0.006 | -0.139 | 0.117 | -0.020 | 0.820 |

## 5. Flaw rates (share of outputs with each flaw)

| flaw_type | A | B | C |
|---|---|---|---|
| wrong_metric | 0.062 | 0.062 | 0.000 |
| no_significance_test | 0.125 | 0.000 | 0.188 |
| data_leakage_in_plan | 0.000 | 0.000 | 0.062 |
| weak_baseline | 0.125 | 0.000 | 0.062 |
| unfair_comparison | 0.062 | 0.188 | 0.125 |
| missing_ablation | 0.000 | 0.062 | 0.062 |
| no_variance_or_seeds | 0.000 | 0.062 | 0.000 |
| no_data_split | 0.062 | 0.062 | 0.000 |
| metric_task_mismatch | 0.062 | 0.062 | 0.062 |
| low_statistical_power | 0.062 | 0.188 | 0.000 |

## 6. Inter-annotator agreement BEFORE adjudication

| component | n_items | percent_agreement | cohen_kappa | gwet_ac1 | krippendorff_alpha_validity |
|---|---|---|---|---|---|
| ablation | 22 | 1.000 | nan | nan | nan |
| baseline | 21 | 1.000 | 1.000 | 1.000 | nan |
| dataset | 12 | 0.917 | 0.852 | 0.884 | 0.853 |
| human_evaluation | 6 | 1.000 | nan | nan | nan |
| metric | 19 | 0.895 | 0.830 | 0.848 | 0.875 |
| significance_test | 6 | 1.000 | nan | nan | nan |

## Notes

- A positive mean_diff means the second condition scored higher.
- Report only the pre-registered primary test as the main result.
- Only report results from a run whose codebook was frozen before annotation.
