# Integration log

Required for minimum requirement 2: matching keys, joining, resolving inconsistencies,
number of records lost or gained. Filled in by notebook `01_preparation.ipynb`.

## Matching keys

| Join | Key | Notes |
|---|---|---|
| Jolpica results ↔ Wikipedia circuits | Wikipedia article link of the circuit (fallback: manual mapping) | to be filled |
| Jolpica results ↔ Open-Meteo weather | season + round (weather fetched with circuit coordinates and race date/time) | to be filled |

## Records

| Step | Records before | Records after | Lost / gained | Reason |
|---|---|---|---|---|
| Raw Jolpica results 2000–2025 | | | | |
| Join Wikipedia circuit type | | | | |
| Join weather | | | | |
| Final analysis table | | | | |

## Decisions

- Pit-lane starts (grid 0) are recoded to the last grid position of that race.
- DNFs stay in the data (no podium) and are flagged.
- Sprint races are not part of the data (the results endpoint only contains Grands Prix).
- Car strength = constructor points before the race (no future information).
