"""Genera salida/resultado.html (autocontenido) a partir de entries.json, revision_manual.json y extraccion/*.json."""
import html
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "parsed"
OUT = ROOT / "salida" / "resultado.html"


def e(s):
    return html.escape(str(s if s is not None else "No consta"))


def eur(x):
    return "No consta" if x is None else f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def fecha_key(fh):
    try:
        return datetime.strptime(fh, "%d/%m/%Y %H:%M")
    except Exception:  # noqa: BLE001
        return datetime.max


def src(t):
    return f'<span class="src">{e(t)}</span>'


CSS = """
:root{--bg:#f7f7f5;--card:#fff;--ink:#1d1d1b;--muted:#6b6b66;--line:#e4e3de;--accent:#1f5fae;--accent-soft:#e8f0fa;
--warn:#8a5a00;--warn-soft:#fff4dc;--bad:#a12a2a;--bad-soft:#fbe9e9;--ok:#1d6b3a;--ok-soft:#e5f4ea;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#151514;--card:#1f1f1d;--ink:#ecebe6;--muted:#a3a29c;
--line:#34332f;--accent:#7fb0ef;--accent-soft:#1d2a3a;--warn:#f0c062;--warn-soft:#3a2e14;--bad:#f08c8c;--bad-soft:#3a1d1d;--ok:#7fd39b;--ok-soft:#173022;}}
:root[data-theme="dark"]{--bg:#151514;--card:#1f1f1d;--ink:#ecebe6;--muted:#a3a29c;--line:#34332f;--accent:#7fb0ef;--accent-soft:#1d2a3a;
--warn:#f0c062;--warn-soft:#3a2e14;--bad:#f08c8c;--bad-soft:#3a1d1d;--ok:#7fd39b;--ok-soft:#173022;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 16px 64px}
h1{font-size:1.7rem;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:1.25rem;margin:40px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--line)}
h3{font-size:1rem;margin:18px 0 8px;color:var(--accent)}
.sub{color:var(--muted);margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:14px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:1.6rem;line-height:1.1}
.kpi span{color:var(--muted);font-size:.85rem}
ul.crit{margin:6px 0 0;padding-left:20px}ul.crit li{margin:4px 0}
.tbl{width:100%;overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:.9rem}
th,td{text-align:left;vertical-align:top;padding:7px 9px;border-bottom:1px solid var(--line)}
th{background:var(--accent-soft);font-weight:600;position:sticky;top:0}
td.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
a{color:var(--accent)}
.src{display:block;color:var(--muted);font-size:.8rem;font-style:italic;margin-top:2px}
.badge{display:inline-block;font-size:.75rem;padding:1px 8px;border-radius:99px;font-weight:600;margin-left:6px;vertical-align:middle}
.b-warn{background:var(--warn-soft);color:var(--warn)}.b-ok{background:var(--ok-soft);color:var(--ok)}.b-bad{background:var(--bad-soft);color:var(--bad)}
.alert{background:var(--warn-soft);color:var(--ink);border-left:4px solid var(--warn);padding:8px 12px;border-radius:6px;margin:10px 0;font-size:.9rem}
.meta{display:grid;grid-template-columns:160px 1fr;gap:4px 12px;font-size:.9rem;margin-bottom:6px}
.meta dt{color:var(--muted)}.meta dd{margin:0;word-break:break-word}
.blocks{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.block{border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.block.full{grid-column:1/-1}
.block h3{margin-top:4px}
nav.toc{columns:2;font-size:.9rem}nav.toc a{display:block;padding:2px 0}
details summary{cursor:pointer;color:var(--accent);font-weight:600}
@media (max-width:760px){.blocks{grid-template-columns:1fr}.meta{grid-template-columns:1fr}nav.toc{columns:1}h1{font-size:1.35rem}}
@media print{th{position:static}.card{break-inside:avoid}}
"""


