# CarGoRuqsat — lost passes in the electronic queue at Nur Zholy – Khorgos

DA Project 2, Task 2 (B2B bottleneck). Company: **CarGoRuqsat**, the electronic queue through which every truck books
an hour slot to cross Kazakhstan's road border. Checkpoint: Nur Zholy – Khorgos (KZ–China).
Bottleneck: the electronic queue — passes that are annulled or expire are lost slots and idle trucks.

**Result (α = 0.05), 42,283 bookings, 30 Oct – 10 Dec 2026, 2.5% of passes lost:**
| | H0 | p | Decision |
|---|---|---|---|
| H0-1 | lost share is the same at night (00–05) and in the day: 3.0% vs 2.4% | 6e-04 | rejected (driven by the 00:00 slot) |
| H0-2 | lost share is the same on busy and other days: 2.2% vs 2.9% | 3e-05 | rejected (busy days lose fewer) |
| H0-3 | lost share is the same for Kazakh and foreign trucks: 1.1% vs 5.9% | <1e-100 | rejected |

## Files
| File | What |
|---|---|
| `data_raw.csv` | 42,509 registry rows as collected (plates replaced by hash codes) |
| `data_clean.csv` | cleaned table, 42,283 rows, 19 columns |
| `analysis.ipynb` | cleaning, tests, figure, exploratory part, bias check (executed) |
| `data_note.pdf` | 1-page data note |
| `memo.pdf` | 1-page memo |
| `hypotheses.md` | hypotheses fixed before the analysis |
| `sources.md` | data sources and the deputy request |
| `data_dictionary.md` | columns of data_clean.csv |
| `weather_almaty_raw.csv` | METAR weather, Almaty airport (context) |
| `test_results.csv`, `cleaning_log.csv`, `failed_passes.png` | outputs of the notebook |
| `collect_registry.py`, `get_weather.py`, `make_notebook.py`, `make_pdfs.py` | scripts |
| `DejaVuSans*.ttf` | font for Cyrillic in the PDFs |

## Reproduce
```
pip install requests pandas scipy matplotlib nbformat nbconvert ipykernel reportlab
python collect_registry.py   # ~1.5 h; new random salt, so truck codes differ from this run
python get_weather.py
python make_notebook.py      # -> analysis.ipynb, data_clean.csv, test_results.csv, figure
python make_pdfs.py          # -> data_note.pdf, memo.pdf
```
