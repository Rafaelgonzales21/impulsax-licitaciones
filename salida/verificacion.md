# Verificación independiente: licitaciones PLACSP del 24/11/2026

Auditoría hecha el 30/11/2026 sobre `data/parsed/extraccion/*.json`, contrastando con los pliegos (`pliegos/<exp>/`), el XML de PLACSP (`data/parsed/entries.json`) y los feeds en vivo (`data/raw/verificacion/`).

## Resumen

- **Licitaciones auditadas:** 13 (las de `revision_manual.json` con `decision = incluir`). `962_2026.json` no está incluida y no se ha auditado.
- **Comprobaciones:** 91 (13 × [IVA, baremo, cierre, rectificaciones + 3 datos al azar]).
  - **OK:** 83
  - **CORREGIDO:** 4 (2026/CO_SSUM/0046 IVA; 26/ANT/59252 con_iva; 8004330008-2026-0011604 baja temeraria; PcPG/2026/829652 baja temeraria)
  - **AVISO:** 4 (errata en el pliego de Burgos; segundos en la hora de 2611MS04; redondeo de 0,01 € en el desglose de Reus; "tres meses"/"tres años" en Antequera)
- **Rectificaciones de plazo:** **ninguna.**
  - Ningún `anuncio` es de un tipo distinto de DOC_CN/DOC_CD.
  - En los feeds en vivo no hay ninguna versión más nueva de los 13 entry_id. Se descargaron 7 páginas de perfiles, que llegan hasta 2026-11-27T19:18, y 1 de agregadas, que llega hasta 2026-11-27T17:11. Los ZIP mensuales ya cubren hasta el 29/11 20:01 (perfiles) y el 30/11 02:00 (agregadas), así que no queda ningún hueco.
  - En `indice.json` y `otros_docs` no hay documentos de corrección. El único con nombre que lo parece ("0 Autorizacion Admon Reajuste Anualidades.pdf", de Sevilla) es un modelo de declaración y no cambia nada.
  - Ninguno de los 13 aparece en `deleted.json`.

**Método:**
- **IVA:** sin IVA × 1,21, redondeado a céntimos y comparado con la extracción, con el XML y con el pliego.
- **Baremo:** suma de los criterios de primer nivel, comprobación de los subcriterios contra su padre y cotejo con el pliego.
- **Cierre:** `cierre.fecha_hora` comparado con `fin_plazo_fecha`/`fin_plazo_hora`.
- **Datos al azar:** `random.seed(20261124)`, recorriendo las fichas en orden alfabético de fichero. Para cada una se toman con `random.sample(candidatos, 3)` 3 campos cuya fuente cita página. Los candidatos, en este orden: objeto, precio.\*, criterios[i], formula_precio, baja_temeraria y cierre.lugar.

---

## 006_26001719: Institut de Cultura de Barcelona

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 57.953,80 × 1,21 = 70.124,10 €. Coincide con la extracción y con el PCAP p.1 y p.4 (cl. 2.1.1: IVA 12.170,30 €). El XML no trae importe con IVA. |
| Baremo = 100 | OK | B1 15 + B2 15 + B3 15 + C1 25 + C2 10 + C3 10 + C4 10 = 100. Cuadra con el PCAP p.17 (B 45 + C 55) y p.23 (cl. 10.5: 100). No hay subcriterios en formato indentado. |
| Cierre | OK | Extracción 28/12/2026 12:00 = XML 2026-12-28 12:00:00. |
| Rectificaciones | OK | Anuncios: DOC_CN (perfil y DOUE). No hay versión posterior en los feeds en vivo ni documentos de corrección. |
| Azar 1: precio.prorrogas | OK | PCAP p.7 (cl. 3.1-3.3): hasta 3 años; obligatoria con aviso de 2 meses; prórroga excepcional de hasta 9 meses. El pliego cita el art. 29.2 para la obligatoriedad y no cita el 29.4 (la extracción pone "art. 29.4", que es el artículo correcto de la LCSP para los 9 meses). |
| Azar 2: objeto | OK | PCAP p.1 (carátula), p.3 (cl. 1.1.1) y p.4 (cl. 2.1.2: precios unitarios 66,44 €/h y 27,18 €/h). |
| Azar 3: baja_temeraria | OK | PCAP p.23 (cl. 10.6: 10 % por debajo de la media; con un único licitador, más del 20 % sobre el presupuesto neto; cl. 10.7: art. 149.4). |

