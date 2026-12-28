# Validez y confiabilidad del instrumento y control experimental

**Instrumento:** banco de pruebas de software `hybridmqtt` (generador de dataset, corredor de escenarios y analizador), no un cuestionario. Mide, para cada mensaje publicado en MQTT sobre Mosquitto, la entrega confirmada, la demora hasta recepción y verificación en el suscriptor, bytes de cable y confirmación, tiempo de cifrado/descifrado, tiempo de CPU por mensaje y cuatro indicadores observables de exposición al observador pasivo y al bróker.

## Validez de constructo
- «Exposición» se operacionaliza en dos índices complementarios y auditablemente derivados de campos booleanos: `eavesdropper_exposure` (credenciales, tópico, carga y metadatos visibles en el cable) y `broker_exposure` (carga visible para el bróker y efecto del canal). `E0` = 1.000 / 1.000; `E1` = 0.100 / 1.000; `E2` = 0.650 / 0.300; `E3` = 0.1771 / 0.4743.
- La latencia se mide desde la publicación hasta la recepción **y** verificación en el suscriptor, no mediante el ACK del bróker; esto evita confundir confirmación de transporte con entrega real (matriz id 6, Chien et al., 2025).
- Los 30 bloques usan la misma semilla `20261020` y el mismo dataset de 3000 mensajes por escenario, de modo que cualquier diferencia se atribuye a la condición de protección y no a los contenidos.

## Validez interna y control del protocolo
- Orden de los cuatro escenarios aleatorizado por bloque y registrado en `datos/crudos/main/order.jsonl`; controla efectos de calentamiento y fatiga del equipo.
- Una sola ejecución continua de 30 bloques × 100 mensajes × 4 escenarios = 12 000 registros, con `delivered = true` en el 100 % y pérdida 0,0 % (`datos/crudos/main/config.json`); no hubo pérdidas por disponibilidad.
- TLS fijado a `TLSv1.3` con suite `TLS_AES_256_GCM_SHA384` y cifrado de carga `AES-256-GCM` con nonce aleatorio de 96 bits por mensaje y tópico como dato asociado (`datos/crudos/main/config.json`); controla la configuración criptográfica.
- Integridad del crudo verificada con SHA-256 en `B3_hashes_crudos.txt`; ningún script de análisis escribe en `datos/crudos/`.
- Repetibilidad comprobada al regenerar figuras y tablas desde el clon con `python -I reproducir.py` (ver `B4_ejecucion_limpia.md`).

## Confiabilidad
- 30 bloques emparejados permiten estimación por bloque con intervalo de confianza bootstrap del 95 % (`B5_resultados.csv`) y pruebas no paramétricas apareadas (Friedman, Wilcoxon con corrección de Holm en `B5_sensibilidad.csv`).
- Se conserva el registro íntegro de cada mensaje en JSONL; la preparación tidy marca anomalías sin borrar filas (`B5_bitacora.csv`).
- Consulta de sensibilidad con política alternativa (`P1`, `P2`, `P4` sobre `datos/crudos/sensitivity/`) y depuración alternativa (exclusión de desajustes tópico/tipo); conclusión estable.

## Qué falta (declarado)
- `rss_kb` **sí está instrumentado** en `2DA UNIDAD\src\hybridmqtt\metrics.py:64-82`, pero en Windows `GetProcessMemoryInfo` se invoca sin declarar `argtypes` y devuelve `None`, por lo que el campo es nulo en 12 000/12 000 registros. No se reporta ninguna cifra de memoria ni se imputa: la corrección de esa instrumentación queda declarada como pendiente.
- No se ejecutó una campaña física definitiva con ESP32 en esta entrega; los crudos corresponden al banco de pruebas de software con fecha `2026-11-16` documentado en `B3_ficha_recoleccion.md`. Los resultados se limitan a ese entorno.
- No se midió consumo energético ni escalabilidad con miles de suscriptores.
