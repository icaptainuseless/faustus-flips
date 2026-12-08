import csv, glob
import html as _html
import re as _re
from datetime import datetime, timezone

CHAOS = "Metadata/Items/Currency/CurrencyRerollRare"
DIVINE = "Metadata/Items/Currency/CurrencyModValues"
EXALTED = "Metadata/Items/Currency/CurrencyAddModToRare"

HUBS = {CHAOS: "Chaos", DIVINE: "Divine", EXALTED: "Exalted"}


def short(cid):
    """Letzter Teil der ID, z.B. 'CurrencyModValues'."""
    return cid.split("/")[-1]


# Gold-Kosten pro EINER Einheit, die du BEKOMMST (im Spiel abgelesen).
# Der Schlüssel ist der letzte Teil der ID (Mauszeiger über den Item-Namen auf der Webseite zeigt die volle ID).
GOLD = {
    # Währungen
    "CurrencyModValues": 800,                  # Divine Orb
    "CurrencyRerollRare": 160,                 # Chaos Orb
    "CurrencyAddModToRare": 120,               # Exalted Orb
    "CurrencyAddModToRare2": 360,              # Greater Exalted Orb
    "CurrencyAddModToRare3": 1000,             # Perfect Exalted Orb
    "CurrencyAddModToMagic3": 180,             # Perfect Orb of Augmentation
    "CurrencyUpgradeToMagic3": 450,            # Perfect Orb of Transmutation
    "CurrencyUpgradeToRare": 200,              # Orb of Alchemy
    "CurrencyUpgradeMagicToRare": 120,         # Regal Orb
    "CurrencyUpgradeMagicToRare2": 360,        # Greater Regal Orb
    "CurrencyRemoveMod": 1000,                 # Orb of Annulment
    "CurrencyFractureRare": 1000,              # Fracturing Orb
    "CurrencyCorrupt": 160,                    # Vaal Orb
    "CurrencyUpgradeRandomly": 1000,           # Orb of Chance
    "CurrencyWeaponQuality": 500,              # Blacksmith's Whetstone
    "CurrencyArmourQuality": 250,              # Armourer's Scrap
    "CurrencyMagicQuality": 500,               # Arcanist's Etcher
    "CurrencyAddSkillGemSocket2": 600,         # Greater Jeweller's Orb
    "CurrencyAddSkillGemSocket4": 600,         # Greater Jeweller's Orb
    "CurrencyAddSkillGemSocket3": 1000,        # Perfect Jeweller's Orb
    "CurrencyAddSkillGemSocket5": 1000,        # Perfect Jeweller's Orb
    "CurrencyVerisiumMetal1": 10,              # Verisium
    # Katalysatoren
    "CurrencyJewelleryQualityLife": 100,       # Flesh Catalyst
    "CurrencyJewelleryQualityChaos": 100,
    "CurrencyJewelleryQualityCold": 100,
    "CurrencyJewelleryQualityFire": 100,
    "CurrencyJewelleryQualityLightning": 100,
    "CurrencyJewelleryQualityMana": 100,
    "CurrencyJewelleryQualityDefences": 100,
    "CurrencyJewelleryQualityPhysical": 100,
    "CurrencyJewelleryQualityAttack": 100,
    "CurrencyJewelleryQualityCaster": 100,
    "CurrencyJewelleryQualitySpeed": 100,
    "CurrencyJewelleryQualityAttribute": 100,
    # Omen
    "OmenOnChaosMapMonsterEffectiveness": 450, # Omen of Chaotic Effectiveness
    "OmenOnChaosMapPackSize": 450,             # Omen of Chaotic Quantity
    "OmenOnAnnulRemoveAbyssMod": 1000,
    "OmenOnAbyssVeilAllAndCorrupt": 1000,      # Omen of Putrefaction
    "OmenSellVendorRandomise": 120,            # Omen of Gambling
    "OmenOnChaosMapMonsterRarity": 450,        # Omen of Chaotic Monsters
    "OmenOnChaosMapItemRarity": 450,           # Omen of Chaotic Rarity
    "OmenOnAbyssRerollOptions": 1000,          # Omen of Abyssal Echoes
    "CurrencyRerollRare2": 500,                # Greater Chaos Orb
    # Runen, Gems, Schlüssel
    "RuneEnhanceGreater": 750,                 # Greater Iron Rune
    "SkillGemUncut19": 4010,
    "SupportGemUncut5": 500,
    "AbyssPinnacleKey": 1500,                  # Kulemak's Invitation
    "RitualPinnacleEffigyPiece": 1000,         # Call of the Shadows
    "VaultKeyWorldDrop": 1000,                 # Twilight Reliquary Key
}

