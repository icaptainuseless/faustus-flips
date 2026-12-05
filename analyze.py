import csv, glob
from datetime import datetime, timezone

CHAOS = "Metadata/Items/Currency/CurrencyRerollRare"
DIVINE = "Metadata/Items/Currency/CurrencyModValues"
EXALTED = "Metadata/Items/Currency/CurrencyAddModToRare"

HUBS = {CHAOS: "Chaos", DIVINE: "Divine", EXALTED: "Exalted"}

# Gold-Kosten pro EINER Einheit, die du BEKOMMST (im Spiel abgelesen).
# Weitere Items kannst du unten ergänzen, siehe Beispiel.
GOLD = {
    DIVINE: 800,
    CHAOS: 160,
    EXALTED: 120,
    # Specific overrides
    "Metadata/Items/Currency/CurrencyAddModToMagic3": 180,          # Perfect Orb of Augmentation
    "Metadata/Items/Currency/CurrencyUpgradeToMagic3": 450,        # Perfect Orb of Transmutation
    "Metadata/Items/Currency/CurrencyAddModToRare2": 360,          # Greater Exalted Orb
    "Metadata/Items/Currency/CurrencyUpgradeMagicToRare": 120,     # Regal Orb
    "Metadata/Items/Currency/CurrencyUpgradeMagicToRare2": 360,    # Greater Regal Orb
    "Metadata/Items/Currency/CurrencyUpgradeToRare": 200,          # Orb of Alchemy
    "Metadata/Items/Currency/CurrencyCorrupt": 160,               # Vaal Orb
    # Map omens (450g each)
    "Metadata/Items/Currency/OmenChaosMapItemRarity": 450,
    "Metadata/Items/Currency/OmenChaosMapMonsterEffectiveness": 450,
    "Metadata/Items/Currency/OmenChaosMapPackSize": 450,
    # Screenshot items (1000g each)
    "Metadata/Items/Currency/OmenAnnullRemoveAbyssMod": 1000,
    "Metadata/Items/Currency/CurrencyAddModToRare3": 1000,
    "Metadata/Items/Currency/CurrencyFractureRare": 1000,
    "Metadata/Items/Currency/CurrencyRemoveMod": 1000,
    # Catalysts (1000g each)
    "Metadata/Items/Currency/CurrencyJewelleryQualityChaos": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityCold": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityFire": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityLightning": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityLife": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityMana": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityDefences": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityPhysical": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityAttack": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityCaster": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualitySpeed": 1000,
    "Metadata/Items/Currency/CurrencyJewelleryQualityAttribute": 1000,
}

