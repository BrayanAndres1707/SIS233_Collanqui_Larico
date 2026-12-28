# Diseño experimental y de benchmarking (Bloque 4)

## Hipótesis

- **H1 (OE1):** seleccionar la protección por contenido con P3 (E3) reduce la exposición al observador pasivo y al bróker frente a E0 y mantiene la detección de alteraciones de E1 y E2.
- **H2 (OE2):** E3 no incrementa la latencia media de recepción respecto a E0 más allá de la variabilidad apareada, aunque sí incrementa de forma acotada la sobrecarga por mensaje y el tiempo de CPU.
- **H3 (OE3):** las diferencias de exposición son estables bajo apareamiento por bloques, depuración alternativa y cambio de política selectiva, sin que cambie la conclusión sobre latencia.

## Variables y condiciones

| Tipo | Variable | Operacionalización | Archivo |
|---|---|---|---|
| Independiente | Escenario `E0–E3` y política `P1–P4` | Configuración TLS/cifrado/regla declarada en `config.json` | `datos/crudos/main/config.json`, `datos/crudos/sensitivity/config.json` |
| Dependiente | `latency_ms`, `overhead_bytes`, `cpu_ms_per_message`, `eavesdropper_exposure`, `broker_exposure`, `deteccion_alteracion` | Medición por mensaje y agregación por bloque | `B5_datos_procesados.csv`, `B5_resultados.csv` |
| Control | Bloque `block` (1–30), semilla `20261020`, orden `order.jsonl`, carga y tópico | Apareamiento por bloque sin reordenar | `datos/crudos/main/order.jsonl`, `B4_resultados_brutos.csv` |
| Instrumentado con fallo declarado | `rss_kb` | Nulo en 12 000/12 000 filas por fallo de `GetProcessMemoryInfo` en Windows (`src/hybridmqtt/metrics.py:64-82`) | `B2_diccionario_datos.csv`, `B2_validez_confiabilidad.md` |

Condiciones: E0 (plano), E1 (TLS 1.3), E2 (carga AES-256-GCM) y E3 (P3 elige una o ambas capas por contenido). El banco de software conserva los casos discordantes y no mide el filtro de admisión estricta de la pasarela física. Los **30 bloques completos** de 100 mensajes por condición (3 000 por escenario; 12 000 en total) aportan 30 réplicas emparejadas para estimar variación entre bloques sin tratar cada mensaje como réplica independiente. No consta un cálculo previo de potencia ni un margen de equivalencia para H2. Se analizaron además 30 alteraciones por escenario y una sesión independiente de 30 bloques × 4 políticas en `sensitivity/`.

## Orden, repetición y integridad

El orden de ejecución de cada bloque se conserva literalmente en `datos/crudos/main/order.jsonl` y no se mezclan sesiones: la corrida principal y la de políticas se analizan por separado porque tienen latencias absolutas distintas. Se repetiría cualquier corrida con bloque incompleto, hash inconsistente contra `B3_hashes_crudos.txt`, mezcla de configuración entre escenarios, pérdida de orden o anomalía crítica de entrega; no se editó ningún crudo ni se imputaron valores ausentes. La fecha original de ejecución registrada en `config.json` es `2026-11-16 21:21:06`, y la verificación de regeneración en entorno limpio se documenta en `B4_ejecucion_limpia.md` con la huella del commit auditado.

## Amenazas a la validez (cuatro o más)

| Tipo | Amenaza | Control o declaración |
|---|---|---|
| **Interna** | Deriva de carga del equipo o del bróker entre escenarios, o efecto de orden | Orden aleatorizado para E0–E3 y verificado frente a `order.jsonl`. El orden fijo P1–P4 deja posible confusión con el tiempo en la sesión de sensibilidad |
| **Externa** | Generalización desde un banco de software en una sola máquina Windows a ESP32 o WAN | **Declarada como limitación:** no se afirma rendimiento físico ni de red inalámbrica; ver `B7_discusion_conclusiones.md` y `B9_sustentacion.md` |
| **De constructo** | La exposición medida por indicadores de visibilidad depende de sus pesos | Definiciones en `B2_validez_confiabilidad.md`. La integridad se examina por separado mediante 30 alteraciones por condición |
| **De conclusión** | Dependencia de los 1 348 desajustes tópico/tipo inducidos o de la elección de política | Análisis de sensibilidad previamente declarado en `B5_bitacora.csv` (excluye desajustes → E3 = 0,178519) y comparación P1–P4 en `B5_sensibilidad.csv`; la conclusión no cambia |
| **De medición** | `rss_kb` instrumentado pero nulo por fallo de `GetProcessMemoryInfo` en Windows, y `decrypt_ok`/TLS nulos donde no aplican | Columnas declaradas en `B2_diccionario_datos.csv` y `B5_supuestos.csv`; memoria dinámica y energía se dejan como pendientes, no se estiman |

La tabla de resultados brutos tal como salió del artefacto está en `B4_resultados_brutos.csv` (120 filas, una por bloque y escenario, con las 16 columnas de `blocks.jsonl` —incluidos `connect_ms`, `subscribe_ms`, `credentials_visible` y `environment` serializados— más `fecha_ejecucion` y `commit_id`).