## 2026-065: Gerencia Calvià 2000

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 60.450,00 × 1,21 = 73.144,50 €. Coincide con el XML (73.144,5) y con el PCAP p.2 (IVA 12.694,50 €). |
| Baremo = 100 | OK | 80 + 20 = 100. Subcriterios 4 + 5 + 3 + 5 + 3 = 20, igual que el padre. PCAP p.12-14 (ap. 2.1-2.5, "Hasta N puntos"). |
| Cierre | OK | 09/12/2026 23:59 = XML. |
| Rectificaciones | OK | DOC_CD y DOC_CN del 24/11. Nada posterior en los feeds. Los otros documentos son la declaración responsable y el modelo de oferta. |
| Azar 1: precio.duracion | OK | PCAP p.3 (ap. D): "3 años desde la formalización del contrato". |
| Azar 2: formula_precio | OK | PCAP p.12 (B.1): (OfM / OfP) × PUN, con hasta 80 puntos. |
| Azar 3: criterios[0] | OK | PCAP p.12: valoración económica 80 %; OfM = oferta menor válida; OfP = oferta del licitante. |

## 2026000129/SERV/HAC: Ayuntamiento de Burgos (Modernización Administrativa)

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | AVISO | 25.200 × 1,21 = 30.492,00 €. Coincide con el XML y con la tabla del PCAP p.4 (ap. 3.A). Por lotes: 11.925 × 1,21 = 14.429,25 € y 13.275 × 1,21 = 16.062,75 €, también correctos. **Errata del pliego:** el texto de p.4 dice "30.942,00 Euros"; la extracción ya lo recoge y no se corrige. |
| Baremo = 100 | OK | Criterio único: precio, 100 puntos (PCAP p.8, ap. 11). |
| Cierre | OK | 10/12/2026 23:59 = XML. |
| Rectificaciones | OK | El entry tiene `updated` del 25/11/2026 12:40, pero en el ZIP solo hay esa versión. Sus anuncios son solo DOC_CD y DOC_CN, el plazo es el mismo y no hay versión posterior en los feeds en vivo. |
| Azar 1: precio.con_iva | OK | PCAP p.4 (ap. 3.A): tabla 30.492,00 € (IVA 5.292 €), lotes 14.429,25 € y 16.062,75 €, y errata "30.942,00" en el texto. |
| Azar 2: criterios[0] | OK | PCAP p.8 (ap. 11): Pi = Pmax (Ofx/Ofi). Ofx es el mayor % de baja no temeraria y Ofi el % de baja de la oferta; Pmax = 100. |
| Azar 3: precio.forma_pago | OK | PCAP p.15 (ap. 20): abonos mensuales con factura conformada. DIR3 GE0003029, GE0003030 y GE0003042. |

