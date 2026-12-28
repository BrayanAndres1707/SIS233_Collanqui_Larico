# Ficha de metadatos FAIR mínimos (Bloque 2)

Basada en Wilkinson et al. (2016), *The FAIR Guiding Principles for scientific data management and stewardship*, *Scientific Data*, 3, 160018. https://doi.org/10.1038/sdata.2016.18 (DOI consultado por HTTP el 2026-12-27; respuesta 200).

| Principio | Campo | Valor |
|---|---|---|
| Findable | Identificador | `SIS233-2026-P26-221095A-v1.0` (local, en `README.md` y `B3_hashes_crudos.txt`) |
| Findable | Título | Resultados crudos del banco de pruebas de software del mecanismo híbrido selectivo para MQTT |
| Findable | Descripción | 12 000 registros de mensaje (30 bloques × 4 escenarios × 100 mensajes) más 12 000 registros de sensibilidad de políticas y 120 registros de alteración |
| Accessible | Repositorio | `evidencias/` en este paquete, con `analisis.bundle` para clon sin conexión y `MANIFEST_SHA256.txt` |
| Accessible | Protocolo | Acceso abierto local y clon Git desde bundle; sin credenciales ni puertos restringidos |
| Interoperable | Formato abierto | JSONL (UTF-8) en `datos/crudos/`, CSV (UTF-8) en resultados y `B2_diccionario_datos.csv` con 71 filas (crudos, metadatos y derivadas) |
| Interoperable | Vocabulario | Nombres de variables y categorías documentados en `B2_diccionario_datos.csv`; esquema de TLS 1.3 y AES-256-GCM en `datos/crudos/main/config.json` |
| Reusable | Licencia | Datos: CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`). Código: MIT (`LICENSE`). Sin datos personales ni secretos |
| Reusable | Procedencia | Generado por el banco de pruebas de software del proyecto de tesis SIS233, semilla `20261020`, fecha de ejecución `2026-11-16`; autor: Brayan Andrés Collanqui Larico (código P26-221095A) |
| Reusable | Versión | `v1.0`; identificador de commit y fecha de regeneración documentados en `B4_ejecucion_limpia.md` |
| Reusable | Integridad | SHA-256 de cada archivo crudo en `B3_hashes_crudos.txt` y de todo el paquete en `MANIFEST_SHA256.txt` |

**Declaración de pendiente:** el dataset no tiene DOI externo ni repositorio público remoto en esta entrega; se distribuye como paquete autocontenido con licencia y manifiesto. No se afirma indexación externa inexistente.
