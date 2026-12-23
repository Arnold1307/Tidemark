"""Bericht als Markdown, HTML und JSON. Durchsatz steht immer neben Stabilität."""

from html import escape

from tidemark.metrics import DEFINITIONS, Metric

PAIRS = (("Durchsatz", ("D-1", "D-2", "K-1")), ("Stabilität", ("D-3", "D-4", "D-5")),
         ("KI und Prüfung", ("K-3", "K-5", "K-7")))
# Ob mehr besser ist. None: ohne Zusammenhang nicht zu bewerten.
MORE_IS_BETTER = {"D-1": True, "D-2": False, "D-3": False, "D-4": False, "D-5": False, "K-1": False, "K-5": True}
STYLE = """
:root{color-scheme:light;--t:#0F172A;--m:#475569;--b:#E2E8F0;--s:#F5F7FA}*{box-sizing:border-box}
body{margin:0;background:var(--s);color:var(--t);font:16px/1.5 'IBM Plex Sans','Segoe UI',system-ui,sans-serif}
main{max-width:1000px;margin:0 auto;padding:32px 16px}h1{font-size:32px;margin:0 0 8px}h2{font-size:20px;margin:32px 0 8px}
p{color:var(--m);max-width:70ch}dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:0}
dl div{background:#fff;border:1px solid var(--b);border-radius:8px;padding:16px}dt{color:var(--m);font-size:14px}
dd{margin:0}.v{font-size:32px;font-weight:600;font-variant-numeric:tabular-nums}.n{color:var(--m);font-size:14px}
.good{color:#047857}.bad{color:#B91C1C}
"""


def number(value: float | None, unit: str) -> str:
    if value is None:
        return "–"
    if 0 < abs(value) < 0.01:
        return f"unter 0,01 {unit}".strip()
    text = f"{value:,.2f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",")
    return f"{text} {unit}".strip()


def change(metric: Metric, before: dict[str, float | None]) -> tuple[str, str]:
    """Veränderung zum Vergleichswert und ihre Bewertung."""
    old = before.get(metric.id)
    if metric.value is None or old is None:
        return "", ""
    if old == 0:
        return ("unverändert", "") if metric.value == 0 else (f"vorher {number(old, metric.unit)}", "")
    percent = (metric.value - old) / abs(old) * 100
    better = MORE_IS_BETTER.get(metric.id)
    style = "" if better is None or abs(percent) < 1 else "good" if (percent > 0) == better else "bad"
    return f"{percent:+.0f} % zum Vergleich", style


def notes(metric: Metric) -> str:
    span = f"95-%-Bereich {number(metric.low, '')} bis {number(metric.high, metric.unit)}" if metric.low is not None else ""
    return ", ".join(filter(None, [f"{metric.count} {'Fall' if metric.count == 1 else 'Fälle'}" if metric.count else "", span, metric.note]))


def markdown(title: str, period: str, metrics: list[Metric], before: dict[str, float | None]) -> str:
    by_id = {metric.id: metric for metric in metrics}
    lines = [f"# {title}", "", f"Zeitraum {period} · Definitionen Version {DEFINITIONS}", ""]
    for heading, names in PAIRS:
        lines += [f"## {heading}", "", "| Kennzahl | Wert | Veränderung | Hinweis |", "|---|---|---|---|"]
        lines += [f"| {m.id} {m.name} | {number(m.value, m.unit)} | {change(m, before)[0]} | {notes(m)} |"
                  for m in (by_id[name] for name in names)]
        lines.append("")
    lines += ["Die Zahlen gelten für Dienste und das Portfolio, nie für einzelne Personen. "
              "Ein Zusammenhang zwischen zwei Kennzahlen belegt keine Ursache.", ""]
    return "\n".join(lines)


def html(title: str, period: str, metrics: list[Metric], before: dict[str, float | None]) -> str:
    by_id, body = {metric.id: metric for metric in metrics}, ""
    for heading, names in PAIRS:
        cards = ""
        for metric in (by_id[name] for name in names):
            text, style = change(metric, before)
            cards += (f"<div><dt>{metric.id} {escape(metric.name)}</dt><dd><span class=v>"
                      f"{escape(number(metric.value, metric.unit))}</span><br>"
                      + (f'<span class="n {style}">{escape(text)}</span><br>' if text else "") +
                      f'<span class=n>{escape(notes(metric))}</span></dd></div>')
        body += f"<h2>{heading}</h2><dl>{cards}</dl>"
    return (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{STYLE}</style></head>'
            f"<body><main><h1>{escape(title)}</h1><p>Zeitraum {escape(period)}, Definitionen Version {DEFINITIONS}. "
            f"Die Zahlen gelten für Dienste und das Portfolio, nie für einzelne Personen.</p>{body}</main></body></html>\n")