def ficha(r, d, idx):
    pr = d["precio"]
    out = [f'<section class="card" id="f{idx}">',
           f'<h2 style="margin-top:0;border:0">{idx}. {e(r["expediente"])} — {e(r["title"])}</h2>']
    if d.get("pendiente"):
        out.append(f'<div class="alert"><b>Pendiente:</b> {e(d["pendiente"])}</div>')
    for o in d.get("observaciones") or []:
        if any(k in o.upper() for k in ("FÓRMULA", "INVERTID", "ERRATA")):
            out.append(f'<div class="alert">⚠️ {e(o)}</div>')
    out.append('<dl class="meta">'
               f'<dt>Órgano</dt><dd>{e(r["organo"])}</dd>'
               f'<dt>Enlace</dt><dd><a href="{e(r["link"])}" target="_blank" rel="noopener">{e(r["link"])}</a></dd>'
               f'<dt>Publicación</dt><dd>24/11/2026 (DOC_CN en perfil) · feed {e(r["feed"])}</dd>'
               f'<dt>Procedimiento</dt><dd>{e(d.get("procedimiento"))}</dd>'
               f'<dt>CPV</dt><dd>{e(", ".join(r.get("cpvs") or []) or "No consta")}</dd></dl>')
    out.append('<div class="blocks">')
    out.append(f'<div class="block full"><h3>1 · Qué piden</h3><p style="margin:0">{e(d["objeto"]["texto"])}</p>{src(d["objeto"]["fuente"])}</div>')
    rows = "".join(f'<tr><th scope="row">{lab}</th><td>{e(pr[k])}{src(pr[k + "_fuente"])}</td></tr>'
                   for k, lab in [("sin_iva", "Sin IVA"), ("con_iva", "Con IVA"), ("valor_estimado", "Valor estimado"),
                                  ("duracion", "Duración"), ("prorrogas", "Prórrogas"), ("forma_pago", "Forma de pago")])
    out.append(f'<div class="block full"><h3>2 · Cuánto pagan</h3><div class="tbl"><table>{rows}</table></div></div>')
    if d["criterios"]:
        crit = "".join(
            f'<tr><td>{"&nbsp;&nbsp;&nbsp;↳ " if c["criterio"].startswith("  ") else ""}{e(c["criterio"].strip())}</td>'
            f'<td class="num">{e(c["puntos"])}</td><td>{e(c["calculo"])}{src(c["fuente"])}</td></tr>' for c in d["criterios"])
    else:
        crit = '<tr><td colspan="3">No consta</td></tr>'
    out.append('<div class="block full"><h3>3 · Baremo</h3><div class="tbl"><table><thead><tr><th>Criterio</th><th>Puntos</th>'
               f'<th>Cómo se calcula</th></tr></thead><tbody>{crit}</tbody></table></div>'
               f'<p><b>Fórmula del precio:</b> {e(d["formula_precio"]["texto"])}{src(d["formula_precio"]["fuente"])}</p>'
               f'<p style="margin-bottom:0"><b>Baja temeraria / anormal:</b> {e(d["baja_temeraria"]["texto"])}{src(d["baja_temeraria"]["fuente"])}</p></div>')
    c = d["cierre"]
    out.append(f'<div class="block full"><h3>4 · Cierre</h3><p style="margin:0 0 6px"><b>Fecha y hora límite:</b> {e(c["fecha_hora"])}'
               f'{src(c["fecha_fuente"])}</p><p style="margin:0"><b>Dónde se presenta:</b> {e(c["lugar"])}{src(c["lugar_fuente"])}</p></div>')
    out.append("</div>")
    otras = [o for o in d.get("observaciones") or [] if not any(k in o.upper() for k in ("FÓRMULA", "INVERTID", "ERRATA"))]
    if otras:
        out.append("<details><summary>Observaciones</summary><ul>" + "".join(f"<li>{e(o)}</li>" for o in otras) + "</ul></details>")
    out.append("</section>")
    return "\n".join(out)


