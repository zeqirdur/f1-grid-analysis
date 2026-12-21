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
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Web API | Rain and temperature at race start |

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

1. Install Python 3.11+ (tested with 3.13) and the packages (`requirements-lock.txt` has the exact versions we used):
   ```
   pip install -r requirements.txt
   ```
2. Collect the data (about 5–10 minutes):
   ```
   python src/collect_data.py
   ```
3. Open the notebooks in order (`jupyter notebook notebooks/`).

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
| S1 – grid effect | Strong: Spearman ρ ≈ 0.77; podium rate front row 72 %, P7+ 2 %; 51.6 % of races won from pole. Each grid place back: −26 % podium odds. |
| S2 – street circuits | **Not** more decisive than permanent tracks (no significant difference); clusters do not follow the street/permanent label. |
| S3 – era | Grid **not** weaker since 2022 – rather slightly stronger (grid × era 2022–25: OR 0.925, p = 0.04). |
| S3 – rain | Weaker link in wet races (ρ 0.73 vs. 0.77), significant after Holm correction (p = 0.012); model: grid × wet OR 1.065, p = 0.04. Robust for thresholds 0.2–1.0 mm and without the 85 races with assumed start time. |
| Model (test 2025) | Accuracy 92 %, precision 77 %, recall 67 %, F1 0.72, ROC-AUC 0.934, PR-AUC 0.77 (grid only: ROC-AUC 0.930). Pre-race model without weather: ROC-AUC 0.933 (no leakage effect). Rolling validation 2023–2025: ROC-AUC 0.92–0.93. |

## AI usage

AI tools were used for code and presentation. See [docs/ai_usage_log.md](docs/ai_usage_log.md).
