# Guion de sustentación (Bloque 9)

## Guion oral (≈5 minutos)

Buenos días. Presento el entregable final de SIS233 correspondiente al proyecto P26-221095A, titulado «Mecanismo híbrido selectivo de protección frente a interceptación y rendimiento de Message Queuing Telemetry Transport en internet de las cosas».

El problema que atiendo es que en MQTT el canal TLS oculta el contenido al observador pasivo pero no al bróker, y que cifrar toda la carga sin canal deja visible el tópico y el tipo declarado. Ninguna de esas dos medidas decide por activo. El objetivo general fue evaluar un mecanismo híbrido selectivo frente a la interceptación y el rendimiento, con tres objetivos específicos: construir la matriz de sensibilidad y admisión estricta, medir el impacto en rendimiento y comparar los cuatro escenarios con contraste emparejado por bloques.

La evidencia parte de los crudos ya validados de la tesis V7, copiados sin modificación a `datos/crudos/` y auditados con nueve huellas SHA-256 en `B3_hashes_crudos.txt`. No ejecuté una nueva campaña física ni inventé métricas: reorganicé 12 000 mensajes en 30 bloques apareados, con 3 000 mensajes por escenario E0 a E3, y registré cada decisión de limpieza en `B5_bitacora.csv` antes de mirar los resultados. Todo se regenera con `python -I reproducir.py` y se verifica con `python -I manifest.py evidencias --check`.

El hallazgo principal está en `B5_resultados.csv` y `B6_fig1.png`: la exposición al observador pasivo cae de 1,000 en E0 a 0,177067 en E3, una reducción del 82,29 %, con intervalo de confianza del 95 % entre 0,1756 y 0,1785. E1 llega a 0,100 pero deja exposición 1,000 frente al bróker, y E2 se queda en 0,650 porque el tópico sigue legible. E3, con la política P3, detecta además 30 de 30 alteraciones inyectadas, mientras E0 detecta 0 de 30.

En rendimiento, la latencia media de E3 es 10,046 ms frente a 10,558 ms de E0, sin diferencia estadística en el contraste de Friedman (p = 0,329). El costo aparece donde era esperable: CPU sube de 0,6927 a 1,3646 ms (p = 0,000883) y sobrecarga de 36,32 a 73,88 bytes por mensaje, con entrega del 100 % y pérdida cero. La figura 2 muestra que la distribución de latencia no se desplaza a la derecha. La sensibilidad confirma lo mismo: al excluir los 1 348 desajustes tópico/tipo, E3 pasa a 0,178519 y la conclusión no cambia; entre políticas, P3 es la de menor exposición, 0,177067 frente a 0,1900 de P1, 0,184867 de P2 y 0,32615 de P4.

Como pendientes honestos declaro que `rss_kb` no fue instrumentado, por lo que no afirmo nada sobre memoria dinámica, que no hubo campaña física definitiva con ESP32 ni tráfico WAN, y que el análisis de políticas proviene de una sesión independiente con latencias absolutas más altas, por lo que solo comparo políticas dentro de esa sesión. La Cadena de Trazabilidad Abierta se autoevalúa en `B9_autoevaluacion_CTA.csv` y el paquete reproducible se cierra con `MANIFEST_SHA256.txt`. Gracias.

## Preguntas probables y respuestas con evidencia

1. **¿Por qué no eliminó los 1 348 desajustes tópico/tipo?** Porque fueron inducidos por la política de admisión estricta y forman parte del fenómeno evaluado; por eso se conservaron en la corrida principal y se excluyeron solo en el análisis alternativo previamente declarado en `B5_bitacora.csv`, filas `dao_a` y `dao_b`, con resultado E3 = 0,178519 en `B5_sensibilidad.csv`.
2. **¿La latencia de E3 es menor que la de E0? ¿Puede afirmar que mejora el rendimiento?** No. La diferencia de 10,046 frente a 10,558 ms no es estadísticamente detectable (Friedman p = 0,328628; `dz = −0,248855`). Lo que se afirma es ausencia de degradación medible, no mejora.
3. **¿Qué costo paga entonces E3?** CPU y bytes: 1,364583 ms frente a 0,692708 ms (p = 0,000883) y 73,878667 B frente a 36,324 B por mensaje, según `B5_resultados.csv`.
4. **¿Por qué P4 tiene menor sobrecarga pero no se eligió?** Porque reduce la sobrecarga a 60,125333 B a costa de bajar la cobertura cifrada al 36,5667 % y elevar la exposición del bróker a 0,744033, con exposición global 0,32615 frente a 0,177067 de P3 (`B5_sensibilidad.csv`, filas 13 y 21).
5. **¿Se puede comparar la latencia de ~13,3 ms de la sesión de políticas con los 10,046 ms de E3?** No: son sesiones distintas con orden y estado de ejecución diferentes; solo se comparan P1–P4 dentro de la sesión de sensibilidad, como declara `B6_interpretacion.md` y `B8_metodos.md` §6.
6. **¿Qué garantiza que los crudos no se tocaron?** Las nueve huellas SHA-256 de `B3_hashes_crudos.txt`, la copia intacta en `2DA UNIDAD\results\raw\` y el cotejo automático de `python -I manifest.py evidencias --check`.
7. **¿Por qué no hay resultados de memoria RAM?** La columna `rss_kb` está nula en el 100 % de los 12 000 registros, declarada en `B2_diccionario_datos.csv` y `B2_validez_confiabilidad.md`; cualquier cifra sería inventada, por eso figura como pendiente en `B7_discusion_conclusiones.md` y en esta sustentación.
8. **¿Qué fuentes verificó en vivo y qué pasó con Wilkinson?** El 27 de diciembre de 2026 se verificaron Chien 2025 (HTTP 203, contenido cotejado con el PDF), Gajewski 2026 (HTTP 200), Gentile 2024 (HTTP 200) y las instrucciones de JTIT (HTTP 200), con capturas en `fuentes/`. Wilkinson 2016 devolvió HTTP 503 transitorio en el navegador, por lo que se retiró de la captura y se sustituyó por Gentile 2024; solo se cita su DOI por consulta HTTP independiente sin captura de navegador, declarado así en `B1_bitacora_busqueda.md` y `B2_ficha_FAIR.md`.

## Cierre y pendientes

Los ocho eslabones derivados de la CTA se documentan en `B9_autoevaluacion_CTA.csv` con estado honesto: seis íntegros y dos parciales, uno por la ausencia de medición de memoria y de DOI externo, y otro por la ausencia de campaña física y de DOI público, aunque el repositorio remoto privado ya está publicado en `https://github.com/BrayanAndres1707/SIS233_Collanqui_Larico`. El entregable no afirma más de lo que sus crudos y scripts permiten reproducir.