# Echte In-Game-Namen (Schlüssel = letzter Teil der ID)
NAMES = {
    "CurrencyRerollRare": "Chaos Orb",
    "CurrencyModValues": "Divine Orb",
    "CurrencyAddModToRare": "Exalted Orb",
    "CurrencyAddModToRare2": "Greater Exalted Orb",
    "CurrencyAddModToRare3": "Perfect Exalted Orb",
    "CurrencyAddModToMagic": "Orb of Augmentation",
    "CurrencyAddModToMagic2": "Greater Orb of Augmentation",
    "CurrencyAddModToMagic3": "Perfect Orb of Augmentation",
    "CurrencyUpgradeToMagic": "Orb of Transmutation",
    "CurrencyUpgradeToMagic2": "Greater Orb of Transmutation",
    "CurrencyUpgradeToMagic3": "Perfect Orb of Transmutation",
    "CurrencyUpgradeToRare": "Orb of Alchemy",
    "CurrencyUpgradeToRare2": "Greater Orb of Alchemy",
    "CurrencyUpgradeToRare3": "Perfect Orb of Alchemy",
    "CurrencyUpgradeMagicToRare": "Regal Orb",
    "CurrencyUpgradeMagicToRare2": "Greater Regal Orb",
    "CurrencyUpgradeMagicToRare3": "Perfect Regal Orb",
    "CurrencyRemoveMod": "Orb of Annulment",
    "CurrencyFractureRare": "Fracturing Orb",
    "CurrencyCorrupt": "Vaal Orb",
    "CurrencyDuplicate": "Mirror of Kalandra",
    "CurrencyUpgradeRandomly": "Orb of Chance",
    "CurrencyWeaponQuality": "Blacksmith's Whetstone",
    "CurrencyArmourQuality": "Armourer's Scrap",
    "CurrencyFlaskQuality": "Glassblower's Bauble",
    "CurrencyGemQuality": "Gemcutter's Prism",
    "CurrencyMagicQuality": "Arcanist's Etcher",
    "CurrencyJewelleryQualityChaos": "Chaos Catalyst",
    "CurrencyJewelleryQualityCold": "Tul's Catalyst",
    "CurrencyJewelleryQualityFire": "Xoph's Catalyst",
    "CurrencyJewelleryQualityLightning": "Esh's Catalyst",
    "CurrencyJewelleryQualityLife": "Flesh Catalyst",
    "CurrencyJewelleryQualityMana": "Neural Catalyst",
    "CurrencyJewelleryQualityDefences": "Carapace Catalyst",
    "CurrencyJewelleryQualityPhysical": "Uul-Netol's Catalyst",
    "CurrencyJewelleryQualityAttack": "Reaver Catalyst",
    "CurrencyJewelleryQualityCaster": "Sibilant Catalyst",
    "CurrencyJewelleryQualitySpeed": "Skittering Catalyst",
    "CurrencyJewelleryQualityAttribute": "Adaptive Catalyst",
    "CurrencyAddSkillGemSocket": "Lesser Jeweller's Orb",
    "CurrencyAddSkillGemSocket2": "Greater Jeweller's Orb",
    "CurrencyAddSkillGemSocket3": "Perfect Jeweller's Orb",
    "CurrencyAddSkillGemSocket4": "Greater Jeweller's Orb",
    "CurrencyAddSkillGemSocket5": "Perfect Jeweller's Orb",
    "CurrencyBreachShard": "Breach Splinter",
    "CurrencyRerollRemnant": "Exotic Coinage",
    "CurrencyVerisiumMetal1": "Verisium",
    "OmenOnAnnulRemoveAbyssMod": "Omen of Light",
    "OmenChaosLowestLevelMod": "Omen of Whittling",
    "OmenOnChaosMapMonsterEffectiveness": "Omen of Chaotic Effectiveness",
    "OmenOnChaosMapPackSize": "Omen of Chaotic Quantity",
    "OmenExaltAddTwoMods": "Omen of Greater Exaltation",
    "OmenOnAbyssRerollOptions": "Omen of Abyssal Echoes",
    "OmenOnAbyssVeilAllAndCorrupt": "Omen of Putrefaction",
    "OmenSellVendorRandomise": "Omen of Gambling",
    "OmenOnChaosMapMonsterRarity": "Omen of Chaotic Monsters",
    "OmenOnChaosMapItemRarity": "Omen of Chaotic Rarity",
    "CurrencyRerollRare2": "Greater Chaos Orb",
    "RuneEnhanceGreater": "Greater Iron Rune",
    "AbyssPinnacleKey": "Kulemak's Invitation",
    "RitualPinnacleKey": "An Audience with the King",
    "RitualPinnacleEffigyPiece": "Call of the Shadows",
    "VaultKeyWorldDrop": "Twilight Reliquary Key",
}

