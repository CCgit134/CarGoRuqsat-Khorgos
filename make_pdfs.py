"""Build data_note.pdf and memo.pdf (one page each). Numbers are read from the data so they match the notebook."""
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
pdfmetrics.registerFont(TTFont("DV", "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", "DejaVuSans-Bold.ttf"))
T = ParagraphStyle("t", fontName="DVB", fontSize=13, leading=16, spaceAfter=4)
H = ParagraphStyle("h", fontName="DVB", fontSize=9.5, leading=12, spaceBefore=5)
B = ParagraphStyle("b", fontName="DV", fontSize=8.4, leading=10.6)
doc = lambda f: SimpleDocTemplate(f, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=12*mm, bottomMargin=10*mm)

c = pd.read_csv("data_clean.csv"); r = pd.read_csv("test_results.csv").set_index("hypothesis")
raw = pd.read_csv("data_raw.csv"); lg = pd.read_csv("cleaning_log.csv").set_index("step")
f = lambda col: c.groupby(col).is_failed.mean()
night, busy, kz, org = f("is_night"), f("is_busy_day"), f("is_kz_plate"), f("plate_origin")
nf = int(c.is_failed.sum()); ntr = c.truck_id.nunique(); wd = f("weekday")
lost_per_day = nf / c.date.nunique()
h = c.groupby('hour').is_failed.mean(); hr0 = h[0]; hr15 = c[c.hour.between(1, 5)].is_failed.mean()

# ---------- data note
s = [Paragraph("Data note — CarGoRuqsat booking registry, Nur Zholy – Khorgos", T),
     Paragraph("DA Project 2, Task 2 · company: CarGoRuqsat (electronic queue for trucks, Qoldau platform) · bottleneck: the electronic queue at the KZ–China border", B)]
def sec(h, txt): s.extend([Paragraph(h, H), Paragraph(txt, B)])
sec("Sources", "Public booking registry https://cgr.qoldau.kz/ru/registry/public-list (no login), checkpoint «Нур Жолы - Хоргос», "
    "collected 2026-12-11 with collect_registry.py: every page (15 rows) for each slot date 2026-10-30 … 2026-12-10, 1.5 s pause. "
    "Weather (context): Iowa Environmental Mesonet METAR, Almaty airport UAAA. Problem background: deputy request of 2026-12-04 "
    "(nomadkz.su) on refusals, unclear status changes and idle trucks at Nur Zholy – Khorgos. Links in sources.md.")
sec("What is in the data", f"{len(raw):,} raw rows = bookings: checkpoint, truck plate (hashed), slot date and hour, status (8 values seen). "
    f"Clean: {len(c):,} bookings with a final status, {ntr:,} different trucks, 42 days, 19 columns. Derived: is_failed target "
    "(pass annulled or overdue), status group, night (00–05), weekday, weekend, day and slot load, busy day (> median), plate origin "
    "(KZ / CN / other, from the plate format), bookings per truck, daily min temperature and snow (Almaty). Dictionary: data_dictionary.md.")
sec("Cleaning", f"Exact duplicates (same truck, slot, status) removed: {lg.loc['exact duplicates removed','rows']} — pages shifted while being read. "
    f"Bad dates: 0. In-progress statuses removed: {lg.loc['in-progress status removed','rows']} (no outcome yet, as pre-registered). "
    "Types set; statuses mapped to English groups. Outliers: day load 901–1,683 and up to 15 bookings per truck are real counts, kept. "
    "Personal data: plates replaced during collection by a salted SHA-256 code; the salt was not saved; only the plate format is kept.")
sec("What is missing", "No reason for annulment or expiry, no waiting time, no cargo, carrier or real crossing time — only the booked hour. "
    "One checkpoint and 42 autumn days. The registry is a live system; records the operator removed are not visible. "
    "Weather is ~290 km away (no closer station in the archive).")
sec("Bias check", "Status ≠ cause: a failed pass may be the carrier's fault or the system's. Plate origin is guessed from the format. "
    "With ~42,000 rows even small differences are significant, so effect sizes matter more than p. The night effect comes almost only from "
    f"the 00:00 slot ({hr0:.1%} lost; 01–05 h: {hr15:.1%}) — maybe a date-change effect in the system; differences are associations, not causes. "
    "Honesty note: one crude night/day share was seen while checking the collection, before the hypotheses were written.")
sec("Must not be used for", "Identifying trucks, drivers or carriers (plates are hashed); blaming a nationality of carriers; "
    "estimating the total queue length or waiting time; claims about other checkpoints or seasons.")
doc("data_note.pdf").build(s)

# ---------- memo
rows = [
 ("Problem", "Trucks stand for days at Nur Zholy – Khorgos; carriers and a deputy request (4 Dec 2026) complain about refused bookings, "
             "unclear status changes and idle time in the CarGoRuqsat electronic queue."),
 ("Bottleneck", "The electronic queue: booked hour slot → pass → crossing. A pass that is annulled or expires is a lost slot and an idle truck."),
 ("H1", "The share of lost passes (annulled + overdue) differs by night/day, busy/normal day and Kazakh/foreign truck."),
 ("H0", "The share of lost passes is the same in each pair."),
 ("Result", f"{nf:,} of {len(c):,} passes lost ({c.is_failed.mean():.1%}, ≈{lost_per_day:.0f} slots a day). "
            f"H0-1: night {night[1]:.1%} vs day {night[0]:.1%}, p = {r.loc['H0-1','p_value']:.0e} → <b>rejected</b>, driven by the 00:00 slot ({hr0:.1%}). "
            f"H0-2: busy days {busy[1]:.1%} vs others {busy[0]:.1%}, p = {r.loc['H0-2','p_value']:.0e} → <b>rejected</b>, but busy days lose <i>fewer</i> passes. "
            f"H0-3: foreign trucks {kz[0]:.1%} vs Kazakh {kz[1]:.1%} (Chinese {org['CN']:.1%}), p &lt; 1e-100 → <b>rejected</b>: the biggest gap, about 5×. "
            f"Exploratory: Sunday {wd['Sunday']:.1%} vs Wednesday {wd['Wednesday']:.1%}; carriers withdraw another 6.6% themselves."),
 ("Advice", "Focus on foreign (incl. Chinese) carriers: show the pass status and the deadline in Chinese and Russian, send an alert "
            "before a pass expires, and publish the reason for every annulment (as the deputy request asks). Release lost night slots "
            "back to the waiting list automatically. KPI: weekly share of annulled + overdue passes by plate origin and slot hour."),
]
s = [Paragraph("Memo — CarGoRuqsat: lost passes in the electronic queue at Khorgos", T),
     Paragraph(f"DA Project 2, Task 2 · data: {len(c):,} bookings, public CarGoRuqsat registry, 30 Oct – 10 Dec 2026 · α = 0.05", B), Spacer(1, 4)]
t = Table([[Paragraph(f"<b>{x}</b>", B), Paragraph(y, B)] for x, y in rows], colWidths=[28*mm, 152*mm])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.4, "#888888"),
                       ("BACKGROUND", (0, 0), (0, -1), "#eef2f5"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
s += [t, Spacer(1, 6), Image("failed_passes.png", width=180*mm, height=65*mm),
      Paragraph("Limits: status shows no reason; one checkpoint, 42 days; associations, not causes.", B)]
doc("memo.pdf").build(s)
print("written data_note.pdf, memo.pdf")
