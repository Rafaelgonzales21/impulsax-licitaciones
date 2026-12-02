# Licitaciones TIC · 24/11/2026

Extracción y análisis de las licitaciones públicas publicadas en España el **24 de noviembre de 2026** sobre **desarrollo web, software e inteligencia artificial**, con un importe **inferior a 70.000 € sin IVA**.

Para cada licitación se obtienen sus datos básicos (expediente, órgano de contratación, título y enlace) y cuatro bloques sacados directamente de los pliegos (PCAP y PPT):

| Bloque | Contenido |
|---|---|
| **Qué piden** | Objeto y trabajos, en 3-4 líneas |
| **Cuánto pagan** | Importe sin y con IVA, valor estimado, duración, prórrogas y forma de pago |
| **Baremo** | Tabla `criterio \| puntos \| cómo se calcula`, con la fórmula del precio y el criterio de baja temeraria |
| **Cierre** | Fecha y hora exacta de fin de presentación, y dónde se presenta |

Cada dato extraído cita el **documento y la página** del pliego de donde sale. Si un dato no aparece en el pliego, se indica como `No consta`: nunca se rellena por suposición.

---

## Resultado

| | Nº |
|---|---|
| Licitaciones en la lista principal | **13** |
| Dudosas (en lista aparte, con el motivo) | 3 |
| Excluidas en la revisión manual de temática | 9 |
| Excluidas por ser republicaciones de días anteriores | 8 |

Además, una **auditoría independiente** hizo 91 comprobaciones sobre las 13 fichas: 83 correctas, 4 corregidas y 4 avisos. El detalle está en `salida/verificacion.md`.

Entregables en `salida/`:

- `resultado.html`: informe que se abre directamente en el navegador. Arriba van los criterios aplicados, después la tabla resumen y por último una ficha por licitación.
- `licitaciones_2026-11-24.xlsx`: Excel con las hojas Licitaciones, Dudosas, Excluidas (revisión), Excluidas (republicadas) y Metodología.
- `verificacion.md`: informe de la auditoría independiente.

---

## Fuente de datos

Se usan los **datos abiertos de la Plataforma de Contratación del Sector Público (PLACSP)**, que publica el Ministerio de Hacienda en formato ATOM (CODICE). Hay dos feeds:

1. **Perfiles del contratante alojados en PLACSP**: `licitacionesPerfilesContratanteCompleto3`
2. **Plataformas agregadas** (autonómicas: Cataluña, Euskadi, Galicia, Madrid…): `PlataformasAgregadasSinMenores`

Se usaron los ZIP mensuales de **noviembre de 2026** de ambos feeds. Los contratos menores no entran.

- Perfiles: <https://www.hacienda.gob.es/es-ES/GobiernoAbierto/Datos%20Abiertos/Paginas/LicitacionesContratante.aspx>
- Agregadas: <https://www.hacienda.gob.es/es-ES/GobiernoAbierto/Datos%20Abiertos/Paginas/LicitacionesAgregacion.aspx>

---

## Criterios aplicados

| Criterio | Decisión |
|---|---|
| **Fecha de publicación** | La **primera** publicación del anuncio de licitación (`DOC_CN`) en el perfil del contratante debe ser el 24/11/2026. No se usa el `<updated>` del entry, porque cambia con cualquier modificación. |
| **Republicaciones** | Algunos perfiles (sobre todo en el País Vasco) vuelven a emitir el `DOC_CN` cada vez que modifican el anuncio. Esos expedientes se publicaron antes del 24 y se excluyen, aunque quedan listados aparte. |
| **Importe** | Presupuesto base de licitación **sin IVA** < 70.000 €. También se guardan el importe con IVA y el valor estimado. |
| **Lotes** | Si el total supera los 70.000 € aunque algún lote no llegue, la licitación va a *Dudosas*, indicando qué lote encajaría y su importe. |
| **Temática** | CPV `72xxxxxx` (servicios TI), `48xxxxxx` (software) y `72413000` (web), o palabras clave en el título. Después, revisión manual con el PPT para quitar falsos positivos (hardware, telecomunicaciones, "licencias" que no son de software…). |
| **Casos límite** | Se repasaron a mano las 337 licitaciones que cumplían fecha e importe pero no temática. Se rescató una (pasó a *Dudosas*). |
| **Datos de los pliegos** | Cada dato cita documento y página. Las fórmulas que en el PDF eran una imagen se comprobaron visualmente. |

