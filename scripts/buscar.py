"""Busca en los textos extraídos de un expediente y muestra fragmentos con [DOC p.N].

Uso:
  python scripts/buscar.py <carpeta_pliegos> <seccion|regex> [ventana] [max]
  seccion: objeto | precio | criterios | baja | plazo | pagina:<DOC>:<n>[-m]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECCIONES = {
    "objeto": r"objeto del contrato|objecte del contracte|objeto del pliego|objecte|kontratuaren xedea|alcance|abast",
    "precio": r"presupuesto base|pressupost base|valor estimado|valor estimat|duraci[oó]n|durada|plazo de ejecuci[oó]n|termini d.execuci[oó]|pr[oò]rrog|forma de pago|abono|pagament|facturaci",
    "criterios": r"criterios de adjudicaci[oó]n|criteris d.adjudicaci[oó]|ponderaci[oó]n|puntuaci[oó]n m[aá]xima|f[oó]rmula|puntos|punts",
    "baja": r"anormalmente baj|anormalment baix|desproporcionad|temerari|valores anormales|valors anormals|baja anormal",
    "plazo": r"plazo de presentaci[oó]n|termini de presentaci[oó]|fecha l[ií]mite|data l[ií]mit|presentaci[oó]n de (las )?ofertas|presentaci[oó] d.ofertes|licitaci[oó]n electr[oó]nica|herramienta de preparaci",
}


def load(folder):
    docs = {}
    for f in sorted(folder.glob("*.pages.json")):
        docs[f.name.replace(".pages.json", "")] = json.loads(f.read_text(encoding="utf-8"))
    return docs


def main():
    folder = ROOT / "pliegos" / sys.argv[1]
    q = sys.argv[2]
    win = int(sys.argv[3]) if len(sys.argv) > 3 else 350
    mx = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    docs = load(folder)
    if q.startswith("pagina:"):
        _, doc, rng = q.split(":")
        a, _, b = rng.partition("-")
        for n in range(int(a), int(b or a) + 1):
            print(f"\n===== [{doc} p.{n}] =====\n{docs[doc][n - 1]}")
        return
    rx = re.compile(SECCIONES.get(q, q), re.I)
    hits = 0
    for name, pages in docs.items():
        for i, txt in enumerate(pages, 1):
            last = -10**9
            for m in rx.finditer(txt):
                if m.start() - last < win:
                    continue
                last = m.start()
                s = max(0, m.start() - win // 3)
                frag = re.sub(r"\s+", " ", txt[s:m.start() + win])
                print(f"[{name} p.{i}] …{frag}…")
                hits += 1
                if hits >= mx:
                    return


if __name__ == "__main__":
    main()
