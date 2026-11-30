# Complete beginner's guide: running your study project

This guide assumes you have never used a "terminal", never installed Python, and never
touched an API. Follow it in order. Do not skip a step, even if it looks too easy.

---

## Part 0. The big picture (read this first)

Your study asks one question: **Can an AI propose a good experiment plan just by reading a
research paper's methods section?**

The project does five things:

1. **Reads** your 16 redacted papers (the methods text only, names removed).
2. **Asks** an AI (Gemma, through the Krutrim service) to write an evaluation plan for each paper,
   in three different ways (Condition A, B, C).
3. **Saves** every answer exactly as the AI wrote it.
4. **Hands** the answers to two people, Omik and Omkar, who compare them with the real
   experiments in each paper. They do not know which way (A, B or C) produced each answer.
5. **Calculates** the results: which way worked best, and how sure we can be.

The code does steps 2, 3, 4 and 5 for you. Steps 1 and 4 (human work) are done by you and your team.

### The folder you are looking at

| Folder or file | What it is | Do you edit it? |
|---|---|---|
| `GUIDE_FOR_BEGINNERS.md` | This guide | No |
| `README.md` | Short technical cheat sheet | No |
| `config.yaml` | All the settings in one place | **Yes**, a few lines (see Part 3) |
| `requirements.txt` | The list of helper programs to install | No |
| `.env.example` | Template for your secret API key | Copy it once (Part 3) |
| `data/redacted_methods/` | **Put your 16 `.md` paper files here** | Yes, you add files here |
| `prompts/` | The exact instructions given to the AI | Only when freezing (Part 8) |
| `codebook/` | Rules for Omik and Omkar | Yes, during the pilot |
| `src/` | The code. Scripts numbered 03 to 08 | No |
| `outputs/` | Everything the code produces | No (the code writes here) |

---

## Part 1. What you need

- A computer (Windows 10/11, or a Mac). Your internet connection must be working.
- Your **Krutrim API key** (a long secret code that lets the program use the AI).
  Get it from your Krutrim Cloud account dashboard (look for "API keys" or similar). If you
  cannot find it, ask whoever set up your account.
- Your **16 redacted paper files**, each saved as `.md` (plain text with Markdown).
- About 1 to 2 hours for the setup, and some waiting time while the AI works.

---

## Part 2. Install the tools (one time only)

### 2.1 Install Python
1. Go to **https://www.python.org/downloads/** and download the latest Python 3 (3.10 or newer).
2. Run the installer.
3. **Windows only, very important:** on the first screen, tick the box **"Add python.exe to PATH"**
   before pressing Install.
4. Finish the installation.

### 2.2 Open a terminal in the project folder
A terminal is a window where you type commands. Think of it as typing instructions instead of clicking.

**Windows:**
1. Open the project folder `study_project` in File Explorer.
2. Click the address bar at the top, type `powershell`, and press Enter.
   A blue window opens, already in the right folder.

**Mac:**
1. Open **Finder**, find the `study_project` folder.
2. Open the **Terminal** app (press Command + Space, type `Terminal`, press Enter).
3. Type `cd ` (with a space after it), then drag the `study_project` folder onto the Terminal
   window, then press Enter.

To check you are in the right place, type the command below and press Enter. You should see
a list that includes `config.yaml`:

- Windows: `dir`
- Mac: `ls`

### 2.3 Install the helper programs
Type the command for your system and press Enter. Wait for it to finish (a few minutes).

- **Windows:** `py -m pip install -r requirements.txt`
- **Mac:** `python3 -m pip install -r requirements.txt`

If you see a red error saying "externally-managed-environment" (common on Mac), use:
`python3 -m pip install --break-system-packages -r requirements.txt`

From now on, in this guide:
- on **Windows**, type `py` instead of `python`
- on **Mac**, type `python3` instead of `python`

---

## Part 3. Set up your secret key and settings

### 3.1 Create the key file
1. In the `study_project` folder, make a copy of `.env.example` and name the copy exactly `.env`.
   (Windows may hide the extension. If you get a file called `.env.txt`, rename it to `.env`.)
2. Open `.env` in Notepad (or any text editor). Replace `paste_your_key_here` with your real key.
   Keep the word `KRUTRIM_API_KEY=` in front of it.
3. Save and close.

**Never share this file, post it, or put it in an email.** Anyone with it can spend your credit.

### 3.2 Put your papers in place
Copy your 16 `.md` files into the folder `data/redacted_methods/`.

