"""Genera fichas/*.md y salida/licitaciones_2026-11-24.xlsx a partir de:
  data/parsed/entries.json, revision_manual.json, extraccion/*.json, deleted/excluidas csv.
"""
import csv
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "parsed"
FICHAS = ROOT / "fichas"
SALIDA = ROOT / "salida"


def safe(s):
    return re.sub(r"[^\w.-]+", "_", s or "sin_expediente")[:80]


def eur(x):
    return "" if x is None else f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def load():
    entries = json.loads((P / "entries.json").read_text(encoding="utf-8"))
    by_num = {k.rsplit("/", 1)[-1]: v for k, v in entries.items()}
    rev = {k: v for k, v in json.loads((P / "revision_manual.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
    ext = {}
    for f in (P / "extraccion").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        ext[d["entry"]] = d
    return by_num, rev, ext


def encaja_txt(v):
    e = v.get("encaja")
    if not e:
        return ""
    return (f"{v['motivo']} || PARTE QUE ENCAJA: {e['parte']} — sin IVA {e['sin_iva']} / con IVA {e['con_iva']} "
            f"(fuente: {e['fuente']}). {e['nota']}")


def ficha_md(r, d, decision, motivo):
    pr = d["precio"]
    L = [f"# {r['expediente']} — {r['title']}", ""]
    if d.get("pendiente"):
        L += [f"> ⚠️ **PENDIENTE:** {d['pendiente']}", ""]
    if decision == "dudosa":
        L += [f"> ⚠️ **DUDOSA:** {motivo}", ""]
    L += [
        "| Campo | Valor |", "|---|---|",
        f"| Expediente | {r['expediente']} |",
        f"| Órgano | {r['organo']} |",
        f"| Título | {r['title']} |",
        f"| Enlace | {r['link']} |",
        f"| Publicación (DOC_CN perfil) | 24/11/2026 |",
        f"| Feed | {r['feed']} |",
        f"| Procedimiento | {d.get('procedimiento', 'No consta')} |",
        f"| Importes XML (sin IVA / con IVA / VE) | {eur(r.get('importe_sin_iva'))} / {eur(r.get('importe_con_iva')) or 'No consta'} / {eur(r.get('valor_estimado'))} |",
        f"| CPV | {', '.join(r.get('cpvs') or []) or 'No consta'} |",
        "", "## 1. Qué piden", "", d["objeto"]["texto"], "", f"*Fuente: {d['objeto']['fuente']}*", "",
        "## 2. Cuánto pagan", "", "| Concepto | Valor | Fuente |", "|---|---|---|",
    ]
    for k, lab in [("sin_iva", "Presupuesto sin IVA"), ("con_iva", "Presupuesto con IVA"), ("valor_estimado", "Valor estimado"),
                   ("duracion", "Duración"), ("prorrogas", "Prórrogas"), ("forma_pago", "Forma de pago")]:
        L.append(f"| {lab} | {pr[k]} | {pr[k + '_fuente']} |")
    L += ["", "## 3. Baremo", "", "| Criterio | Puntos | Cómo se calcula | Fuente |", "|---|---|---|---|"]
    if d["criterios"]:
        for c in d["criterios"]:
            L.append(f"| {c['criterio']} | {c['puntos']} | {c['calculo']} | {c['fuente']} |")
    else:
        L.append("| No consta | – | – | – |")
    L += ["", f"**Fórmula del precio:** {d['formula_precio']['texto']}  ", f"*Fuente: {d['formula_precio']['fuente']}*", "",
          f"**Baja temeraria / anormal:** {d['baja_temeraria']['texto']}  ", f"*Fuente: {d['baja_temeraria']['fuente']}*", "",
          "## 4. Cierre", "",
          f"- **Fecha y hora límite:** {d['cierre']['fecha_hora']} — *{d['cierre']['fecha_fuente']}*",
          f"- **Dónde se presenta:** {d['cierre']['lugar']} — *{d['cierre']['lugar_fuente']}*", ""]
    if d.get("observaciones"):
        L += ["## Observaciones", ""] + [f"- {o}" for o in d["observaciones"]] + [""]
    L += ["---", "*PCAP/PPT/anexos y páginas citados según la numeración del PDF descargado en `pliegos/" + safe(r["expediente"]) + "/` (ver `indice.json`).*"]
    return "\n".join(L)


def main():
    by_num, rev, ext = load()
    FICHAS.mkdir(exist_ok=True)
    SALIDA.mkdir(exist_ok=True)
    rows = {"incluir": [], "dudosa": [], "excluir": []}
    for num, v in rev.items():
        r = by_num[num]
        d = ext.get(num)
        if d and v["decision"] != "excluir":
            (FICHAS / f"{safe(r['expediente'])}.md").write_text(ficha_md(r, d, v["decision"], v["motivo"]), encoding="utf-8")
        rows[v["decision"]].append((r, d, v))

    wb = Workbook()
    hdr = ["Expediente", "Órgano", "Título", "Enlace", "Feed", "Sin IVA (pliego)", "Con IVA (pliego)", "Valor estimado (pliego)",
           "Sin IVA (XML)", "Con IVA (XML)", "VE (XML)", "Duración", "Prórrogas", "Forma de pago", "Qué piden",
           "Baremo (resumen)", "Fórmula precio", "Baja temeraria", "Cierre (fecha/hora)", "Dónde se presenta", "Ficha", "Nota"]

    def sheet(ws, lst):
        ws.append(hdr)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="305496")
        for r, d, v in sorted(lst, key=lambda x: x[0]["organo"] or ""):
            if d:
                pr = d["precio"]
                bar = "; ".join(f"{c['criterio'].strip()} ({c['puntos']})" for c in d["criterios"] if not c["criterio"].startswith("  ")) or "No consta"
                vals = [pr["sin_iva"], pr["con_iva"], pr["valor_estimado"]]
                rest = [pr["duracion"], pr["prorrogas"], pr["forma_pago"], d["objeto"]["texto"], bar,
                        d["formula_precio"]["texto"], d["baja_temeraria"]["texto"], d["cierre"]["fecha_hora"], d["cierre"]["lugar"],
                        f"fichas/{safe(r['expediente'])}.md"]
            else:
                vals = ["Sin extraer"] * 3
                fin = f"{r.get('fin_plazo_fecha') or ''} {r.get('fin_plazo_hora') or ''} (XML)"
                rest = [""] * 7 + [fin, "", ""]
            ws.append([r["expediente"], r["organo"], r["title"], r["link"], r["feed"], *vals,
                       r.get("importe_sin_iva"), r.get("importe_con_iva"), r.get("valor_estimado"), *rest,
                       encaja_txt(v) or (d or {}).get("pendiente") or v["motivo"]])
        widths = [22, 30, 50, 30, 10, 22, 22, 22, 12, 12, 12, 25, 20, 35, 60, 50, 35, 40, 18, 35, 30, 45]
        for i, w in enumerate(widths):
            ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"

    ws = wb.active
    ws.title = "Licitaciones"
    sheet(ws, rows["incluir"])
    sheet(wb.create_sheet("Dudosas"), rows["dudosa"])
    sheet(wb.create_sheet("Excluidas (revisión)"), rows["excluir"])

    ws = wb.create_sheet("Excluidas (republicadas)")
    with open(P / "excluidas_republicadas.csv", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.reader(f, delimiter=";")):
            ws.append(row)
    ws = wb.create_sheet("Metodología")
    for line in [
        "Fuente: datos abiertos PLACSP, ZIP mensuales 2026-11 de licitacionesPerfilesContratanteCompleto3 y PlataformasAgregadasSinMenores (descargados el 30/11/2026).",
        "Por cada entry se toma la última versión (<updated>) y se descartan los at:deleted-entry.",
        "Fecha: se exige que la PRIMERA fecha del DOC_CN en un medio 'Perfil' (Perfil del contratante / PCPCM) sea 2026-11-24. No se usa el <updated>.",
        "Las re-emisiones del DOC_CN (Euskadi y algunos perfiles PLACSP) con primera publicación anterior van a 'Excluidas (republicadas)'.",
        "Importe: TaxExclusiveAmount < 70.000. Con lotes, si el total ≥ 70k y algún lote < 70k → Dudosas.",
        "Galicia (contratosdegalicia) publica en TaxExclusiveAmount el importe CON IVA (= VE × 1,21). Comprobado: ese día no había ninguna TIC de Galicia entre 70.000 y 84.700 que se perdiera por ello.",
        "Temática: CPV 72*/48* (incluye 72413000) o palabras clave en título/objeto, más revisión manual (data/parsed/revision_manual.json) y repaso de las 337 'borde'.",
        "Extracción: texto por página con pdfplumber. Cada dato cita documento y página del PDF. Fórmulas en imagen verificadas visualmente (pliegos/_img). 'No consta' si no aparece.",
        "Fecha/hora de cierre: TenderSubmissionDeadlinePeriod del XML, contrastada con el PCAP cuando este da un plazo.",
    ]:
        ws.append([line])
    ws.column_dimensions["A"].width = 160
    out = SALIDA / "licitaciones_2026-11-24.xlsx"
    wb.save(out)
    print(f"fichas: {len(list(FICHAS.glob('*.md')))}  incluir={len(rows['incluir'])} dudosa={len(rows['dudosa'])} excluir={len(rows['excluir'])}  -> {out}")


if __name__ == "__main__":
    main()
