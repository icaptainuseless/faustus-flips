import csv, glob
from datetime import datetime, timezone
from itertools import permutations

HUBS = {
    "Metadata/Items/Currency/CurrencyRerollRare": "Chaos",
    "Metadata/Items/Currency/CurrencyModValues": "Divine",
    "Metadata/Items/Currency/CurrencyAddModToRare": "Exalted",
}
MIN_VOL = 5   # Mindestmenge des Items, die in der Stunde gehandelt wurde
TOP = 30      # so viele Zeilen im Bericht


def name(cid):
    return HUBS.get(cid, cid.split("/")[-1])


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


# 1) Daten der letzten 24 Stunden laden
rows = []
for path in sorted(glob.glob("data/*.csv"))[-2:]:
    with open(path, encoding="utf-8") as f:
        rows += list(csv.DictReader(f))
if not rows:
    raise SystemExit("Keine Daten gefunden")

latest = max(int(r["hour"]) for r in rows)
since = latest - 23 * 3600
hours = {}
for r in rows:
    h = int(r["hour"])
    if h >= since:
        hours.setdefault(h, {})[(r["currency_a"], r["currency_b"])] = r


# 2) Umtauschkurse eines Marktes: (Durchschnitt, Best-Case, Worst-Case)
def rates(r, src):
    va, vb = num(r["volume_traded_a"]), num(r["volume_traded_b"])
    la, lb = num(r["lowest_ratio_a"]), num(r["lowest_ratio_b"])
    ha, hb = num(r["highest_ratio_a"]), num(r["highest_ratio_b"])
    if min(va, vb, la, lb, ha, hb) <= 0:
        return None
    avg = vb / va                              # b pro a
    pmin, pmax = sorted([lb / la, hb / ha])    # b pro a (Spanne)
    if src == r["currency_a"]:
        return avg, pmax, pmin
    return 1 / avg, 1 / pmin, 1 / pmax


def market(mk, x, y):
    return mk.get((x, y)) or mk.get((y, x))


def leg(mk, src, dst):
    r = market(mk, src, dst)
    return rates(r, src) if r else None


def vol_of(mk, x, other):
    r = market(mk, x, other)
    if not r:
        return 0
    return num(r["volume_traded_a"] if r["currency_a"] == x else r["volume_traded_b"])


# 3) Ein Kreislauf: h1 -> h2 -> Item -> h1
def cycle(mk, h1, h2, x):
    l1, l2, l3 = leg(mk, h1, h2), leg(mk, h2, x), leg(mk, x, h1)
    if not (l1 and l2 and l3):
        return None
    pnl = [(l1[i] * l2[i] * l3[i] - 1) * 100 for i in range(3)]
    return {
        "avg": pnl[0], "best": pnl[1], "worst": pnl[2],
        "s1": l1[0], "s2": l1[0] * l2[0], "s3": l1[0] * l2[0] * l3[0],
        "vol": min(vol_of(mk, x, h2), vol_of(mk, x, h1)),
    }


items = set()
for a, b in hours[latest]:
    for c in (a, b):
        if c not in HUBS:
            items.add(c)

results = []
for h1, h2 in permutations(HUBS, 2):
    for x in items:
        now = cycle(hours[latest], h1, h2, x)
        if not now or now["vol"] < MIN_VOL:
            continue
        series = []
        for h in sorted(hours):
            c = cycle(hours[h], h1, h2, x)
            if c:
                series.append(c["avg"])
        results.append((now, series, h1, h2, x))

results.sort(key=lambda t: t[0]["avg"], reverse=True)

# 4) Bericht schreiben
stamp = datetime.fromtimestamp(latest, timezone.utc).strftime("%Y-%m-%d %H:%M")
lines = [
    "# Flip-Bericht",
    "",
    f"Daten der Stunde {stamp} UTC (jeweils letzte abgeschlossene Stunde).",
    "Schätzung aus Stundenwerten, ohne Gold-Gebühren. Keine Garantie, dass der Flip noch möglich ist.",
    "",
    "| Item | Weg | PnL Ø | Best-Case | Worst-Case | 24h Ø | Gehalten | Vol | Ablauf |",
    "|---|---|---|---|---|---|---|---|---|",
]
for now, series, h1, h2, x in results[:TOP]:
    n1, n2 = name(h1), name(h2)
    avg24 = sum(series) / len(series)
    held = sum(1 for s in series if s > 0)
    ablauf = f"1 {n1} → {now['s1']:.2f} {n2} → {now['s2']:.2f} Item → {now['s3']:.2f} {n1}"
    lines.append(
        f"| {name(x)} | {n1[0]}→{n2[0]} | {now['avg']:.1f}% | {now['best']:.1f}% | "
        f"{now['worst']:.1f}% | {avg24:.1f}% | {held}/{len(series)} | {now['vol']:.0f} | {ablauf} |"
    )

text = "\n".join(lines) + "\n"
with open("report.md", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