Their names should be `P01.md`, `P02.md` ... `P16.md`. If they have other names, that is fine,
as long as there are exactly 16 files and each is a `.md` file. The code uses the name
(without `.md`) as the paper's ID.

### 3.3 Check the settings file
Open `config.yaml` in Notepad. Check these three things:

1. `base_url:` should be `https://cloud.krutrim.cloud/v1`. If Krutrim's documentation gives a
   different address, change it here (and only here).
2. `name:` should be `google/gemma-4-31b-it`. Check this matches the exact model name in
   your Krutrim dashboard.
3. `cutoff_year:` is currently `"VERIFY_FROM_CARD"`. Open the model's page on Krutrim (or the
   model card) and find the date its training data ends. Type that year as a plain number, e.g.
   `cutoff_year: 2025`. Your papers are from late 2025 to 2026, so they should be after the cutoff.

Do not change anything else for now.

---

## Part 4. Step 3: Check the papers (no AI, no cost)

In the terminal, type:

- Windows: `py src\03_token_check.py`
- Mac: `python3 src/03_token_check.py`

You will see a table. What it means:

- **method** = how many "tokens" (roughly, word-pieces) each paper has.
- **A / B / C total** = size of the whole request, including the instructions.
- **status OK** = fine. **WARN** = long but still sent. **FAIL** = too long; shorten that file.

It also prints **WARN** lines if it finds leftover traces of author names or links in a paper.
Open that paper by hand and remove the trace yourself. The code never edits your files.

If it says "Condition C contains persona words", someone changed the C prompt. Fix the file in
`prompts/condition_C.txt`.

---

## Part 5. Step 4a: Dry run (still no AI, no cost)

A dry run only counts. It tells you how many calls the program will make and roughly how many
tokens they use, so there are no surprises.

- Windows: `py src\04_run_generations.py --pilot --dry-run`
- Mac: `python3 src/04_run_generations.py --pilot --dry-run`

You will see "API calls planned". For the pilot (2 papers) that should be **12** calls.
If the number looks wrong, stop and ask for help.

---

## Part 6. Step 4b: The pilot run (the first real AI calls)

The pilot runs only 2 papers (P01 and P02), so you can test everything cheaply before the full run.

- Windows: `py src\04_run_generations.py --pilot --variance`
- Mac: `python3 src/04_run_generations.py --pilot --variance`

What happens:
- You will see lines like `[3/30] P01 A greedy seed=42 run=1`. Each line is one call.
- Between calls the program waits 1 second. This is normal.
- If you see "Temporary problem ... retry", the service is busy. The program waits and tries again.
- If you see "failed", that call did not work. Run the same command again later. It skips the
  successful calls and retries only the failed ones.
- The pilot runs about 30 calls including the variance runs. It may take 10 to 20 minutes.

Optional extra test (only if you want to test the wording variants):
`py src\04_run_generations.py --pilot --paraphrases` (Mac: `python3 src/04_run_generations.py --pilot --paraphrases`)

When it finishes, you can look at the raw answers in `outputs/raw/generations.jsonl`.
Do not edit that file.

---

## Part 7. Step 5: Check the answers

- Windows: `py src\05_validate_outputs.py`
- Mac: `python3 src/05_validate_outputs.py`

It reads every answer and checks that it is valid JSON with the required parts.
At the end it prints counts such as "fully valid", "repaired", "invalid" and "cut off".

Open `outputs/parsed/validation_report.csv` in Excel. Each row is one answer.

- `valid_json = True` and empty `missing_keys` = perfect.
- `repaired = True` = the answer had extra text around the JSON, which the program removed. Fine.
- `truncated = True` = the AI ran out of space mid-answer. Note these; they are reported later.
- Invalid answers are kept and flagged. Nothing is deleted.

If many answers are invalid, stop and check `outputs/raw/generations.jsonl` by eye.
This usually means the model name or address is wrong.

---

## Part 8. Freeze the codebook and prompts (very important)

This is what makes the study scientifically valid. Think of it like writing your predictions
down before the experiment.

1. Read `codebook/codebook_v1.md` and `codebook/annotation_guide.md` together with Omik and Omkar.
2. Step 6 builds the sheets from the pilot answers (the next Part shows how). Each of you labels
   the **same two pilot papers** on your own.
3. Meet and compare. Write down every disagreement and the rule that settles it.
4. Update the codebook only for clarifications. Give the new version a new number (v1.1).
5. When everyone agrees, **write the freeze date** at the top of `codebook_v1.md` and sign it.
6. Do not change the prompts in `prompts/` after this point. Do not change the codebook after
   the main annotation starts, except through a new version that you report in your thesis.

