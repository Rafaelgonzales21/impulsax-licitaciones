"""Descarga PCAP/PPT/anexos de las candidatas y extrae su texto página a página.

pliegos/<expediente>/<tipo>_<n>.<ext>      fichero original
pliegos/<expediente>/<tipo>_<n>.pages.json lista de textos por página (pág. 1 = índice 0)
pliegos/<expediente>/indice.json          qué se bajó, de dónde y qué falló
"""
import json
import re
import sys
import time
from pathlib import Path

import pdfplumber
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pliegos"
UA = {"User-Agent": "Mozilla/5.0 (licitaciones-research)"}


def safe(s):
    return re.sub(r"[^\w.-]+", "_", s or "sin_expediente")[:80]


def ext_of(data, ctype):
    if data[:4] == b"%PDF":
        return "pdf"
    if data[:2] == b"PK":
        return "zip_or_office"
    if b"<html" in data[:2000].lower():
        return "html"
    return (ctype or "bin").split("/")[-1].split(";")[0]


def pdf_pages(path):
    pages = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            pages.append(p.extract_text() or "")
    return pages


def main(only=None):
    entries = json.loads((ROOT / "data/parsed/entries.json").read_text(encoding="utf-8"))
    rev = json.loads((ROOT / "data/parsed/revision_manual.json").read_text(encoding="utf-8"))
    keep = {k for k, v in rev.items() if not k.startswith("_") and v["decision"] != "excluir"}
    cands = {eid: r for eid, r in entries.items() if eid.rsplit("/", 1)[-1] in keep}
    print(f"{len(cands)} expedientes")
    for eid, r in cands.items():
        if only and r.get("expediente") not in only:
            continue
        d = OUT / safe(r.get("expediente"))
        d.mkdir(parents=True, exist_ok=True)
        idx = {"entry_id": eid, "expediente": r.get("expediente"), "docs": []}
        groups = [("PCAP", r.get("pcap") or []), ("PPT", r.get("ppt") or []), ("OTRO", r.get("otros_docs") or [])]
        for tipo, lst in groups:
            for i, doc in enumerate(lst, 1):
                item = {"tipo": tipo, "nombre": doc.get("id"), "uri": doc.get("uri")}
                if not doc.get("uri"):
                    item["error"] = "sin URI en el XML"
                    idx["docs"].append(item)
                    continue
                try:
                    resp = requests.get(doc["uri"], headers=UA, timeout=90)
                    resp.raise_for_status()
                    ext = ext_of(resp.content, resp.headers.get("content-type"))
                    f = d / f"{tipo}_{i}.{ext}"
                    f.write_bytes(resp.content)
                    item["fichero"] = f.name
                    if ext == "pdf":
                        pages = pdf_pages(f)
                        (d / f"{tipo}_{i}.pages.json").write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
                        item["paginas"] = len(pages)
                        item["chars"] = sum(len(p) for p in pages)
                except Exception as ex:  # noqa: BLE001
                    item["error"] = repr(ex)[:300]
                idx["docs"].append(item)
                time.sleep(0.5)
        (d / "indice.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
        print(r.get("expediente"), [(x["tipo"], x.get("paginas"), x.get("error", "")[:60]) for x in idx["docs"]])


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
