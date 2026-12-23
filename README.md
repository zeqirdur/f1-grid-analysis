# Does the Grid Decide the Race?

**Data Analytics project – ZHAW · Group 40 (Abilasan, Atheed, Duran)**

How strongly is the starting grid position associated with a podium finish in Formula 1 –
and does this differ between street and permanent circuits, regulation eras
(2000–2013, 2014–2021, 2022–2025) and wet vs. dry races?

## Data sources (collected by us)

| Source | Method | Content |
|---|---|---|
| [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1) (successor of Ergast) | Web API | Races, grid & finishing positions, constructors, points, circuit coordinates |
| [Wikipedia – List of Formula One circuits](https://en.wikipedia.org/wiki/List_of_Formula_One_circuits) | Web scraping | Circuit type (street / race / road circuit), length, turns |
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Web API | Rain and temperature in the first two race hours (ERA5 reanalysis, `models=era5`) |

## Project structure

```
f1-grid-analysis/
├── src/collect_data.py     # step 1: collects all raw data -> data/raw/
├── data/raw/               # raw CSV files from the three sources
├── data/f1.db              # SQLite database (created in notebook 01)
├── notebooks/              # 01 preparation · 02 EDA · 03 tests · 04 k-means · 05 model · 06 PostgreSQL
├── docs/                   # AI usage log, integration log
└── presentation/           # slides for the final video
```

## How to run

### 1. Requirements
- **Python 3.11 or newer** (tested with Python 3.13)
- For notebook 06 only: **PostgreSQL** (tested with PostgreSQL 16, 17 and 18)

### 2. Set up the project
```bash
git clone https://github.com/zeqirdur/f1-grid-analysis.git
cd f1-grid-analysis
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt          # or requirements-lock.txt for the exact versions we used
```

### 3. Data
The raw data is **already included** in `data/raw/`, so the notebooks run without any new download.
`python src/collect_data.py` skips files that already exist; `python src/collect_data.py --force` downloads
everything again from the three sources (about 5–10 minutes; results can differ slightly if the sources change).

### 4. Run the notebooks in this order
```bash
jupyter notebook notebooks/
```

| Notebook | Creates |
|---|---|
| `01_preparation.ipynb` | `data/analysis_table.csv`, `data/f1.db` (SQLite), `docs/integration_log.md` |
| `02_eda.ipynb` | figures in `presentation/figures/`, `presentation/circuit_map.html` |
| `03_tests.ipynb` | `data/test_results.csv`, `data/race_level_tests.csv`, `data/sensitivity_weather.csv` |
| `04_kmeans.ipynb` | `data/circuit_clusters.csv` |
| `05_model.ipynb` | `data/model_metrics.csv`, `data/odds_ratios.csv`, `data/model_comparison.csv`, `data/rolling_validation.csv` |
| `06_postgresql.ipynb` | tables in PostgreSQL (optional, see below) |

Notebooks 01–05 need only Python. Run 01 first; 02–05 read its output.

### 5. PostgreSQL (notebook 06)
1. Install PostgreSQL and create an **empty database `f1`** (e.g. in pgAdmin: *Databases → Create → Database…*).
2. Default connection: `localhost:5432`, user `postgres`, database `f1`. Other values can be set with the
   environment variables `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE`.
3. The password is asked when the notebook runs, or read from the environment variable `PGPASSWORD`.
   It is never stored in the notebook.

> ⚠ Notebook 06 **deletes and recreates** the tables `circuits`, `races`, `results` and `weather` in the target
> database, so it can be run more than once. Use a separate database for this project.

The saved output of notebook 06 shows the PostgreSQL version of the machine on which it was last run.

## Status

- [x] Concept presentation (1 Dec 2026)
- [x] Data collection (503 races, 10,550 driver-race rows, 38 circuits, 2000–2025; analysis: 502 races and 10,510 rows after excluding the 2005 US GP and 20 non-starters)
- [x] Data preparation, integration & SQLite (`01_preparation.ipynb`)
- [x] EDA & map (`02_eda.ipynb`, interactive map: `presentation/circuit_map.html`)
- [x] Statistical tests with Holm correction (`03_tests.ipynb`)
- [x] k-means clustering of circuits (`04_kmeans.ipynb`)
- [x] Logistic regression & evaluation on season 2025 (`05_model.ipynb`)
- [x] PostgreSQL database with keys, joins, aggregations and a window function (`06_postgresql.ipynb`)
- [ ] Final video presentation

## Main results

| Sub-question | Result |
|---|---|
| S1 – grid effect | Strong: Spearman ρ ≈ 0.77 (drivers who finish); podium rate front row 72 %, P7+ 2 %; 51.6 % of races won from pole. Each grid place back: −25 % podium **odds**. The grid is the strongest single factor (pseudo R² alone 0.40 vs. 0.34 for car strength); car strength adds important extra information. |
| S2 – street circuits | **Not** more decisive than permanent tracks (no significant difference, pooled or per race); clusters do not follow the street/permanent label. |
| S3 – era | Grid **not** weaker since 2022. The front row's podium rate rose from 67 % to 78 % (significant, also per race); the model interaction grid × era 2022–25 (OR 0.928) is only a trend (cluster-robust p = 0.16). |
| S3 – rain | 62 wet races. Weaker link in wet races (ρ 0.74 vs. 0.77), same direction in all sensitivity variants, but **not significant**: pooled Fisher z after Holm p = 0.12, with races as the unit p = 0.21, model interaction grid × wet cluster-robust p = 0.37 → a **trend**, not a confirmed effect. |
| Model (test 2025) | Accuracy 92 %, precision 76 %, recall 67 %, F1 0.71, ROC-AUC 0.933, PR-AUC 0.77 (grid only: ROC-AUC 0.930). Pre-race model without weather: ROC-AUC 0.933 (no leakage effect). Rolling validation 2023–2025: ROC-AUC 0.92–0.93. |

All results are associations, not causal effects.

## AI usage

AI tools were used for code and presentation. See [docs/ai_usage_log.md](docs/ai_usage_log.md).