# Echte In-Game-Namen für PoE 2 Items (kannst du jederzeit ergänzen)
NAMES = {
    "Metadata/Items/Currency/CurrencyRerollRare": "Chaos Orb",
    "Metadata/Items/Currency/CurrencyModValues": "Divine Orb",
    "Metadata/Items/Currency/CurrencyAddModToRare": "Exalted Orb",
    "Metadata/Items/Currency/CurrencyAddModToRare2": "Greater Exalted Orb",
    "Metadata/Items/Currency/CurrencyAddModToRare3": "Perfect Exalted Orb",
    "Metadata/Items/Currency/CurrencyAddModToMagic": "Orb of Augmentation",
    "Metadata/Items/Currency/CurrencyAddModToMagic2": "Greater Orb of Augmentation",
    "Metadata/Items/Currency/CurrencyAddModToMagic3": "Perfect Orb of Augmentation",
    "Metadata/Items/Currency/CurrencyUpgradeToMagic": "Orb of Transmutation",
    "Metadata/Items/Currency/CurrencyUpgradeToMagic2": "Greater Orb of Transmutation",
    "Metadata/Items/Currency/CurrencyUpgradeToMagic3": "Perfect Orb of Transmutation",
    "Metadata/Items/Currency/CurrencyUpgradeToRare": "Orb of Alchemy",
    "Metadata/Items/Currency/CurrencyUpgradeToRare2": "Greater Orb of Alchemy",
    "Metadata/Items/Currency/CurrencyUpgradeToRare3": "Perfect Orb of Alchemy",
    "Metadata/Items/Currency/CurrencyUpgradeMagicToRare": "Regal Orb",
    "Metadata/Items/Currency/CurrencyUpgradeMagicToRare2": "Greater Regal Orb",
    "Metadata/Items/Currency/CurrencyUpgradeMagicToRare3": "Perfect Regal Orb",
    "Metadata/Items/Currency/CurrencyRemoveMod": "Orb of Annulment",
    "Metadata/Items/Currency/CurrencyFractureRare": "Fracturing Orb",
    "Metadata/Items/Currency/CurrencyCorrupt": "Vaal Orb",
    "Metadata/Items/Currency/CurrencyDuplicate": "Mirror of Kalandra",
    "Metadata/Items/Currency/CurrencyChance": "Orb of Chance",
    "Metadata/Items/Currency/CurrencyWeaponQuality": "Blacksmith's Whetstone",
    "Metadata/Items/Currency/CurrencyArmourQuality": "Armourer's Scrap",
    "Metadata/Items/Currency/CurrencyFlaskQuality": "Glassblower's Bauble",
    "Metadata/Items/Currency/CurrencyGemQuality": "Gemcutter's Prism",
    "Metadata/Items/Currency/CurrencyJewelleryQualityChaos": "Chaos Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityCold": "Tul's Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityFire": "Xoph's Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityLightning": "Esh's Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityLife": "Flesh Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityMana": "Neural Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityDefences": "Carapace Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityPhysical": "Uul-Netol's Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityAttack": "Reaver Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityCaster": "Sibilant Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualitySpeed": "Skittering Catalyst",
    "Metadata/Items/Currency/CurrencyJewelleryQualityAttribute": "Adaptive Catalyst",
    "Metadata/Items/Currency/CurrencyAddSkillGemSocket": "Lesser Jeweller's Orb",
    "Metadata/Items/Currency/CurrencyAddSkillGemSocket2": "Greater Jeweller's Orb",
    "Metadata/Items/Currency/CurrencyAddSkillGemSocket3": "Perfect Jeweller's Orb",
    "Metadata/Items/Currency/CurrencyAddSkillGemSocket4": "Greater Jeweller's Orb",
    "Metadata/Items/Currency/CurrencyAddSkillGemSocket5": "Perfect Jeweller's Orb",
    "Metadata/Items/Currency/CurrencyBreachShard": "Breach Splinter",
    "Metadata/Items/Currency/CurrencyRerollRemnant": "Exotic Coinage",
    "Metadata/Items/Currency/OmenAnnullRemoveAbyssMod": "Omen of Light",
    "Metadata/Items/Currency/OmenChaosLowestLevelMod": "Omen of Whittling",
    "Metadata/Items/Currency/OmenChaosMapItemRarity": "Omen of Chaotic Rarity",
    "Metadata/Items/Currency/OmenChaosMapMonsterEffectiveness": "Omen of Chaotic Monsters",
    "Metadata/Items/Currency/OmenChaosMapPackSize": "Omen of Chaotic Quantity",
    "Metadata/Items/Currency/OmenExaltAddTwoMods": "Omen of Greater Exaltation",
    "Metadata/Items/Currency/OmenOnAbyssRerollOptions": "Omen of Abyssal Echoes",
    "Metadata/Items/Currency/RitualPinnacleKey": "An Audience with the King",
}

MIN_VOL = 20         # Mindestmenge des Items, die in der Stunde gehandelt wurde
TOP = 30             # so viele Zeilen im Bericht
SORT_BY = "maxprofit"   # "maxprofit", "avg", "best" oder "worst"
MIDDLE_HUBS = [CHAOS]   # Zwischenwährungen; Start und Ende sind immer Divine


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


# 3) Ein Kreislauf: h1 -> h2 -> Item -> h1  (Einsatz: Wert von 1 Divine)
def cycle(mk, h1, h2, x):
    l1, l2, l3 = leg(mk, h1, h2), leg(mk, h2, x), leg(mk, x, h1)
    if not (l1 and l2 and l3):
        return None
    pnl = [(l1[i] * l2[i] * l3[i] - 1) * 100 for i in range(3)]
    s1 = l1[0]
    s2 = l1[0] * l2[0]
    s3 = l1[0] * l2[0] * l3[0]

    # Wie viele Einheiten von h1 entsprechen 1 Divine?
    if h1 == DIVINE:
        units = 1.0
    else:
        to_div = leg(mk, h1, DIVINE)
        units = 1 / to_div[0] if to_div else None

    gold = None
    gold_known = True
    if units is not None:
        gold = units * (
            s1 * GOLD.get(h2, 1000)
            + s2 * GOLD.get(x, 1000)
            + s3 * GOLD.get(h1, 1000)
        )

    vol = min(vol_of(mk, x, h2), vol_of(mk, x, h1))
    # Wie viel Einsatz (in Divine) passt in die gehandelte Menge des Items?
    fits_d = vol / (s2 * units) if (units and s2 > 0) else 0.0
    return {
        "avg": pnl[0], "best": pnl[1], "worst": pnl[2],
        "s1": s1, "s2": s2, "s3": s3,
        "vol": vol, "fits_d": fits_d,
        "maxprofit": fits_d * pnl[0] / 100,
        "gold": gold, "gold_known": gold_known,
    }