MIN_VOL = 20         # Mindestmenge des Items, die in der Stunde gehandelt wurde
TOP = 30             # so viele Zeilen im Bericht
SORT_BY = "maxprofit"   # "maxprofit" = größter möglicher Gewinn jetzt zuerst; auch "avg" möglich
HIDE_NEGATIVE_24H = True   # Flips mit negativem 24h-Durchschnitt ausblenden
ONLY_POSITIVE_NOW = True   # nur Flips, die in der letzten Stunde im Plus waren
MIDDLE_HUBS = [CHAOS]   # Zwischenwährungen; Start und Ende sind immer Divine


def name(cid):
    return HUBS.get(cid, short(cid))


def pretty(cid):
    """Schöner Anzeigename: echter Spielname, sonst eine lesbare Form der ID."""
    s = short(cid)
    if s in NAMES:
        return NAMES[s]
    m = _re.fullmatch(r"SkillGemUncut(\d+)", s)
    if m:
        return f"Uncut Skill Gem (Lv {m.group(1)})"
    m = _re.fullmatch(r"SupportGemUncut(\d+)", s)
    if m:
        return f"Uncut Support Gem (Lv {m.group(1)})"
    s = _re.sub(r"^(Currency|Omen)", lambda mm: mm.group(1) + " ", s)
    return _re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", s).replace("  ", " ").strip()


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
    s1 = l1[0]                       # Menge h2, die du für 1 h1 bekommst
    s2 = l1[0] * l2[0]               # Menge Item
    s3 = l1[0] * l2[0] * l3[0]       # Menge h1 am Ende

    # Wie viele Einheiten von h1 entsprechen 1 Divine?
    if h1 == DIVINE:
        units = 1.0
    else:
        to_div = leg(mk, h1, DIVINE)
        units = 1 / to_div[0] if to_div else None

    # Gold wird pro BEKOMMENER Einheit bezahlt, bei jedem der drei Schritte:
    #   Schritt 1: s1 Stück h2 bekommen, Schritt 2: s2 Stück Item, Schritt 3: s3 Stück h1.
    gold = None
    item_gold = GOLD.get(short(x))
    gold_known = item_gold is not None
    if units is not None:
        gold = units * (
            s1 * GOLD[short(h2)]
            + s2 * (item_gold or 0)
            + s3 * GOLD[short(h1)]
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
        if ONLY_POSITIVE_NOW and now["avg"] <= 0:
            continue
        if HIDE_NEGATIVE_24H and sum(series) / len(series) <= 0:
            continue
        results.append((now, series, h1, h2, x))

results.sort(key=lambda t: t[0][SORT_BY], reverse=True)


def gold_per_profit(now):
    """Gold-Kosten je 1 Divine Gewinn. Ein + heißt: Item-Gold fehlt, Wert ist ein Mindestwert."""
    profit_d = now["avg"] / 100
    if now["gold"] is None or not profit_d > 0:
