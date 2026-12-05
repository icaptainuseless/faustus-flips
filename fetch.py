import csv, json, os, time, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "https://web.poecdn.com/api/currency-exchange/poe2"
HEADERS = {"User-Agent": "faustus-flips/1.0 (contact: github.com/icaptainuseless)"}
LEAGUE = "Runes of Aldur"  # leer lassen = die Liga mit den meisten Märkten wird automatisch gewählt
STATE_FILE = "data/state.json"
BACKFILL_HOURS = 24      # beim ersten Lauf: so viele Stunden rückwirkend holen
MAX_HOURS_PER_RUN = 48   # Sicherheitsgrenze pro Lauf
FIELDS = ["volume_traded", "lowest_stock", "highest_stock", "lowest_ratio", "highest_ratio"]


def get(hour_id):
    req = urllib.request.Request(f"{BASE}/{hour_id}", headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def save_rows(hour, rows):
    day = datetime.fromtimestamp(hour, timezone.utc).strftime("%Y-%m-%d")
    path = f"data/{day}.csv"
    is_new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if is_new:
            header = ["hour", "time_utc", "currency_a", "currency_b"]
            for field in FIELDS:
                header += [field + "_a", field + "_b"]
            w.writerow(header)
        w.writerows(rows)


os.makedirs("data", exist_ok=True)

if os.path.exists(STATE_FILE):
    with open(STATE_FILE, encoding="utf-8") as f:
        state = json.load(f)
else:
    now_hour = int(time.time()) // 3600 * 3600
    state = {"next": now_hour - (BACKFILL_HOURS + 1) * 3600, "league": LEAGUE}

for _ in range(MAX_HOURS_PER_RUN):
    cur = state["next"]
    try:
        data = get(cur)
    except urllib.error.HTTPError as e:
        print("Fehler von der Schnittstelle:", e.code)
        break

    nxt = data.get("next_change_id", cur)
    if nxt <= cur:
        print("Ende erreicht, es gibt noch keine neuere Stunde.")
        break

    markets = data.get("markets", [])

    if not state["league"] and markets:
        counts = {}
        for m in markets:
            counts[m["league"]] = counts.get(m["league"], 0) + 1
        state["league"] = max(counts, key=counts.get)
        print("Gewählte Liga:", state["league"], counts)

    rows = []
    iso = datetime.fromtimestamp(cur, timezone.utc).strftime("%Y-%m-%d %H:%M")
    for m in markets:
        if m.get("league") != state["league"]:
            continue
        pair = m.get("market_pair", [])
        if len(pair) != 2:
            continue
        a, b = pair
        row = [cur, iso, a, b]
        for field in FIELDS:
            d = m.get(field) or {}
            row += [d.get(a, ""), d.get(b, "")]
        rows.append(row)

    save_rows(cur, rows)
    print(f"Stunde {iso}: {len(rows)} Märkte gespeichert")

    state["next"] = nxt
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f)
    time.sleep(1)