## 2026CONTRA000112: Ayuntamiento de Antequera (Teniente de Alcalde de Contratación)

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 33.600 × 1,21 = 40.656,00 €. Coincide con el XML y con el PCAP p.4-5 (IVA 7.056 €). |
| Baremo = 100 | OK | Criterio único: precio, 100 puntos (PCAP p.11, Pt = (Ofx/Oft) × Pmax). |
| Cierre | OK | 09/12/2026 23:59 = XML. |
| Rectificaciones | OK | DOC_CD y DOC_CN del 24/11. Nada posterior. |
| Azar 1: baja_temeraria | OK | PCAP p.12 (cl. 12): solo respecto al precio, con los parámetros del art. 85 RGLCAP; 5 días hábiles; informe técnico. |
| Azar 2: precio.valor_estimado | OK | PCAP p.5: "El valor estimado del contrato asciende a 33.600 € IVA excluido". |
| Azar 3: precio.sin_iva | AVISO | El dato es correcto: PCAP p.4 (cl. 4) dice 33.600 €, de los que 30.000 € son de licencias y 3.600 € de instalación y soporte. Pero el PCAP dice "tres suscripciones por tres **años**" y el PPT p.3 dice "por tres **meses**", una discrepancia entre documentos. La anualidad del PCAP p.5 (soporte en 2027, 2028 y 2029) apoya los años. |

## 2026/CO_SSUM/0046: Ayuntamiento de Vitoria-Gasteiz (Modernización de la Administración)

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | CORREGIDO | 44.628,09 × 1,21 = 53.999,99 €; el pliego dice 54.000,00 € (IVA 9.371,91 €), PCAP p.6. La diferencia es de 0,01 €, dentro de la tolerancia, porque el pliego fija el total y obtiene el IVA por diferencia. El XML no trae importe con IVA. **Corrección:** la extracción decía que la anualidad 2029 "no se ve... sin verificar", pero el PCAP p.6 la da explícitamente: 2029 = 18.000,00 €, total 54.000,00 €. |
| Baremo = 100 | OK | 75 + 10 + 15 = 100. En el PCAP p.11 (carátula, punto 3) la estructura es "Oferta económica 75" + "Mejoras 25" (2.1 10 + 2.2 15). La extracción pone las mejoras en primer nivel; la suma y los puntos son los mismos. |
| Cierre | OK | 16/12/2026 14:00 = XML. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: cierre.lugar | OK | PCAP p.19 (cl. 9.1): solo electrónica en la Plataforma de contratación de Euskadi, https://www.contratacion.euskadi.eus. |
| Azar 2: baja_temeraria | OK | PCAP p.13 (carátula, punto 5: art. 85 RGLCAP, mismo grupo y 149.4) y p.28 (justificación en 5 días hábiles como máximo). |
| Azar 3: objeto | OK | PPT p.2 (ap. 1-2): 10 licencias perpetuas CA-Plex 7, soporte hasta el 31/12/2029, soporte vigente hasta 12/2026 y aplicaciones en CA Plex 7.2.x. |

## 2611MS04: Corporació Catalana de Mitjans Audiovisuals, SA

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 22.000 × 1,21 = 26.620,00 €. Coincide con el PCAP p.18 (ap. B2). El XML no trae importe con IVA. |
| Baremo = 100 | OK | Precio 100 (PCAP p.20, ap. H). |
| Cierre | AVISO | XML: 2026-12-09 13:00:59; la extracción pone 13:00 y lo explica en observaciones y en fecha_fuente. No se cambia porque 13:00 es la lectura prudente, pero la hora literal del XML es 13:00:59. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: baja_temeraria | OK | PCAP p.21 (ap. H): un 20 % inferior a la media de las ofertas presentadas (art. 149). |
| Azar 2: formula_precio | OK | PCAP p.20 (ap. H): P = N·(Om/Ov), con N = 100. |
| Azar 3: objeto | OK | PPT p.1: 17 RHEL Server Standard en 7 contratos, 1 JBoss EAP de 16 núcleos y mantenimiento hasta el 14/01/2027; renovación por un año. PCAP p.18 (ap. A). |

