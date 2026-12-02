"""Filtra entries.json: DOC_CN del 24/11/2026 + importe + temática.

Salida en data/parsed/:
  candidatas.csv        fecha OK, importe < 70k, temática OK
  dudosas.csv           temática OK pero importe/lotes/fecha dudosos
  descartadas_borde.csv fecha + importe OK pero sin temática (para repaso manual)
  candidatas.json       registros completos de candidatas + dudosas
"""
import csv
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "parsed"
FECHA = "2026-11-24"
LIMITE = 70000.0

KEYWORDS = [
    r"software", r"aplicaci[oó]n(es)?", r"\bapps?\b", r"\bweb\b", r"p[aá]gina web", r"portal(es)?",
    r"sede electr[oó]nica", r"plataforma (digital|tecnol[oó]gica|web|online|electr[oó]nica)",
    r"inteligencia artificial", r"\bIA\b", r"\bAI\b", r"chatbot", r"asistente virtual",
    r"desarrollo (de|del) (sistema|herramienta|plataforma|aplicaci)", r"programaci[oó]n inform",
    r"sistema(s)? de informaci[oó]n", r"inform[aá]tic[oa]s?", r"digitalizaci[oó]n", r"\bERP\b", r"\bCRM\b",
    r"licencia(s)?", r"mantenimiento evolutivo", r"intranet", r"base de datos", r"big data", r"machine learning",
]
KW_RE = [re.compile(k, re.I) for k in KEYWORDS]


def norm(s):
    return unicodedata.normalize("NFC", s or "")


def tematica(r):
    motivos = []
    cpvs = set(r.get("cpvs") or [])
    for lot in r.get("lotes") or []:
        cpvs |= set(lot.get("cpvs") or [])
    hit = sorted(c for c in cpvs if c.startswith(("72", "48")))
    if hit:
        motivos.append("CPV " + ",".join(hit))
    texto = norm(r.get("title")) + " " + norm(r.get("objeto"))
    kws = sorted({m.group(0) for k in KW_RE for m in [k.search(texto)] if m})
    if kws:
        motivos.append("KW " + ",".join(kws))
    return motivos


def fechas_cn(r):
    plat, otros = [], []
    for x in r.get("doc_cn_dates") or []:
        medio, fecha = x.rsplit("|", 1)
        (plat if "perfil" in medio.lower() else otros).append((medio, fecha))
    return plat, otros


def fila(r, motivos, nota=""):
    plat, otros = fechas_cn(r)
    lotes = r.get("lotes") or []
    return {
        "expediente": r.get("expediente"), "organo": r.get("organo"), "titulo": norm(r.get("title")),
        "enlace": r.get("link"), "feed": r.get("feed"), "estado": r.get("estado"),
        "importe_sin_iva": r.get("importe_sin_iva"), "importe_con_iva": r.get("importe_con_iva"),
        "valor_estimado": r.get("valor_estimado"), "cpvs": ",".join(r.get("cpvs") or []),
        "n_lotes": len(lotes), "lotes_sin_iva": " | ".join(f"{l['id']}:{l['importe_sin_iva']}" for l in lotes),
        "fin_plazo": f"{r.get('fin_plazo_fecha') or ''} {r.get('fin_plazo_hora') or ''}".strip(),
        "fechas_doc_cn_perfil": ",".join(f for _, f in plat), "fechas_doc_cn_otros": ",".join(f"{m}:{f}" for m, f in otros),
        "motivo_tematica": " ; ".join(motivos), "nota": nota, "entry_id": r.get("entry_id"),
    }


def write(name, rows):
    path = P / name
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        cols = list(rows[0].keys()) if rows else ["expediente"]
        w = csv.DictWriter(f, fieldnames=cols, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)}")


def main():
    entries = json.loads((P / "entries.json").read_text(encoding="utf-8"))
    deleted = json.loads((P / "deleted.json").read_text(encoding="utf-8"))
    cand, dud, borde, repub, full = [], [], [], [], {}
    for eid, r in entries.items():
        plat, otros = fechas_cn(r)
        fechas_plat = {f for _, f in plat}
        en_otro = any(f == FECHA for _, f in otros)
        notas = []
        republicada = False
        if fechas_plat:
            primera = min(fechas_plat)
            if primera == FECHA:
                pass
            elif FECHA in fechas_plat:
                # Re-emisión del DOC_CN por modificación (típico de Euskadi): publicada antes
                republicada = True
            else:
                continue
        elif en_otro:
            notas.append("DOC_CN del 24/11 solo en DOUE/BOE, sin fecha en perfil")
        else:
            continue
        if eid in deleted:
            notas.append(f"entry borrado el {deleted[eid]}")
        imp = r.get("importe_sin_iva")
        lotes = r.get("lotes") or []
        importe_ok = imp is not None and imp < LIMITE
        if imp is None:
            notas.append("sin importe en el XML")
        elif imp >= LIMITE and any((l.get("importe_sin_iva") or LIMITE) < LIMITE for l in lotes):
            notas.append("total >= 70k pero algún lote < 70k")
        elif imp >= LIMITE:
            continue
        motivos = tematica(r)
        if not motivos:
            if importe_ok and not notas:
                borde.append(fila(r, motivos))
            continue
        if republicada:
            repub.append(fila(r, motivos, f"primera publicación {min(fechas_plat)}; DOC_CN re-emitido el 24/11"))
            continue
        row = fila(r, motivos, " ; ".join(notas))
        (dud if notas else cand).append(row)
        full[eid] = r
    for lst in (cand, dud, borde, repub):
        lst.sort(key=lambda x: (x["organo"] or "", x["expediente"] or ""))
    write("candidatas.csv", cand)
    write("dudosas.csv", dud)
    write("descartadas_borde.csv", borde)
    write("excluidas_republicadas.csv", repub)
    (P / "candidatas.json").write_text(json.dumps(full, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
