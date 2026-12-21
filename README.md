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
├── notebooks/              # 01 preparation · 02 EDA · 03 tests · 04 k-means · 05 model
├── docs/                   # AI usage log, integration log
└── presentation/           # slides for the final video
```

## How to run

1. Install Python 3.10+ and the packages:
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
- [x] Data collection script
- [ ] Data preparation, integration & SQLite
- [ ] EDA & map
- [ ] Statistical tests
- [ ] k-means
- [ ] Logistic regression & evaluation
- [ ] Final video presentation

## AI usage

AI tools were used for code and presentation. See [docs/ai_usage_log.md](docs/ai_usage_log.md).