---

## Part 9. Step 6: Build the sheets for Omik and Omkar

- Windows: `py src\06_build_annotation_sheet.py`
- Mac: `python3 src/06_build_annotation_sheet.py`

This creates files in `outputs/annotations/`:

- `annotation_sheet_Omik.csv` and `annotation_sheet_Omkar.csv`: one row per item the AI proposed.
  Each row has a **blind code** only. The condition (A, B or C) is hidden.
- `real_evaluation_template_Omik.csv` and `real_evaluation_template_Omkar.csv`: empty slots
  for the real items in each paper.
- Give each person their own two files. Never give out `outputs/private/` (it holds the answer key).

Open these in Excel. Save as Excel workbook or CSV as you prefer, but keep the same columns.

### What Omik and Omkar do (plain version)
Full rules are in `codebook/annotation_guide.md`. In short:
1. **First**, read the real paper's evaluation section and fill in the real template.
2. **Then**, open their sheet and, for each row, pick a label: `match`, `partial_match`,
   `extra_plausible` or `extra_implausible`.
3. For a match, copy the matching real item ID from the template.
4. Give a validity score 0, 1 or 2, and write any flaws.
5. Work alone until both sheets are complete. Then meet.

---

## Part 10. Step 4c: The full run (all 16 papers)

Only do this after the codebook is frozen.

- Windows: `py src\04_run_generations.py --full --variance`
- Mac: `python3 src/04_run_generations.py --full --variance`

This makes about **240 calls** (48 main answers, each asked twice to check the AI gives the same
answer, plus the random-variance runs). Expect roughly 1 to 2 hours. It is safe to stop and restart;
it picks up where it left off.

Before you start, run the dry run for the full study to see the call count and token estimate:
`py src\04_run_generations.py --full --variance --dry-run`

Then do again:
- Step 3 (check the papers)
- Step 5 (validate outputs)
- Step 6 (build the sheets)

Note: running the full run rebuilds the blinded files and the answer key, so the pilot practice
sheets no longer match. That is expected. Annotators use the new full sheets for the real work.

---

## Part 11. Annotation (Omik and Omkar, independently)

Follow `codebook/annotation_guide.md`. Real-paper template first, then the sheet.
Do not talk to each other until both are complete.

---

## Part 12. Agree the final answers (adjudication) and save the gold files

After both sheets are done, meet and agree one label per row. This "agreed version" is called
the **gold set**. Save two files in `outputs/gold/`:

**File 1: `gold_annotations.csv`** (one row per model item)
Use the same columns as the annotation sheet: `annotation_id, paper_id, source_filename, domain,
blind_code, component, item_name_from_model, item_name_from_paper, real_item_id, label,
validity_score_0_2, flaw_type, flaw_notes, cannot_be_judged`. Put the agreed value in each row.
Leave out `annotator_id`.

**File 2: `real_items_gold.csv`** (the agreed real items)
Columns: `paper_id, real_item_id, component, item_name_from_paper`. Only rows that are real items.

Tips:
- Keep the blind_code values exactly as they are.
- Save the file as CSV (in Excel: File > Save As > CSV UTF-8).
- Write down every disagreement and how it was settled. Your thesis needs this.

---

## Part 13. Step 7: The analysis

**First, practise on fake data** (recommended, do this before the real analysis):

- Windows: `py src\07_analysis.py --make-dummy`
- Mac: `python3 src/07_analysis.py --make-dummy`

This creates fake data and a report marked "DUMMY DATA". Its only purpose is to show you what the
outputs look like. The numbers mean nothing.

**Then, the real analysis** (once the gold files exist):

- Windows: `py src\07_analysis.py`
- Mac: `python3 src/07_analysis.py`

Results go to:
- `outputs/tables/` : spreadsheets with every number (open in Excel)
- `outputs/figures/` : charts (images)
- `outputs/analysis_report.md` : the written summary (open in Notepad or any editor)

### How to read the main result
- **mean_diff** = the average gain of B over A on the F1 score. A positive number means B did better.
- **ci95_low / ci95_high** = the range where the true gain probably lies. If the range does not include
  zero, the gain is probably real.
- **cohens_dz** = how big the gain is compared with the noise. Roughly: 0.2 small, 0.5 medium, 0.8 large.
- **wilcoxon_p** = how surprising the result would be if there were no real difference. Below 0.05 is
  the usual threshold.
