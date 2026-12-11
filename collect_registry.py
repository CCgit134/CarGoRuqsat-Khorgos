"""Collect the public CarGoRuqsat booking registry (cgr.qoldau.kz) for Nur Zholy - Khorgos, one page at a time.
Truck plates are replaced by a salted hash right away; the salt is random and never saved, so plates cannot be recovered."""
import csv, hashlib, html, os, re, secrets, sys, time, datetime as dt
import requests
URL = "https://cgr.qoldau.kz/ru/registry/public-list"
START, END = dt.date(2026, 10, 30), dt.date(2026, 12, 10)          # 42 full past days
OUT, DONE = "registry_rows.csv", "days_done.txt"
SALT = secrets.token_hex(16)                                        # one run = one salt (hash stable within the run)
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (student data project)"
cl = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
TR = re.compile(r"<tr.*?</tr>", re.S); TD = re.compile(r"<td.*?</td>", re.S)
def page(day, p):
    d = day.strftime("%d.%m.%Y")
    for k in range(5):
        try:
            r = S.get(URL, params={"flDate_from": d, "flDate_to": d, "p": p}, timeout=60)
            if r.status_code == 200: return r.text
        except requests.RequestException: pass
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"failed {d} p{p}")
done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()
new = not os.path.exists(OUT)
f = open(OUT, "a", newline="", encoding="utf8"); w = csv.writer(f)
if new: w.writerow(["checkpoint", "truck_id", "plate_pattern", "slot_date", "slot_hour", "status_raw", "page", "collected_at"])
day = START
while day <= END:
    key = day.isoformat()
    if key in done: day += dt.timedelta(days=1); continue
    p, n, seen = 1, 0, set()
    while True:
        rows = []
        for tr in TR.findall(page(day, p))[1:]:
            c = [cl(x) for x in TD.findall(tr)]
            if len(c) >= 4: rows.append(c)
        sig = tuple(map(tuple, rows))
        if not rows or sig in seen: break
        seen.add(sig)
        now = dt.datetime.now().isoformat(timespec="seconds")
        for cp, plate, slot, status in (r[:4] for r in rows):
            m = re.match(r"(\d{2}\.\d{2}\.\d{4})\s+(\d{2}):\d{2}", slot)
            pat = re.sub(r"[A-ZА-Я]", "A", re.sub(r"\d", "9", plate.upper()))   # format only, e.g. 999AAA99
            tid = hashlib.sha256((SALT + plate.upper()).encode()).hexdigest()[:12]
            w.writerow([cp, tid, pat, m.group(1) if m else slot, m.group(2) if m else "", status, p, now]); n += 1
        f.flush(); p += 1; time.sleep(1.5)
    open(DONE, "a").write(key + "\n"); print(key, "pages", p - 1, "rows", n, flush=True)
    day += dt.timedelta(days=1)
print("finished")
