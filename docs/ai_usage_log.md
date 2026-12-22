# AI usage log

Required for the project (minimum requirement 8 and video criterion 6):
which AI tools we used, for what, advantages, disadvantages, and where AI did not work.
Add an entry every time you use AI.

| Date | Who | Tool | What for | What worked well | Problems / what did not work |
|---|---|---|---|---|---|
| Nov 2026 | Group | Claude | Brainstorming project ideas, choosing a topic | Many ideas quickly, ranked by feasibility | Some data sources had to be checked by hand |
| Nov 2026 | Group | Claude | Concept slides (design, structure) and speaker script | Fast, consistent design; covered all grading criteria | First design looked too "generic" – asked for a redesign |
| Dec 2026 | Group | Claude | Data collection script (`src/collect_data.py`) | Working code for 3 sources incl. rate limits and retries | AI could not test against the real APIs (no internet access) – we ran it ourselves |
| 21 Dec 2026 | Duran | Claude | Notebooks 01–05: cleaning, integration, SQLite, EDA, map, tests, k-means, logistic regression, interpretation | Complete, runnable analysis in a few hours; good explanations of methods | Wikipedia link parsing failed at first (absolute links) and 3 circuits had to be mapped by hand; weather API was slow because of rate limits; results contradicted 2 of our hypotheses – AI had to correct its own expectations |
| Dec 2026 | Abilasan | ChatGPT | Review the Moodle requirements and plan data integration | Turned the grading criteria into a checklist and identified questions about missing start times and driver status. | Suggested research questions needed checking against the original concept. We retained the original wording. |
| Dec 2026 | Abilasan | Codex | Test the initial collector and a separate SQLite and PostgreSQL pilot | The pilot preserved all 42 entries from two races. Both databases returned the same grouped counts. | The first scraper returned 78 circuits but no article URLs because it only accepted relative links. Testing the actual fields exposed this issue. |
| Dec 2026 | Abilasan | ChatGPT and Codex | Review model inputs and reproduce the group notebooks at commit 2b2e284 | All 69 code cells ran in a separate environment. All eight generated CSV files matched the repository byte for byte. | Rain during the race is unavailable at the start. We distinguished the retrospective model from the pre-race model. The test used Python 3.13.15 and existing raw files. The parent process returned code 1 after the checks, so notebook outputs and database shutdown were verified separately. |
| Dec 2026 | Abilasan | ChatGPT and Codex | Compare the video script with the updated analysis and draft this log | Identified a stale count on slide 5 in the script and prepared corrected wording. | Earlier materials still used 10,530 entries before the additional non-starter filter. Script figures must be checked against the final data. |
| Dec 2026 | Abilasan | Codex | Compare commit 95d8444 with the tested version 2b2e284 and review the submission files | Identified changes to four notebooks, the README and the presentation. Checked the AI slide and the evidence appendix against the course requirements. | The previous execution test covers 2b2e284 only. The revised PDF still lists only Claude and ends with sources. |
| Nov–Dec 2026 | Atheed | Claude | Explaining the weekly module slides, preparing the concept presentation, finding usable sources, project analyses; checking and completing the project material (conflicts, inconsistencies, figures) | The analyses, the search for usable sources and the final check, which showed where figures were outdated | No specific error found, but results could not be used unchecked: we had to check the charts for plausibility |

## Summary for the presentation

- **Advantages:** Faster prototyping, explanations of statistical methods and independent checks of the exported results.
- **Disadvantages:** Generated code can rely on incorrect assumptions about website structure or which data are available at prediction time.
- **Where AI did not work:** The initial Wikipedia parser silently returned empty link fields. Checking missing values exposed the issue. Three circuits still required manual matching.