- **holm_p** = the same p-value adjusted for running several tests. Used for the secondary comparisons.
- The **Agreement** section shows how often Omik and Omkar agreed before they met. Low agreement means the
  codebook needs clearer rules.

Report only the **primary test** (A vs B) as your main result. Everything else is supporting evidence.

---

## Part 14. Step 8: Power check (optional but useful for your thesis)

- Windows: `py src\08_power_simulation.py`
- Mac: `python3 src/08_power_simulation.py`

It shows how likely the study is to detect a real difference with 16 papers. Look at the row
"16" in the table. The chart is saved in `outputs/figures/power_curve.png`.
This is a planning tool; you can run it at any time.

---

## Part 15. Things you must decide (read before the full run)

1. **The word "leakage" appears in the schema.** The output format has a field called
   `leakage_risks`. Condition C is supposed to avoid the words "leakage" and "reviewer", so the
   schema word may act as a hint to the model. Two options:
   - (a) keep it, and report this as a limitation in your thesis; or
   - (b) rename the field in `prompts/output_schema.txt` to `data_split_risks` before the pilot.
   Choose one, and then never change it.
2. **Model name and address.** Confirm both in the Krutrim documentation.
3. **Cutoff year.** Fill in `cutoff_year` after checking the model card.
4. **Costs.** The full run plus determinism checks is about 240 calls. The dry run prints token
   totals. Multiply by your provider's price per token.
5. **Pre-registration.** Write down, with a date, the primary outcome (per-paper F1), the test (A vs B),
   the codebook version and the prompts you will use, before the full run.

---

## Part 16. When something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| `'py' is not recognized` (Windows) | Python not on PATH | Reinstall Python, tick "Add python.exe to PATH" |
| `No module named ...` | A helper program is missing | Run the install command in Part 2.3 again |
| `KRUTRIM_API_KEY is not set` | `.env` missing or wrong | Check Part 3.1 (file must be named exactly `.env`) |
| `expected 16 .md files` | Wrong number or name of files | Check the folder `data/redacted_methods/` |
| `folder not found` | The data folder is missing | Create `data/redacted_methods/` and add the files |
| `HTTP 401` | Key is wrong or expired | Copy the key again from the dashboard |
| `HTTP 404` | Model name or address is wrong | Check `config.yaml` (Part 3.3) |
| `Temporary problem ... retry` | The service is busy | Wait. The program retries automatically |
| `gave up after 3 retries` | Service unavailable for a while | Run the same command again later |
| `refusal` warning | The AI declined to answer | Look at that answer by hand in the raw file |
| `cut off at the token limit` | Answer was too long | Keep it, it is reported; tell your supervisor |
| `Missing file: ... gold_annotations.csv` | Analysis started too early | Finish Part 12 first, or use `--make-dummy` |
| Two numbers differ between runs | Greedy decoding is not perfectly repeatable | The determinism check records this, report it |

If you are stuck: copy the full error message (everything in red or the last 10 lines),
and ask for help. Do not try to "fix" the code by guessing.

---

## Part 17. Glossary (plain words)

- **API**: a way for one program to ask another service (here, Krutrim's AI) for an answer.
- **API key**: your personal password for that service. Keep it secret.
- **Terminal / PowerShell**: a window where you type commands.
- **Python**: the programming language the scripts are written in.
- **Token**: roughly a word or a piece of a word. Used to measure size and cost.
- **JSON**: a structured text format with brackets and quotation marks. The AI must answer in it.
- **JSONL**: one JSON record per line. The raw answers file.
- **Temperature**: how random the AI's word choice is. 0 = always the same. 0.7 = varied.
- **Seed**: a number that sets the starting point of randomness, so a run can be repeated.
- **Greedy run**: the main run, temperature 0.
- **Variance run**: runs with random settings, to see how much answers vary.
- **Blind code**: a random number that replaces the condition name, so annotators cannot guess.
- **Gold set**: the final, agreed labels after Omik and Omkar resolve their differences.
- **Precision**: of the items the AI proposed, how many were right.
- **Recall**: of the real items in the paper, how many the AI found.
- **F1**: a single score that balances precision and recall (1 is perfect, 0 is useless).
- **Cohen's kappa / Gwet's AC1 / Krippendorff's alpha**: ways of measuring how much two annotators agree,
  beyond luck.
- **Holm correction**: an adjustment that keeps false alarms down when you run several tests.
- **Bootstrap**: a way to estimate uncertainty by repeatedly resampling your papers.
- **Pre-registration**: writing down your plan before seeing results, so you cannot change it afterwards.
