"""Parsea los ATOM de PLACSP (perfiles + plataformas agregadas) a JSON.

Uso: python scripts/parse_feeds.py data/raw/perfiles_202611.zip data/raw/agregadas_202611.zip [extra.atom ...]

Salida: data/parsed/entries.json  -> {entry_id: {...ultima version..., "doc_cn_dates": [...todas las vistas...]}}
        data/parsed/deleted.json  -> {entry_id: fecha_borrado}
"""
import json
import sys
import zipfile
from pathlib import Path

from lxml import etree

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cacx": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
    "cbcx": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2",
    "at": "http://purl.org/atompub/tombstones/1.0",
}
ROOT = Path(__file__).resolve().parent.parent


def t(el, path):
    r = el.find(path, NS)
    return r.text.strip() if r is not None and r.text else None


def num(el, path):
    v = t(el, path)
    try:
        return float(v) if v is not None else None
    except ValueError:
        return None


def docs(cfs, tag):
    out = []
    for d in cfs.findall(f"cac:{tag}", NS):
        out.append({
            "id": t(d, "cbc:ID"),
            "uri": t(d, "cac:Attachment/cac:ExternalReference/cbc:URI"),
            "hash": t(d, "cac:Attachment/cac:ExternalReference/cbc:DocumentHash"),
        })
    return out


def parse_entry(e, feed):
    cfs = e.find("cacx:ContractFolderStatus", NS)
    link = e.find("a:link", NS)
    rec = {
        "entry_id": t(e, "a:id"),
        "feed": feed,
        "updated": t(e, "a:updated"),
        "title": t(e, "a:title"),
        "link": link.get("href") if link is not None else None,
    }
    if cfs is None:
        return rec
    pp = cfs.find("cac:ProcurementProject", NS)
    party = cfs.find("cacx:LocatedContractingParty/cac:Party", NS)
    rec.update({
        "expediente": t(cfs, "cbc:ContractFolderID"),
        "estado": t(cfs, "cbcx:ContractFolderStatusCode"),
        "organo": t(party, "cac:PartyName/cbc:Name") if party is not None else None,
        "nif_organo": t(party, "cac:PartyIdentification/cbc:ID[@schemeName='NIF']") if party is not None else None,
        "tipo_contrato": t(pp, "cbc:TypeCode") if pp is not None else None,
        "objeto": t(pp, "cbc:Name") if pp is not None else None,
        "importe_sin_iva": num(pp, "cac:BudgetAmount/cbc:TaxExclusiveAmount") if pp is not None else None,
        "importe_con_iva": num(pp, "cac:BudgetAmount/cbc:TotalAmount") if pp is not None else None,
        "valor_estimado": num(pp, "cac:BudgetAmount/cbc:EstimatedOverallContractAmount") if pp is not None else None,
        "cpvs": [c.text.strip() for c in pp.findall("cac:RequiredCommodityClassification/cbc:ItemClassificationCode", NS)] if pp is not None else [],
        "procedimiento": t(cfs, "cac:TenderingProcess/cbc:ProcedureCode"),
        "fin_plazo_fecha": t(cfs, "cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndDate"),
        "fin_plazo_hora": t(cfs, "cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndTime"),
        "pcap": docs(cfs, "LegalDocumentReference"),
        "ppt": docs(cfs, "TechnicalDocumentReference"),
        "otros_docs": docs(cfs, "AdditionalDocumentReference"),
    })
    lots = []
    for lot in cfs.findall("cac:ProcurementProjectLot", NS):
        lpp = lot.find("cac:ProcurementProject", NS)
        lots.append({
            "id": t(lot, "cbc:ID"),
            "nombre": t(lpp, "cbc:Name") if lpp is not None else None,
            "importe_sin_iva": num(lpp, "cac:BudgetAmount/cbc:TaxExclusiveAmount") if lpp is not None else None,
            "importe_con_iva": num(lpp, "cac:BudgetAmount/cbc:TotalAmount") if lpp is not None else None,
            "cpvs": [c.text.strip() for c in lpp.findall("cac:RequiredCommodityClassification/cbc:ItemClassificationCode", NS)] if lpp is not None else [],
        })
    rec["lotes"] = lots
    notices = []
    for vn in cfs.findall("cacx:ValidNoticeInfo", NS):
        code = t(vn, "cbcx:NoticeTypeCode")
        for st in vn.findall("cacx:AdditionalPublicationStatus", NS):
            media = t(st, "cbcx:PublicationMediaName")
            for ref in st.findall("cacx:AdditionalPublicationDocumentReference", NS):
                notices.append({"tipo": code, "medio": media, "fecha": t(ref, "cbc:IssueDate")})
    rec["anuncios"] = notices
    return rec


def iter_sources(paths):
    for p in paths:
        p = Path(p)
        feed = "agregadas" if "agregad" in p.name.lower() else "perfiles"
        if p.suffix == ".zip":
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.endswith(".atom"):
                        yield feed, n, z.read(n)
        else:
            yield feed, p.name, p.read_bytes()


def main(paths):
    entries, deleted, versions = {}, {}, {}
    nfiles = 0
    for feed, name, data in iter_sources(paths):
        nfiles += 1
        root = etree.fromstring(data, parser=etree.XMLParser(huge_tree=True, recover=True))
        for e in root.findall("a:entry", NS):
            r = parse_entry(e, feed)
            eid = r["entry_id"]
            versions[eid] = versions.get(eid, 0) + 1
            prev = entries.get(eid)
            dates = set(prev["doc_cn_dates"]) if prev else set()
            dates |= {f'{n["medio"]}|{n["fecha"]}' for n in r.get("anuncios", []) if n["tipo"] == "DOC_CN" and n["fecha"]}
            if prev is None or (r["updated"] or "") >= (prev["updated"] or ""):
                entries[eid] = r
            entries[eid]["doc_cn_dates"] = sorted(dates)
        for d in root.findall("at:deleted-entry", NS):
            deleted[d.get("ref")] = d.get("when")
    for eid, n in versions.items():
        entries[eid]["n_versiones"] = n
    out = ROOT / "data" / "parsed"
    out.mkdir(parents=True, exist_ok=True)
    (out / "entries.json").write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    (out / "deleted.json").write_text(json.dumps(deleted, ensure_ascii=False), encoding="utf-8")
    print(f"ficheros={nfiles} entries={len(entries)} borrados={len(deleted)}")


if __name__ == "__main__":
    main(sys.argv[1:])
