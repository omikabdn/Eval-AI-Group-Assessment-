# Annotation guide (for Omik and Omkar)

You do NOT need to be a statistician to do this. You are reading a paper, then reading an AI's proposed
plan for that paper, and marking the matches. Work slowly. There are no tricks.

## What you will receive
- annotation_sheet_<your name>.csv : one row per item the AI proposed. Each row has a blind code
  (for example 482913). You do NOT know which prompt produced it. Keep it that way: never try to guess.
- real_evaluation_template_<your name>.csv : empty slots for the REAL items in each paper.

## Step by step

### Step 1: Fill in the REAL paper evaluation first (before looking at any AI answer)
1. Open the original paper (the full version, not the redacted text).
2. Read its evaluation section (experiments, results, datasets, metrics, ablations, significance tests).
3. In real_evaluation_template_<your name>.csv, fill in one row per real item:
   - item_name_from_paper: the name as the paper uses it (e.g. "ResNet-50", "F1-score")
   - component: baseline / dataset / metric / ablation / significance_test / human_evaluation
   - real_item_id: keep the pre-filled ID (P01-R1, P01-R2 ...). Delete unused slots, or leave them blank.
4. Do this for every paper. Do not look at the AI sheet yet.

### Step 2: Label each AI item in annotation_sheet_<your name>.csv
For each row:
1. Read item_name_from_model.
2. Decide the label (see codebook section 4):
   - match / partial_match / extra_plausible / extra_implausible
3. If the label is match or partial_match, copy the matching real_item_id from your template.
   Leave real_item_id blank for extra_* labels.
4. validity_score_0_2: 0, 1 or 2 (codebook section 6). Leave blank for human_evaluation rows if not needed.
5. flaw_type: write any flaws from codebook section 2, separated by semicolons. Leave blank if none.
6. flaw_notes: one short sentence explaining the flaw or the label. Helpful but optional.
7. cannot_be_judged: "yes" or "no".

### Step 3: Special rows
- A row called "parse_failure" means the AI answer could not be read as JSON. Label every other column
  as blank, and write "parse failure" in flaw_notes.
- A row called "human_evaluation" says whether the AI thought human evaluation was needed.
  Compare it with the paper's own evaluation.

### Step 4: Rules that matter
- Work independently. Do not talk to the other annotator until both files are complete.
- Do not change the blind codes or the annotation_id values.
- If the paper's own evaluation is weak, label the AI item fairly anyway. Do not give credit for a
  real but weak paper item; use the validity score for that. Note weakness in flaw_notes.
- If unsure, pick the cautious label and write a note. Never leave the label blank.

### Step 5: Hand in your two files by the date your supervisor gives you.

## After both of you finish
1. Agreement is calculated automatically (step 7 of the project). Do not do this by hand.
2. Meet and go through every row where your labels differ.
3. Agree on one label per row, and save the agreed results as outputs/gold/gold_annotations.csv
   (same columns as your sheet, plus the blind_code column kept as is).
4. Save the agreed real-paper list as outputs/gold/real_items_gold.csv
   (columns: paper_id, real_item_id, component, item_name_from_paper).
5. Note every disagreement and how it was resolved in your methods notes (this matters for the thesis).
