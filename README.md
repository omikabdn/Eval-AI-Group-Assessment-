Note for Examiner and Instructions to run the project :

Before performing a new fresh run , delete the below files 
 1)delete redacted only if present, rest its fine if absent
 data/redacted_methods/D1-P03-Redacted-Method.md
 data/redacted_methods/D1-P04-Redacted-Method.md
 data/redacted_methods/D1-P05-Redacted-Method.md
 data/redacted_methods/D2-P06-Redacted-Method.md
 data/redacted_methods/D2-P07-Redacted-Method.md
 data/redacted_methods/D2-P08-Redacted-Method.md
 data/redacted_methods/D2-P09-Redacted-Method.md
 data/redacted_methods/D2-P10-Redacted-Method.md
 data/redacted_methods/D3-P11-Redacted-Method.md
 data/redacted_methods/D3-P12-Redacted-Method.md
 data/redacted_methods/D3-P13-Redacted-Method.md
 data/redacted_methods/D3-P14-Redacted-Method.md
 data/redacted_methods/D3-P15-Redacted-Method.md
 data/redacted_methods/D3-P16-Redacted-Method.md

 2)outputs/blinded   delete all json files inside it (keeping the outer folder)

 3)outputs/figures  delete all .png inside it (keeping the outer folder)

 4)outputs/parsed   delete all .json and the last validation_report.csv inside it (keeping outer folder)

 5)outputs/private/private   delete blind_key.json 

 6)outputs/raw  delete generations.jasonl 

 7)outputs/tables delete all .csv files inside it (keep the outer folder)

 8)outputs/analysis_report.md  delete this .md file



Commands to run :

python -m venv .venv

source venv/bin/activate

pip install -r requirements.txt

python src/run_pipeline.py --full    (ensure all P01.md to P16.md) are present in the data/redacted methods before running (takes almost 10-15 mins to complete)


If gold_annotations.csv , real_items_gold.csv , annotation_sheet_Omik.csv, annotation_sheet_Omkar.csv are just blank templates in the outputs/annotations  & outputs/gold.
go to the Anno2COPY and Gold2COPY folder and copy those files from there to the outputs/annotations   outputs/gold

python src/run_pipeline.py --analyze

DONE , Outputs are stored in the Outputs folder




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

