"""Builds and executes analysis.ipynb (cleaning + 3 pre-registered tests)."""
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))
md("""# CarGoRuqsat electronic queue at Nur Zholy – Khorgos: where do passes get lost?
DA Project 2, Task 2. Data: public CarGoRuqsat booking registry (cgr.qoldau.kz), slot dates 2026-10-30 … 2026-12-10, collected 2026-12-11.
Hypotheses were fixed before this analysis (`hypotheses.md`). `data_raw.csv` = registry rows as collected, truck plates already hashed.""")
code("""import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
ALPHA = 0.05
FAILED = ["Пропуск аннулирован", "Пропуск просрочен"]
IN_PROGRESS = ["В очереди Опаздывает", "В очереди", "Въехал на пункт пропуска", "Вызван на пункт пропуска"]
GROUP = {"Пересёк пункт пропуска": "crossed", "Пропуск отозван": "withdrawn_by_carrier", "Пропуск аннулирован": "annulled",
         "Пропуск просрочен": "overdue", "Проверка провалена": "check_failed", "Оплата не произведена": "not_paid"}
log = []""")
md("## 1. Raw data")
code("""raw = pd.read_csv("data_raw.csv", dtype=str)
print(raw.shape); print(raw.status_raw.value_counts()); raw.head(3)""")
md("## 2. Cleaning")
code("""df = raw.copy(); n0 = len(df); log.append(("raw rows", n0, ""))
k = ["truck_id", "slot_date", "slot_hour", "status_raw"]
d = df.duplicated(k); df = df[~d]
log.append(("exact duplicates removed", int(d.sum()), "same truck, slot and status seen twice while pages shifted"))
df["slot_dt"] = pd.to_datetime(df["slot_date"] + " " + df["slot_hour"] + ":00", format="%d.%m.%Y %H:%M", errors="coerce")
bad = df["slot_dt"].isna(); log.append(("bad date/hour removed", int(bad.sum()), "cannot be analysed")); df = df[~bad]
ip = df["status_raw"].isin(IN_PROGRESS)
log.append(("in-progress status removed", int(ip.sum()), "no final outcome yet (pre-registered)")); df = df[~ip]
df["status"] = df["status_raw"].map(GROUP).fillna("other")
df["date"] = df["slot_dt"].dt.date.astype(str)
df["hour"] = df["slot_dt"].dt.hour
df["weekday"] = df["slot_dt"].dt.day_name()
df["is_weekend"] = (df["slot_dt"].dt.dayofweek >= 5).astype(int)
df["is_night"] = (df["hour"] <= 5).astype(int)
df["is_failed"] = df["status_raw"].isin(FAILED).astype(int)
df["is_withdrawn"] = (df["status"] == "withdrawn_by_carrier").astype(int)
df["plate_origin"] = np.where(df["plate_pattern"].isin(["999AAA99", "999AA99"]), "KZ",
                     np.where(df["plate_pattern"].str.match(r"^[^0-9A-Z]"), "CN", "other_foreign"))
df["is_kz_plate"] = (df["plate_origin"] == "KZ").astype(int)
df["day_load"] = df.groupby("date")["truck_id"].transform("size")
df["slot_load"] = df.groupby(["date", "hour"])["truck_id"].transform("size")
df["is_busy_day"] = (df["day_load"] > df.groupby("date")["day_load"].first().median()).astype(int)
df["truck_bookings"] = df.groupby("truck_id")["truck_id"].transform("size")
print(df.shape)""")
md("### Weather (regional proxy)\nAlmaty airport METAR (~290 km from Khorgos): daily minimum temperature and whether snow was reported.")
code("""w = pd.read_csv("weather_almaty_raw.csv")
w["date"] = pd.to_datetime(w["valid"]).dt.date.astype(str)
w["snow"] = w["wxcodes"].fillna("").str.contains("SN").astype(int)
wd = w.groupby("date").agg(temp_min_c=("tmpc", "min"), snow_reported=("snow", "max")).reset_index()
df = df.merge(wd, on="date", how="left")
log.append(("days without weather", int(df.groupby("date")["temp_min_c"].first().isna().sum()), "left empty"))
print(wd.describe())""")
md("### Outliers\nLoads and per-truck counts are counts, real values, kept. Check the extreme day and the trucks with many bookings.")
code("""print(df.groupby("date")["day_load"].first().describe().round(0))
print(df.groupby("date")["day_load"].first().sort_values().tail(3))
print(df.drop_duplicates("truck_id")["truck_bookings"].describe(percentiles=[.5, .9, .99]))""")
code("""COLS = ["truck_id", "plate_pattern", "plate_origin", "is_kz_plate", "date", "hour", "weekday", "is_weekend", "is_night",
        "status_raw", "status", "is_failed", "is_withdrawn", "day_load", "is_busy_day", "slot_load", "truck_bookings",
        "temp_min_c", "snow_reported"]
clean = df[COLS].copy(); clean.to_csv("data_clean.csv", index=False)
pd.DataFrame(log, columns=["step", "rows", "reason"]).to_csv("cleaning_log.csv", index=False)
print(clean.shape); pd.DataFrame(log, columns=["step", "rows", "reason"])""")
md("## 3. Pre-registered tests")
code("""def chi(col, a, b, la, lb, h, text):
    t = pd.crosstab(df[col], df["is_failed"]); s, p, _, _ = stats.chi2_contingency(t)
    r = df.groupby(col)["is_failed"].agg(["mean", "size"])
    return [h, text, "chi-square", round(s, 2), p, f"{la} {r.loc[a,'mean']:.2%} (n={r.loc[a,'size']:,}) vs {lb} {r.loc[b,'mean']:.2%} (n={r.loc[b,'size']:,})"]
res = [chi("is_night", 1, 0, "night", "day", "H0-1", "failed share: night slots = day slots"),
       chi("is_busy_day", 1, 0, "busy days", "other days", "H0-2", "failed share: busy days = other days"),
       chi("is_kz_plate", 1, 0, "KZ plates", "foreign", "H0-3", "failed share: Kazakh = foreign trucks")]
out = pd.DataFrame(res, columns=["hypothesis", "H0", "test", "statistic", "p_value", "effect"])
out["decision"] = np.where(out["p_value"] < ALPHA, "H0 rejected", "H0 not rejected")
out.to_csv("test_results.csv", index=False); out""")
md("## 4. Figure")
code("""hr = df.groupby("hour").agg(failed=("is_failed", "mean"), n=("is_failed", "size"))
dd = df.groupby("date").agg(failed=("is_failed", "mean"), load=("day_load", "first"))
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].bar(hr.index, hr["failed"] * 100, color=["#d9822b" if h <= 5 else "#4a7ab0" for h in hr.index])
ax2 = ax[0].twinx(); ax2.plot(hr.index, hr["n"] / df["date"].nunique(), color="#333", lw=1); ax2.set_ylabel("bookings per slot (avg)")
ax[0].set_title("Annulled + overdue passes, % by slot hour"); ax[0].set_xlabel("slot hour (orange = night 00-05)")
ax[1].scatter(dd["load"], dd["failed"] * 100, color="#4a7ab0"); ax[1].set_xlabel("bookings that day"); ax[1].set_ylabel("%")
ax[1].set_title("Annulled + overdue passes, % by day")
plt.tight_layout(); plt.savefig("failed_passes.png", dpi=150)""")
md("## 5. Exploratory (not pre-registered)")
code("""print(df["status"].value_counts(normalize=True).round(4))
print(df.groupby("plate_origin")[["is_failed", "is_withdrawn"]].agg(["mean", "size"]).round(4))
print(df.groupby("is_night")[["is_failed", "is_withdrawn"]].mean().round(4))
print("by slot hour:", df.groupby("hour")["is_failed"].mean().round(3).to_dict())
print("night without the 00:00 slot:", round(df[df.hour.between(1, 5)].is_failed.mean(), 4), "| 00:00 slot:", round(df[df.hour == 0].is_failed.mean(), 4))
print(df.groupby("weekday")["is_failed"].mean().round(4).sort_values())
print(df.groupby("snow_reported")["is_failed"].agg(["mean", "size"]).round(4))
r, p = stats.spearmanr(dd["load"], dd["failed"]); print("day load vs failed share: Spearman r =", round(r, 2), "p =", round(p, 3))""")
md("""## 6. Bias check
- The registry shows only a status, not the reason: «annulled» and «overdue» may be the carrier's fault or the system's; withdrawn passes are the carrier's own choice.
- The slot hour is the booked hour, not the real crossing time.
- One checkpoint, 42 autumn days: other checkpoints and seasons may differ; the busiest day (pre-holiday?) affects H0-2.
- The registry may already hide some records (e.g. bookings removed by the operator); we cannot see them.
- Plate origin is guessed from the plate format; rare formats can be wrong. Hashing keeps one truck = one code within this run only.
- Weather is from Almaty, ~290 km away — context only.
- With ~40,000 rows even small differences are significant: look at the size of the difference, not only p.""")
nb = nbf.v4.new_notebook(); nb["cells"] = C
ExecutePreprocessor(timeout=600, kernel_name="python3").preprocess(nb, {"metadata": {"path": "."}})
nbf.write(nb, "analysis.ipynb"); print("analysis.ipynb written and executed")
