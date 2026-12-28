# Validez y confiabilidad del instrumento y control experimental

**Instrumento:** banco de software `hybridmqtt` con Mosquitto. El diccionario distingue registros de mensajes, bloques, orden de ejecución, configuración y alteraciones. Las definiciones de los campos de `main/all.jsonl` se aplican también a `sensitivity/all.jsonl`. `NA` indica que no se prevé faltante; los nulos JSON se exportan como celdas vacías. Los cuatro objetos anidados de B4 se recuperan leyendo sus celdas como JSON.

## Validez de constructo
- El índice del observador suma visibilidad de credenciales (0,35), tópico (0,20), carga (0,35) y metadatos (0,10). El del bróker suma 0,30 por metadatos y 0,70 si la carga es legible. Son ponderaciones del protocolo, no probabilidades de ataque. Medias observador/bróker: E0 = 1,000/1,000; E1 = 0,100/1,000; E2 = 0,650/0,300; E3 = 0,1771/0,4743.
- `runner.py:75-103,240-295` del proyecto de origen toma la marca temporal de recepción del mensaje que supera la verificación posterior. No incluye en `latency_ms` la verificación posterior ni el cifrado anterior a `publish`. El acuse del bróker no sustituye esa recepción. `overhead_bytes = wire_bytes − app_bytes`; `ack_bytes` corresponde al sentido inverso.
- `runner.py:369-380` reparte el tiempo de CPU del proceso entre los mensajes de la corrida. Los cien valores iguales por condición y bloque representan una medición. El programa de análisis verifica orden y correspondencia de identificadores, tópicos, categorías y tamaños en cada bloque.
- `dataset.py:99-137` induce discordancias para comparar reglas. `runner.py:209-216` aplica `policy.py` sin pasar por la admisión estricta de `gateway/real_gateway_e3.py` y `common/plan.py`. Los 337 desajustes por escenario son casos procesados, no rechazos observados.

## Validez interna y control del protocolo
- Orden de los cuatro escenarios aleatorizado por bloque y registrado en `datos/crudos/main/order.jsonl`; controla efectos de calentamiento y fatiga del equipo.
- En `main/blocks.jsonl` se registraron 100 entregas por corrida y pérdida del 0,0 % en las 120 corridas (30 bloques × 4 escenarios).
- TLS fijado a `TLSv1.3` con suite `TLS_AES_256_GCM_SHA384` y cifrado de carga `AES-256-GCM` con nonce aleatorio de 96 bits por mensaje y tópico como dato asociado (`datos/crudos/main/config.json`); controla la configuración criptográfica.
- Integridad del crudo verificada con SHA-256 en `B3_hashes_crudos.txt`; ningún script de análisis escribe en `datos/crudos/`.
- Repetibilidad comprobada al regenerar figuras y tablas desde el clon con `python -I reproducir.py` (ver `B4_ejecucion_limpia.md`).

## Confiabilidad
- `B5_resultados.csv` informa IC del 95 % por remuestreo de bloques, Friedman global y comparaciones exploratorias de latencia con Wilcoxon y Holm. Los IC de diferencias de medias son puntuales, mientras los valores p ajustados corresponden a rangos. En E3−E2 el IC puntual excluye cero, pero el contraste de rangos ajustado no es significativo. `B5_supuestos.csv` documenta asimetría e independencia asumida.
- Se conserva el registro íntegro de cada mensaje en JSONL; la preparación tidy marca anomalías sin borrar filas (`B5_bitacora.csv`).
- Consulta de sensibilidad con política alternativa (`P1`, `P2`, `P4` sobre `datos/crudos/sensitivity/`) y depuración alternativa (exclusión de desajustes tópico/tipo); conclusión estable.

## Qué falta (declarado)
- `rss_kb()` está instrumentada en `src/hybridmqtt/metrics.py:64-82`. En Windows la llamada a `GetProcessMemoryInfo` no declara `argtypes`; ante un fallo la función Python devuelve `None`. Hay 12 000 nulos de 12 000 en la serie principal. El registro no contiene el código de error de Windows. Queda pendiente corregir y comprobar esa lectura en otra ejecución; no se imputó memoria.
- No se ejecutó una campaña física definitiva con ESP32 en esta entrega; los crudos corresponden al banco de pruebas de software con fecha `2026-11-16` documentado en `B3_ficha_recoleccion.md`. Los resultados se limitan a ese entorno.
- No se midió consumo energético ni escalabilidad con miles de suscriptores.