---

## Cómo funciona

```
 Datos abiertos PLACSP (ZIP ATOM)
            │
            ▼
 parse_feeds.py   → entries.json (última versión de cada entry + todas sus fechas DOC_CN)
            │
            ▼
 filtrar.py       → candidatas / dudosas / casos límite / republicadas
            │
            ▼
 Revisión manual  → revision_manual.json (decisión y motivo de cada una)
            │
            ▼
 descargar_pliegos.py → PCAP, PPT y anexos + texto extraído por página
            │
            ▼
 buscar.py        → fragmentos citables [DOC p.N] para rellenar cada ficha
            │
            ▼
 Extracción       → data/parsed/extraccion/<expediente>.json
            │
            ▼
 Auditoría independiente → salida/verificacion.md
            │
            ▼
 generar_salida.py / generar_html.py → fichas, Excel y HTML
```

### Scripts

| Script | Qué hace |
|---|---|
| `scripts/parse_feeds.py` | Lee los ZIP/ATOM de los dos feeds y guarda la última versión de cada entry, junto con todas sus fechas de publicación y los entries borrados. |
| `scripts/filtrar.py` | Aplica fecha, importe y temática, y separa candidatas, dudosas, casos límite y republicadas. |
| `scripts/descargar_pliegos.py` | Descarga el PCAP, el PPT y los anexos de las licitaciones seleccionadas y extrae su texto página a página. |
| `scripts/buscar.py` | Busca en los textos de un expediente y devuelve fragmentos con `[DOC p.N]` para citar. |
| `scripts/generar_salida.py` | Genera las fichas en Markdown y el Excel. |
| `scripts/generar_html.py` | Genera `salida/resultado.html`, un archivo autocontenido sin dependencias. |

### Uso

```bash
# 1. Parsear los feeds descargados
python scripts/parse_feeds.py data/raw/perfiles_202611.zip data/raw/agregadas_202611.zip

# 2. Filtrar
python scripts/filtrar.py

# 3. Descargar pliegos y extraer texto
python scripts/descargar_pliegos.py

# 4. Buscar fragmentos en los pliegos de un expediente
python scripts/buscar.py pliegos/<expediente> <objeto|precio|criterios|baja|plazo>

# 5. Generar los entregables
python scripts/generar_salida.py
python scripts/generar_html.py
```

---

## Estructura del proyecto

```
.
├── data/
│   ├── raw/                 # ZIP/ATOM descargados de PLACSP (no se suben a git)
│   └── parsed/
│       ├── entries.json
│       ├── revision_manual.json
│       └── extraccion/      # Un JSON por licitación, con fuentes
├── pliegos/                 # PCAP, PPT y anexos por expediente (no se suben a git)
│   └── _img/                # Capturas de fórmulas comprobadas visualmente
├── fichas/                  # Una ficha .md por licitación
├── salida/
│   ├── resultado.html
│   ├── licitaciones_2026-11-24.xlsx
│   └── verificacion.md
├── scripts/
└── README.md
```

---

## Avisos y limitaciones

- **Galicia (contratosdegalicia.gal):** los pliegos están protegidos con reCAPTCHA, así que se descargaron **a mano**. Además, en esa plataforma el campo "sin IVA" del XML trae en realidad el importe **con IVA**. Se comprobó que ese día esto no deja fuera ninguna licitación.
- **Burgos:** la fórmula del precio, tal como aparece en el PCAP (p. 8), es `Pi = Pmax (Ofx/Ofi)`, que da más puntos a quien menos baja. Se comprobó en imagen y se deja **literal y señalada** como posible errata del pliego.
- **Antequera:** el PCAP habla de suscripciones por "tres años" y el PPT por "tres meses". Queda señalado en la ficha.
- **Alcance de "software":** se incluyen suministros y renovaciones de licencias de software, además de servicios de desarrollo. Una lista de referencia que lo interprete de otra forma puede dar diferencias, pero el criterio queda documentado.
- Los resultados corresponden a los datos publicados hasta el 30/11/2026.

---

## Herramientas

- **Claude Code** (agente de IA en la terminal) para el desarrollo, la revisión y la auditoría con un subagente independiente.
- **Python** para la descarga, el parseo del ATOM/CODICE, el filtrado, la extracción de texto de los PDF y la generación del Excel y el HTML.
- **Datos abiertos de PLACSP** (Ministerio de Hacienda) como fuente.
