
# 6) Schöne Webseite (index.html) im Stil eines Terminal-Tools
import html as _html
import re as _re


def _pretty(cid):
    n = name(cid)
    if cid in HUBS:
        return n
    n = _re.sub(r"^(Currency|Omen)", lambda m: m.group(1) + " ", n)
    return _re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", n).replace("  ", " ").strip()


def _fmt(v):
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


head = ["Item", "Weg", "PnL", "Best", "Worst", "24h Ø", "Gehalten", "Fits d",
        "Vol", "Max Gewinn d", "Gold/d", "Gold je Gewinn-d", "Playbook"]
trs = []
for now, series, h1, h2, x in results[:TOP]:
    c1, c2 = name(h1)[0].lower(), name(h2)[0].lower()
    avg24 = sum(series) / len(series)
    held = sum(1 for s in series if s > 0)
    playbook = (f"1{c1}→{_fmt(now['s1'])}{c2}, {_fmt(now['s1'])}{c2}→{_fmt(now['s2'])}, "
                f"{_fmt(now['s2'])}→{_fmt(now['s3'])}{c1}")
    if now["gold"] is None:
        gold_txt, gpp_txt = "?", "?"
    else:
        plus = "" if now["gold_known"] else "?"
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
<p class="meta">Daten der Stunde {stamp} UTC (letzte abgeschlossene Stunde). Schätzung aus Stundenwerten, keine Garantie.</p>
<div class="wrap"><table>
<tr>{"".join(f"<th>{h}</th>" for h in head)}</tr>
{chr(10).join(trs)}
</table></div>
<details><summary>Spalten erklärt</summary>
<p>PnL = Gewinn mit Durchschnittspreisen. Best/Worst = günstigste/ungünstigste Preise der Stunde.
24h Ø = Durchschnitts-PnL der letzten 24 Stunden. Gehalten = Stunden im Plus.
Fits d = so viel Einsatz (in Divine) passt in die gehandelte Menge. Max Gewinn d = Fits d mal PnL.
Gold/d = Gold für einen Kreislauf mit 1 Divine. Ein ? hinter der Zahl: Gold-Kosten des Items fehlen, Wert ist ein Mindestwert.</p>
</details>
</body></html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(page)