items = set()
for a, b in hours[latest]:
    for c in (a, b):
        if c not in HUBS:
            items.add(c)

results = []
for h1, h2 in [(DIVINE, m) for m in MIDDLE_HUBS]:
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

results.sort(key=lambda t: t[0][SORT_BY], reverse=True)

# 4) Bericht schreiben
stamp = datetime.fromtimestamp(latest, timezone.utc).strftime("%Y-%m-%d %H:%M")
lines = [
    "# Flip-Bericht",
    "",
    f"Daten der Stunde {stamp} UTC (jeweils letzte abgeschlossene Stunde).",
    "Schätzung aus Stundenwerten. Keine Garantie, dass der Flip noch möglich ist.",
    "Fits d = so viel Einsatz (in Divine) passt in die gehandelte Menge. Max Gewinn d = Fits d mal PnL Ø. "
    "Gold/d = Gold-Kosten für einen Kreislauf mit 1 Divine Einsatz. "
    "Ein Plus-Zeichen heißt: Gold-Kosten des Items sind noch nicht eingetragen, der Wert ist nur ein Mindestwert.",
    "",
    "| Item | Weg | PnL Ø | Best-Case | Worst-Case | 24h Ø | Gehalten | Vol | Fits d | Max Gewinn d | Gold/d | Gold je Gewinn-d | Ablauf |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for now, series, h1, h2, x in results[:TOP]:
    n1, n2 = name(h1), name(h2)
    avg24 = sum(series) / len(series)
    held = sum(1 for s in series if s > 0)
    ablauf = f"1 {n1} → {now['s1']:.2f} {n2} → {now['s2']:.2f} Item → {now['s3']:.2f} {n1}"

    if now["gold"] is None:
        gold_txt, gpp_txt = "?", "?"
    else:
        plus = "" if now["gold_known"] else "+"
        gold_txt = f"{now['gold']:,.0f}{plus}"
        profit_d = now["avg"] / 100
        gpp_txt = f"{now['gold'] / profit_d:,.0f}{plus}" if profit_d > 0 else "-"

    lines.append(
        f"| {name(x)} | {n1[0]}→{n2[0]} | {now['avg']:.1f}% | {now['best']:.1f}% | "
        f"{now['worst']:.1f}% | {avg24:.1f}% | {held}/{len(series)} | {now['vol']:.0f} | "
        f"{now['fits_d']:.2f} | {now['maxprofit']:.2f} | "
        f"{gold_txt} | {gpp_txt} | {ablauf} |"
    )

text = "\n".join(lines) + "\n"
with open("report.md", "w", encoding="utf-8") as f:
    f.write(text)
print(text)

# 5) Debug: Rohzeilen der obersten 5 Ergebnisse unten an den Bericht anhängen
with open("report.md", "a", encoding="utf-8") as f:
    f.write(f"\n## Rohdaten der obersten 5 Zeilen (Stunde {latest})\n\n```\n")
    for now, series, h1, h2, x in results[:5]:
        f.write(f"{x}  {name(h1)}->{name(h2)}\n")
        for p, q in ((h1, h2), (h2, x), (x, h1)):
            r = market(hours[latest], p, q)
            f.write("  " + ",".join(r.values()) + "\n")
    f.write("```\n")

# 6) Schöne Webseite (index.html) im Stil eines Terminal-Tools
import html as _html
import re as _re


def _pretty(cid):
    if cid in NAMES:
        return NAMES[cid]
    if cid in HUBS:
        return HUBS[cid]
    n = name(cid)
    n = _re.sub(r"^(Currency|Omen)", lambda m: m.group(1) + " ", n)
    return _re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", n).replace("  ", " ").strip()

def _fmt(v):
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"

dc_leg = leg(hours[latest], DIVINE, CHAOS)
dc_txt = (
    f"1 Divine = {dc_leg[0]:.2f} Chaos (Spanne: {dc_leg[2]:.2f}–{dc_leg[1]:.2f}c)"
    if dc_leg
    else "1 Divine = ? Chaos"
)

head = [
    "Item", "Weg", "PnL", "Best", "Worst", "24h Ø", "Gehalten", "Fits d",
    "Vol", "Max Gewinn d", "Gold/d", "Gold je Gewinn-d", "Playbook",
]
trs = []
for now, series, h1, h2, x in results[:TOP]:
    c1, c2 = name(h1)[0].lower(), name(h2)[0].lower()
    avg24 = sum(series) / len(series)
    held = sum(1 for s in series if s > 0)
    playbook = (
        f"1{c1}→{_fmt(now['s1'])}{c2}, {_fmt(now['s1'])}{c2}→{_fmt(now['s2'])}, "
        f"{_fmt(now['s2'])}→{_fmt(now['s3'])}{c1}"
    )
    if now["gold"] is None:
        gold_txt, gpp_txt = "?", "?"
    else:
        plus = "" if now["gold_known"] else "+"
        gold_txt = f"{now['gold']:,.0f}{plus}"
        pd_ = now["avg"] / 100
        gpp_txt = f"{now['gold'] / pd_:,.0f}{plus}" if pd_ > 0 else "-"
    worst_cls = ' class="neg"' if now["worst"] < 0 else ""
    cells = [
        f'<td title="{_html.escape(x)}">{_html.escape(_pretty(x))}</td>',
        f"<td>{c1}→{c2}</td>",
        f"<td>{now['avg']:.1f}%</td>",
        f"<td>{now['best']:.1f}%</td>",
        f"<td{worst_cls}>{now['worst']:.1f}%</td>",
        f"<td>{avg24:.1f}%</td>",
        f"<td>{held}/{len(series)}</td>",
        f"<td>{now['fits_d']:.2f}</td>",
        f"<td>{now['vol']:.0f}</td>",
        f"<td>{now['maxprofit']:.2f}</td>",
        f"<td>{gold_txt}</td>",
        f"<td>{gpp_txt}</td>",
        f"<td>{_html.escape(playbook)}</td>",
    ]
    trs.append("<tr>" + "".join(cells) + "</tr>")

page = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Faustus Flips</title>
<style>
  body {{ background:#14161a; color:#4da3ff; font:13px Consolas, Menlo, monospace; margin:16px; }}
  h1 {{ font-size:16px; margin:0 0 4px; }}
  p.meta {{ color:#8aa4c0; margin:0 0 14px; }}
  .wrap {{ overflow-x:auto; }}
  table {{ border-collapse:collapse; border:1px solid #1f6feb; }}
  th, td {{ border:1px solid #1f6feb; padding:9px 12px; text-align:left; white-space:nowrap; }}
  th {{ font-weight:normal; color:#7cc0ff; }}
  tr:hover td {{ background:#1b2230; }}
  td.neg {{ color:#ff7b72; }}
  details {{ margin-top:14px; color:#8aa4c0; max-width:900px; }}
</style></head><body>
<h1>Faustus Flips – Divine → Chaos → Item → Divine</h1>
<div class="rate-banner">{_html.escape(dc_txt)}</div>
<p class="meta">Daten der Stunde {stamp} UTC (letzte abgeschlossene Stunde). Schätzung aus Stundenwerten, keine Garantie.</p>
<div class="wrap"><table>
<tr>{"".join(f"<th>{h}</th>" for h in head)}</tr>
{chr(10).join(trs)}
</table></div>
<details><summary>Spalten erklärt</summary>
<p>PnL = Gewinn mit Durchschnittspreisen. Best/Worst = günstigste/ungünstigste Preise der Stunde.
24h Ø = Durchschnitts-PnL der letzten 24 Stunden. Gehalten = Stunden im Plus.
Fits d = so viel Einsatz (in Divine) passt in die gehandelte Menge. Max Gewinn d = Fits d mal PnL.
Gold/d = Gold für einen Kreislauf mit 1 Divine. Ein + hinter der Zahl: Gold-Kosten des Items fehlen, Wert ist ein Mindestwert.</p>
</details>
</body></html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(page)