## 26/ANT/59252: Rectorado de la Universidad de Sevilla

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 21.098 × 1,21 = 25.528,58 €. Coincide con el XML y con el Anexo I del PCAP (OTRO_3) p.1, ap. 06 (IVA 4.430,58 €). |
| Baremo = 100 | OK | Precio 100 + juicio de valor 0 = 100 (Anexo III p.5: "Total 100 puntos"; "no proceden" criterios de juicio de valor). |
| Cierre | OK | 10/12/2026 18:00 = XML. |
| Rectificaciones | OK | DOC_CD y DOC_CN del 24/11. Nada posterior. "0 Autorizacion Admon Reajuste Anualidades.pdf" (OTRO_2) es un modelo de autorización del licitador y no rectifica nada. |
| Azar 1: precio.con_iva | CORREGIDO | Anexo I (OTRO_3) p.1, ap. 08: "2027: 21.098,00 € + 4.031,83 € (IVA no deducible 9%) = 25.129,83 €". La extracción decía "solo el 9 % del IVA es no deducible", que es incorrecto: 4.031,83 € es el 91 % de 4.430,58 €, es decir, solo se deduce el 9 %. Se reescribe citando el literal. |
| Azar 2: baja_temeraria | OK | Anexo III (OTRO_3) p.5: art. 85 del RD 1098/2001. |
| Azar 3: criterios[0] | OK | Anexo III (OTRO_3) p.5: Puntos = Puntuación máxima × Oferta más baja / Oferta licitador; máximo 100. |

## 300/2026/00590: Ayuntamiento de Madrid (Área de Gobierno de Cultura, Turismo y Deporte)

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 28.820,96 × 1,21 = 34.873,36 €. Coincide con el XML y con el PCAP p.37 (IVA 6.052,40 €). Anualidades 2 × 17.436,68 € (p.38). |
| Baremo = 100 | OK | 35 + 20 + 15 + 30 = 100. Cuadra con el PCAP p.40-42: económica hasta 35; cualitativos hasta 65 (2.1 20, 2.2 15, 2.3 30). El pliego titula el 2.1 "Plazo de resolución de incidencias"; la extracción pone "respuesta", pero el pliego valora los tiempos de respuesta. |
| Cierre | OK | 11/12/2026 23:59 = XML. |
| Rectificaciones | OK | DOC_CD y DOC_CN del 24/11. Nada posterior. |
| Azar 1: precio.duracion | OK | PCAP p.39 (Anexo I, ap. 8): 24 meses desde la fecha de la notificación de adjudicación; inicio previsto el 1/12/2026. |
| Azar 2: objeto | OK | PPT p.1 (ap. 1-2.1) y PCAP p.41 (referencia al ap. 3 del PPT sobre asistencia técnica). |
| Azar 3: formula_precio (imagen) | OK | Verificada en imagen (`pliegos/_img/300_2026_00590_PCAP_p41.png`): Y = M × X / K, con M = 35. |

## 310/26: Junta de Gobierno del Ayuntamiento de Santander

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 23.170 × 1,21 = 28.035,70 €. Coincide con el XML, con el Cuadro de características (OTRO_1) p.4 y con el PPT p.5. |
| Baremo = 100 | OK | Precio 75 + experiencia 25 = 100; subcriterios 10 + 10 + 5 = 25. Cuadro (OTRO_1) p.8 (precio hasta 75) y p.9-10 (experiencia hasta 25). |
| Cierre | OK | 10/12/2026 23:59 = XML. |
| Rectificaciones | OK | DOC_CD y DOC_CN del 24/11. Nada posterior. Los otros documentos son el Cuadro y los Anexos. |
| Azar 1: criterios[1] | OK | Cuadro (OTRO_1) p.9-10: experiencia en DocuWare hasta 25 puntos, con tres bloques. |
| Azar 2: precio.prorrogas | OK | Cuadro (OTRO_1) p.5 (ap. 7): 36 meses; "Ampliación de plazo: no procede". |
| Azar 3: criterios[2] | OK | Cuadro (OTRO_1) p.9: más de 5 años 2; más de 10, 5; más de 15, 8; más de 20, 10. |

