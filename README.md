# Study project - technical quick reference

For the full plain-English walkthrough, read GUIDE_FOR_BEGINNERS.md first.

Order of steps (run from the project folder):

| Step | Command | What it does |
|---|---|---|
| 3 | `python src/03_token_check.py` | Size and leftover-identifier check |
| 4 | `python src/04_run_generations.py --pilot --dry-run` | Count calls and tokens, call nothing |
| 4 | `python src/04_run_generations.py --pilot --variance` | Pilot run (2 papers) |
| 5 | `python src/05_validate_outputs.py` | Check JSON validity |
| 6 | `python src/06_build_annotation_sheet.py` | Build blind sheets for annotators |
| 4 | `python src/04_run_generations.py --full --variance` | Full run (all papers) |
| 7 | `python src/07_analysis.py --make-dummy` | Test the analysis on fake data |
| 7 | `python src/07_analysis.py` | Real analysis (after gold files exist) |
| 8 | `python src/08_power_simulation.py` | Power curve for N=16 |

Setup: `pip install -r requirements.txt`, then copy `.env.example` to `.env` and paste your key.
Settings live in `config.yaml`. Prompts live in `prompts/`. Codebook lives in `codebook/`.
Never edit files in `outputs/raw/`. Those are the record of what the model said.