def main():
    entries = {k.rsplit("/", 1)[-1]: v for k, v in json.loads((P / "entries.json").read_text(encoding="utf-8")).items()}
    rev = {k: v for k, v in json.loads((P / "revision_manual.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
    ext = {}
    for f in (P / "extraccion").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        ext[d["entry"]] = d
    inc = [(entries[n], ext[n]) for n, v in rev.items() if v["decision"] == "incluir"]
    inc.sort(key=lambda x: fecha_key(x[1]["cierre"]["fecha_hora"]))
    dud = [(entries[n], v) for n, v in rev.items() if v["decision"] == "dudosa"]
    exc = [(entries[n], v) for n, v in rev.items() if v["decision"] == "excluir"]
    repub = []
    import csv
    with open(P / "excluidas_republicadas.csv", encoding="utf-8-sig") as f:
        repub = list(csv.DictReader(f, delimiter=";"))
    verif = (ROOT / "salida" / "verificacion.md").exists()

    H = ['<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>Licitaciones TIC 24/11/2026</title>", f"<style>{CSS}</style></head><body><main>",
         "<h1>Licitaciones de desarrollo web, software e IA &lt; 70.000 €</h1>",
         f'<p class="sub">Anuncios de licitación publicados en España el <b>24/11/2026</b> · Fuente: datos abiertos de PLACSP · Generado el {datetime.now():%d/%m/%Y %H:%M}</p>',
         '<div class="kpis">'
         f'<div class="kpi"><b>{len(inc)}</b><span>en la lista principal</span></div>'
         f'<div class="kpi"><b>{len(dud)}</b><span>dudosas (lista aparte)</span></div>'
         f'<div class="kpi"><b>{len(exc)}</b><span>excluidas en revisión manual</span></div>'
         f'<div class="kpi"><b>{len(repub)}</b><span>excluidas por republicación</span></div></div>',
         '<section class="card"><h3 style="margin-top:0">Criterios aplicados</h3><ul class="crit">'
         "<li><b>Fuente:</b> ZIP mensuales 2026-11 de los dos feeds de PLACSP: <i>licitacionesPerfilesContratanteCompleto3</i> (perfiles) y <i>PlataformasAgregadasSinMenores</i> (plataformas autonómicas). Sin contratos menores. Se toma la última versión de cada entry y se descartan los borrados.</li>"
         "<li><b>Fecha:</b> la <u>primera</u> publicación del anuncio de licitación (DOC_CN) en el perfil del contratante debe ser el 24/11/2026. No se usa el &lt;updated&gt;. Los DOC_CN re-emitidos ese día por modificación de un anuncio anterior se excluyen.</li>"
         "<li><b>Importe:</b> presupuesto base de licitación sin IVA &lt; 70.000 €. Si tiene lotes y el total ≥ 70.000 € con algún lote por debajo, va a dudosas. En Galicia el XML trae el importe con IVA en el campo sin IVA; se ha corregido con el PCAP.</li>"
         "<li><b>Temática:</b> CPV 72xxxxxx, 48xxxxxx (incluye 72413000) o palabras clave en el título, más revisión manual con el PPT (se excluye hardware, telecomunicaciones y falsos positivos como «licencia de uso» de dominio público).</li>"
         "<li><b>Datos de pliegos:</b> cada dato cita documento y página del PDF. Las fórmulas que eran imagen se han verificado visualmente. «No consta» si no aparece. La fecha y hora de cierre son las del XML (TenderSubmissionDeadlinePeriod), contrastadas con el PCAP"
         + (" y auditadas de forma independiente (ver <i>salida/verificacion.md</i>)" if verif else "") + ".</li></ul></section>",
         "<h2>Tabla resumen</h2><div class=\"tbl card\" style=\"padding:0\"><table><thead><tr><th>#</th><th>Expediente</th><th>Órgano</th><th>Título</th>"
         "<th>Sin IVA</th><th>Con IVA</th><th>Valor estimado</th><th>Cierre</th></tr></thead><tbody>"]
    for i, (r, d) in enumerate(inc, 1):
        H.append(f'<tr><td>{i}</td><td><a href="#f{i}">{e(r["expediente"])}</a></td><td>{e(r["organo"])}</td><td>{e(r["title"])}</td>'
                 f'<td class="num">{e(d["precio"]["sin_iva"].split(" (")[0])}</td><td class="num">{e(d["precio"]["con_iva"].split(" (")[0])}</td>'
                 f'<td class="num">{e(d["precio"]["valor_estimado"].split(" (")[0])}</td><td class="num">{e(d["cierre"]["fecha_hora"])}</td></tr>')
    H.append("</tbody></table></div>")
    H.append("<h2>Fichas</h2>")
    for i, (r, d) in enumerate(inc, 1):
        H.append(ficha(r, d, i))
    H.append('<h2>Dudosas <span class="badge b-warn">lista aparte</span></h2><div class="tbl card" style="padding:0"><table><thead><tr>'
             "<th>Expediente</th><th>Órgano</th><th>Título</th><th>Total sin IVA (XML)</th><th>Motivo</th><th>Parte que encaja</th><th>Importe de esa parte</th></tr></thead><tbody>")
    for r, v in dud:
        en = v.get("encaja") or {}
        H.append(f'<tr><td><a href="{e(r["link"])}" target="_blank" rel="noopener">{e(r["expediente"])}</a></td><td>{e(r["organo"])}</td><td>{e(r["title"])}</td>'
                 f'<td class="num">{eur(r.get("importe_sin_iva"))}</td><td>{e(v["motivo"])}</td>'
                 f'<td>{e(en.get("parte"))}{src(en.get("fuente", ""))}<span class="src">{e(en.get("nota", ""))}</span></td>'
                 f'<td>Sin IVA: {e(en.get("sin_iva"))}<br>Con IVA: {e(en.get("con_iva"))}</td></tr>')
    H.append("</tbody></table></div>")
    H.append('<h2>Excluidas</h2><details class="card"><summary>Excluidas en la revisión manual de temática (' + str(len(exc)) + ")</summary><div class=\"tbl\"><table><thead><tr>"
             "<th>Expediente</th><th>Órgano</th><th>Título</th><th>Motivo</th></tr></thead><tbody>")
    for r, v in exc:
        H.append(f'<tr><td>{e(r["expediente"])}</td><td>{e(r["organo"])}</td><td>{e(r["title"])}</td><td>{e(v["motivo"])}</td></tr>')
    H.append("</tbody></table></div></details>")
    H.append('<details class="card"><summary>Excluidas por republicación: primer DOC_CN anterior al 24/11 (' + str(len(repub)) + ")</summary><div class=\"tbl\"><table><thead><tr>"
             "<th>Expediente</th><th>Órgano</th><th>Título</th><th>Primera publicación</th></tr></thead><tbody>")
    for r in repub:
        H.append(f'<tr><td>{e(r["expediente"])}</td><td>{e(r["organo"])}</td><td>{e(r["titulo"])}</td><td>{e(r["nota"])}</td></tr>')
    H.append("</tbody></table></div></details>")
    H.append("</main></body></html>")
    OUT.write_text("\n".join(H), encoding="utf-8")
    print(f"{OUT} principal={len(inc)} dudosas={len(dud)} excluidas={len(exc)} republicadas={len(repub)}")


if __name__ == "__main__":
    main()
