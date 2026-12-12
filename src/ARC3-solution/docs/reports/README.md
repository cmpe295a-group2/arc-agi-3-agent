# Reports: figures and tables

Figures and tables for the final report, and the scripts that make them. Each script reads
finished runs under `results/` (not in git) and writes here.

| File | What it is | Made by |
|---|---|---|
| `impact_levels.png` | levels at each step: the full budget and the first 5,000 actions | `make_impact_charts.py` |
| `impact_tiers.png` | the same, split into the 10 games the methods were built on and the 15 held out | `make_impact_charts.py` |
| `impact_efficiency.png` | levels against actions spent | `make_impact_charts.py` |
| `impact_by_game.png` | every game at every step | `make_impact_charts.py` |
| `impact_seed_totals.csv`, `impact_by_game.csv` | the numbers behind the four figures (each figure also has a PDF) | `make_impact_charts.py` |
| `runs.csv` | one row per run (1,963) of the 14 registered online tests, upgrade screen 3, the 20 Nov ladder and A0 run again, with the action at which each level was completed | `make_runs_table.py` |
| `report-notes.md` | the report's outline, evidence and cost tables, limits, outside numbers and credits | written by hand |
| `Goose_Semester2_Progress.docx`, `Goose_Upgrade_Options.docx`, `goose_options_comparison.png` | progress documents for the advisor, September 2026 | `make_progress_doc.py`, `make_upgrade_doc.py`, `make_options_chart.py` |