## 8004330008-2026-0011604: Diputació de Tarragona

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 57.600 × 1,21 = 69.696,00 €. Coincide con el PCAP p.3 (ap. E: IVA 21 %, 12.096 €). El XML no trae importe con IVA. |
| Baremo = 100 | OK | 20 + 10 + 15 + 30 + 15 + 10 = 100. Cuadra con el PCAP p.41-43 (Annex XII: económica hasta 20; mejoras hasta 80, con 2.1 10, 2.2 15, 2.3 30, 2.4 15 y 2.5 10). |
| Cierre | OK | 02/12/2026 14:00 = XML. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: criterios[1] | OK | PCAP p.41 (2.1): 99,01-99,49 % 2 puntos; 99,50-99,74 % 5; ≥ 99,75 % 10; documento del proveedor de nube. |
| Azar 2: precio.sin_iva | OK | PCAP p.3 (ap. E): 57.600,00 €. |
| Azar 3: baja_temeraria | CORREGIDO | PCAP p.43-44 (Annex XII). Con un licitador, el pliego dice que la "puntuació que li correspongui en la resta de criteris ... diferents del preu sigui superior al 80% de la puntuació total". La extracción lo había convertido en "más del 80 % de los puntos no económicos", que cambia el umbral. Se sustituye por el literal. El resto (2 licitadores: +20 %; 3 o más: +10 % sobre la media, con exclusión previa de las puntuaciones por debajo del 90 %) y la cl. 2.2.9 de p.17 (5 días hábiles) son correctos. |

## 914787/26: Àrea Metropolitana de Barcelona

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | 32.793 × 1,21 = 39.679,53 €. Coincide con el PCAP p.6 (cl. 5.4: IVA 6.886,53 €); 3 × 13.226,51 € = 39.679,53 € (cl. 7). El XML no trae importe con IVA. |
| Baremo = 100 | OK | Criterio único: importe total, 100 puntos (PCAP p.7, cl. 10). |
| Cierre | OK | 09/12/2026 14:00 = XML. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: formula_precio (imagen) | OK | Verificada en imagen (`pliegos/_img/914787_26_PCAP_p8.png`): Pot = (Pr − Of)/(Pr − Oe) × 100. |
| Azar 2: precio.duracion | OK | PCAP p.7 (cl. 8: tres años, sin prórroga) y PPT p.2 (ap. 4: 36 meses). |
| Azar 3: precio.con_iva | OK | PCAP p.6 (cl. 5.4 y 7). |

## CONMIX-0310/2026: Ajuntament de Reus

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | AVISO | 28.181,76 × 1,21 = 34.099,93 €. Coincide con el PCAP p.5 (ap. B3). El XML no trae importe con IVA. Por conceptos: 18.798,50 × 1,21 = 22.746,19 €; 3.759,70 × 1,21 = 4.549,24 €; 5.623,56 × 1,21 = 6.804,51 €. La suma de los dos primeros es 27.295,43 €, pero el pliego pone 27.295,42 € (redondeo de 0,01 € del pliego, dentro de la tolerancia; no se corrige). |
| Baremo = 100 | OK | 67 + 13 + 20 = 100 (PCAP p.13, ap. H, "fins a 100 punts"). |
| Cierre | OK | 09/12/2026 23:59 = XML. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: criterios[0] | OK | PCAP p.13 (ap. H): hasta 67 puntos, precio máximo 18.798,50 €; Pi = Pmax × (IMax − Ov)/(IMax − Om), con dos decimales. |
| Azar 2: criterios[1] | OK | PCAP p.13 (ap. H): hasta 13 puntos, precio máximo 3.759,70 €, la misma fórmula. |
| Azar 3: precio.prorrogas | OK | PCAP p.5 (ap. B2): el VEC solo suma la duración inicial y las modificaciones. Lo confirma p.9 (ap. D), que fija la duración sin prever prórroga (la cl. 4 de p.21 remite al ap. D). |

## PcPG/2026/829652: AMTEGA (Xunta de Galicia)

