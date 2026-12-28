# Bitácora de búsqueda y verificación (Bloque 1)

**Proyecto:** Mecanismo híbrido selectivo de protección frente a interceptación y rendimiento de MQTT en internet de las cosas.
**Semanas 3 y 4 (búsqueda original):** 2026-09-14 a 2026-09-27.
**Actualización del entregable:** 2026-12-27; nuevo cotejo de PDF y consultas en navegador: 2026-12-28. Las fechas y recuentos históricos proceden de la bitácora previa y no se recalcularon en esta revisión.

## Bases y ecuaciones

| Base | Fecha | Ecuación de búsqueda | Criterios | Resultado |
|---|---|---|---|---|
| Scopus | 2026-09-15 | `TITLE-ABS-KEY("MQTT" AND ("encryption" OR "TLS" OR "security") AND ("performance" OR "latency" OR "overhead"))` | Artículos arbitrados, 2020–2026, acceso al texto completo | 41 registros, 11 retenidos en matriz |
| IEEE Xplore | 2026-09-18 | `("MQTT" AND ("symmetric" OR "hybrid" OR "authenticated encryption"))` | Artículos de revista o congreso arbitrado | 18 registros, 3 retenidos (id 13, 25, 26) |
| ScienceDirect / MDPI / PMC / JTIT | 2026-09-21 | `MQTT AND (topic OR payload) AND (privacy OR DLST OR "end-to-end")` | Revisión por pares, PDF local verificable | 24 registros, 5 retenidos (id 6, 7, 10, 12, 14) |
| JTIT / Radioengineering | 2026-09-24 | `MQTT AND ("AES" OR "MitM" OR "many-to-many")` | Revisión por pares | 7 registros, 3 retenidos (id 9, 23, 38) |

**Criterios de inclusión:** revisadas por pares u organismos oficiales, con autor y año, título, DOI o URL, y relación explícita con OE1–OE3.
**Criterios de exclusión:** sin texto completo accesible, duplicados, revisiones sin evidencia medible o fuera del ámbito MQTT/IoT.
**Corpus retenido:** 11 fuentes arbitradas en `B1_matriz_antecedentes.csv`; todas con PDF local en el proyecto de tesis V7.

## Cotejo de los 11 PDFs del corpus (2026-12-27)

Los 11 IDs de `B1_matriz_antecedentes.csv` se localizaron sin faltantes en `2DA UNIDAD\PDFs_referencias\` y se verificaron las páginas/tablas citadas: id 6 `Chien_2025_ModelosEndToEnd_Broker.pdf` (pp. 13–15, tabla 6), id 7 `DeRango_2025_DLST_MQTT_Topicos.pdf` (p. 12, tabla 8), id 9 `Gajewski_2026_CifradoAES_ESP32_IDS.pdf` (pp. 4–5, tabla 3), id 10 `Gentile_2024_DesempenoSeguridadMedicion.pdf` (pp. 8, 15), id 12 `Has_2024_CompresionSeguridadAgriIoT.pdf` (pp. 3, 10), id 13 `Hintaw_2023_RSSCifradoSimetricoMQTT.pdf` (pp. 6, 20), id 14 `Hue_2021_PrivacyEnhancedMQTT.pdf` (p. 1, resumen; el encabezado del PDF acredita `Electronics 2022, 11, 70`, por lo que la cita Hue et al. (2022) es correcta pese al prefijo del nombre de archivo), id 23 `Karmous_2024_CifradoHibridoE2E_MitM.pdf` (pp. 1, 9), id 25 `Laghari_2024_EcosistemaMQTT_Vulnerabilidades.pdf` (pp. 7, 11), id 26 `Liu_2024_EsquemaSeguridadSM4_MQTT.pdf` (pp. 1, 7) e id 38 `VanGlabbeek_2022_FrameworkSeguridadPubSub.pdf` (pp. 1–3).

## Verificación en vivo del 2026-12-28

Chromium 152.0.7977.8, de `2026-12-28T00:05:06-05:00` a `2026-12-28T00:05:29-05:00`. `B1_verificacion.png` reúne los artículos 9, 10 y 12 con HTTP 200. El registro `fuentes/verificacion.csv` incluye además a Chien y las dos consultas de B8. Se cotejaron de nuevo títulos, DOI y pasajes señalados de los 11 PDF locales. Las respuestas HTTP acreditan acceso; los pasajes sustentan las afirmaciones.

| Fuente | DOI / URL consultada | Destino | HTTP | Respaldo |
|---|---|---|---|---|
| Chien et al. (2025), adicional | `https://pmc.ncbi.nlm.nih.gov/articles/PMC12431472/` | mismo | 203 | Respuesta no autoritativa; tabla 6 del PDF p. 15, latencia de publicación a recepción |
| Gajewski y Sałabun (2026) | `https://doi.org/10.26636/jtit.2026.2.2545` | `https://www.jtit.pl/jtit/article/view/2545` | 200 | Título y tabla 3 cotejados con PDF local pp. 4–5 |
| Gentile et al. (2024) | `https://pmc.ncbi.nlm.nih.gov/articles/PMC11086354/` | mismo | 200 | Título y resultados cotejados con PDF local pp. 8, 15 |
| Has et al. (2024) | `https://pmc.ncbi.nlm.nih.gov/articles/PMC11174974/` | mismo | 200 | Compresión y calidad de servicio, PDF pp. 3 y 10 |
| JTIT (instrucciones a autores, Bloque 8) | `https://www.jtit.pl/jtit/about/submissions` | mismo | 200 | «Submissions \| Journal of Telecommunications and Information Technology», `fuentes/revista.png` |
| JTIT (alcance, indexación y acceso abierto, Bloque 8) | `https://www.jtit.pl/jtit/about` | mismo | 200 | «About the Journal \| Journal of Telecommunications and Information Technology», `fuentes/revista_about.png` |

**Incidencia histórica (27 de diciembre):** la verificación de Wilkinson et al. (2016) recibió HTTP 503 en el navegador y se sustituyó por Gentile et al. (2024). En B2 se cita la referencia FAIR de Wilkinson por su DOI, con consulta HTTP independiente sin captura. No se cuenta dentro de las tres verificaciones de B1.
**Capturas previas retenidas en el repositorio:** `fuentes/previo_PMC12.png` (Has et al., 2024, 2026-12-21), `fuentes/previo_instrucciones.png` y `fuentes/previo_alcance.png` (JTIT, 2026-12-21).
