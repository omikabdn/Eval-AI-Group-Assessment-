# Analysis report

Outputs analysed: 48

## 1. Summary by condition (mean over outputs)

| condition | precision | recall | f1 |
|---|---|---|---|
| A | 0.591 | 0.520 | 0.544 |
| B | 0.584 | 0.501 | 0.531 |
| C | 0.589 | 0.568 | 0.571 |

## 2. Paired comparisons at paper level

Primary: A vs B. Secondary: A vs C and B vs C (Holm-adjusted across secondary tests).

| role | metric | comparison | n_papers | mean_diff | ci95_low | ci95_high | cohens_dz | wilcoxon_p | holm_p |
|---|---|---|---|---|---|---|---|---|---|
| primary | F1 | B minus A | 16 | -0.013 | -0.080 | 0.073 | -0.077 | 0.256 | nan |
| primary | Recall | B minus A | 16 | -0.019 | -0.083 | 0.065 | -0.123 | 0.073 | nan |
| secondary | F1 | C minus A | 16 | 0.027 | -0.035 | 0.121 | 0.159 | 0.861 | 1.000 |
| secondary | F1 | C minus B | 16 | 0.040 | -0.014 | 0.092 | 0.362 | 0.175 | 0.526 |
| secondary | Recall | C minus A | 16 | 0.048 | -0.022 | 0.152 | 0.259 | 0.508 | 1.000 |
| secondary | Recall | C minus B | 16 | 0.068 | 0.015 | 0.117 | 0.641 | 0.041 | 0.163 |

## 3. Item-level McNemar test (A vs B)

| comparison | n_real_items | both_recovered | only_A | only_B | neither | p_exact |
|---|---|---|---|---|---|---|
| A vs B | 199 | 100 | 18 | 19 | 62 | 1.000 |

## 4. Sensitivity checks (F1, A vs B)

| check | comparison | n_papers | mean_diff | ci95_low | ci95_high | cohens_dz | wilcoxon_p |
|---|---|---|---|---|---|---|---|
| partial matches counted as 0 | B minus A | 16 | -0.027 | -0.102 | 0.059 | -0.149 | 0.245 |
| partial matches counted as 1 | B minus A | 16 | -0.002 | -0.068 | 0.087 | -0.009 | 0.334 |
| truncated outputs excluded | B minus A | 16 | -0.013 | -0.080 | 0.073 | -0.077 | 0.256 |
| high-leakage papers excluded | B minus A | 16 | -0.013 | -0.080 | 0.073 | -0.077 | 0.256 |

## 5. Flaw rates (share of outputs with each flaw)

| flaw_type | A | B | C |
|---|---|---|---|
| wrong_metric | 0.000 | 0.000 | 0.062 |
| no_significance_test | 0.000 | 0.000 | 0.000 |
| data_leakage_in_plan | 0.000 | 0.000 | 0.000 |
| weak_baseline | 0.250 | 0.375 | 0.312 |
| unfair_comparison | 0.062 | 0.125 | 0.125 |
| missing_ablation | 0.000 | 0.000 | 0.000 |
| no_variance_or_seeds | 0.000 | 0.000 | 0.000 |
| no_data_split | 0.000 | 0.000 | 0.000 |
| metric_task_mismatch | 0.250 | 0.375 | 0.188 |
| low_statistical_power | 0.000 | 0.000 | 0.000 |

## 6. Inter-annotator agreement BEFORE adjudication

| component | n_items | percent_agreement | cohen_kappa | gwet_ac1 | krippendorff_alpha_validity |
|---|---|---|---|---|---|
| ablation | 178 | 0.865 | 0.767 | 0.810 | -0.017 |
| baseline | 173 | 0.879 | 0.811 | 0.845 | 0.828 |
| dataset | 102 | 0.912 | 0.847 | 0.876 | 0.745 |
| human_evaluation | 47 | 0.936 | 0.843 | 0.920 | nan |
| metric | 156 | 0.840 | 0.766 | 0.792 | 0.867 |
| parse_failure | 1 | 1.000 | nan | nan | nan |
| significance_test | 61 | 0.934 | 0.465 | 0.925 | -0.052 |

## Notes

- A positive mean_diff means the second condition scored higher.
- Report only the pre-registered primary test as the main result.
- Only report results from a run whose codebook was frozen before annotation.