| Comprobación | Resultado | Detalle |
|---|---|---|
| IVA | OK | PCAP (FAC829652_1) p.2: sin IVA 24.000 €, IVA 5.040 €; p.3: 29.040 €. 24.000 × 1,21 = 29.040,00 €. El XML pone 29.040 en "sin IVA", que en realidad es el importe con IVA (ya documentado). Anualidades 3 × 9.680 € (p.4). |
| Baremo = 100 | OK | Criterio único: precio, de 0 a 100 puntos (PCAP p.6, ap. 8.1.2). |
| Cierre | OK | 11/12/2026 14:00 = XML. El PCAP p.7 (ap. 13.1) fija las 14:00. |
| Rectificaciones | OK | Solo DOC_CN. Nada posterior. |
| Azar 1: precio.valor_estimado | OK | PCAP p.3 (ap. 2.4): 24.000,00 €; prórroga no; modificación no. |
| Azar 2: precio.duracion | OK | PCAP p.7 (ap. 16.1): 3 años desde la activación (acta de recepción); 01/05/2027 o 48 h. p.1: "Ordinaria, anticipada de gasto". |
| Azar 3: baja_temeraria | CORREGIDO | PCAP p.8 (ap. 19.1): "En caso de que existan 5 o menos propuestas admitidas: Br = Bm". La extracción decía vagamente "con pocas ofertas"; se concreta el umbral. El resto (Bi ≥ Br + 10 puntos porcentuales; intervalo Bm ± σ si hay más de 5) y la p.32 (cl. 7.3, art. 149.4) son correctos. |

---

## Correcciones aplicadas

| # | Fichero JSON | Campo | Valor anterior | Valor nuevo | Fuente |
|---|---|---|---|---|---|
| 1 | `data/parsed/extraccion/2026_CO_SSUM_0046.json` | `precio.con_iva` | "... 2029: no se ve en el fragmento extraído (por diferencia serían 18.000 €; sin verificar)" | "... 2029 18.000 € (total 54.000 €)" | PCAP p.6 (anualidades IVA incluido) |
| 2 | `data/parsed/extraccion/26_ANT_59252.json` | `precio.con_iva` | "... Para la anualidad 2027 se reserva 25.129,83 € porque solo el 9 % del IVA es no deducible" | "... Para la anualidad 2027 se reservan 25.129,83 € = 21.098,00 € + 4.031,83 € de IVA no deducible (el pliego lo rotula "IVA no deducible 9%", pero 4.031,83 € es el 91 % del IVA: solo se deduce el 9 %)" | Anexos PCAP (OTRO_3) p.1, ap. 08 |
| 3 | `data/parsed/extraccion/8004330008-2026-0011604.json` | `baja_temeraria.texto` | "Con 1 licitador: anormal si oferta un 25 % por debajo del presupuesto y saca más del 80 % de los puntos no económicos." | "Con 1 licitador: anormal si cumple a la vez que su oferta económica es un 25 % más baja que el presupuesto de licitación y que su puntuación en los criterios distintos del precio es superior al 80 % de la puntuación total (literal del pliego)." | PCAP p.43-44 (Annex XII) |
| 4 | `data/parsed/extraccion/PcPG_2026_829652.json` | `baja_temeraria.texto` | "... con pocas ofertas no se aplica la desviación típica." | "... con 5 o menos ofertas admitidas Br = Bm (no se aplica la desviación típica)." | PCAP (FAC829652_1) p.8, ap. 19.1 |

Después de corregir se ejecutó `python -X utf8 scripts/generar_salida.py`, que regeneró las 13 fichas y `salida/licitaciones_2026-11-24.xlsx`.

**Material de verificación:**
- Feeds en vivo: `data/raw/verificacion/perfiles_000..006.atom` y `agregadas_000.atom`.
- Imágenes de las fórmulas: `pliegos/_img/300_2026_00590_PCAP_p41.png` y `pliegos/_img/914787_26_PCAP_p8.png` (además de `300_2026_00590_PCAP_p40.png`).
