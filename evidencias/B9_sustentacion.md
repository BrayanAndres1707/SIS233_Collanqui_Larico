# Guion de sustentación (Bloque 9)

## Exposición de cinco minutos

**0:00–0:45 · Problema.** ¿Quién puede leer una orden que viaja por MQTT? Con TLS, el enlace está protegido frente a un observador de red, pero el bróker recibe la carga legible. Cifrar la carga por separado cambia ese escenario: el intermediario ya no lee el valor, aunque el tópico puede revelar qué clase de dato se envía. El proyecto P26-221095A evalúa si elegir la protección según el contenido reduce la exposición y cuánto cuesta hacerlo.

**0:45–1:40 · Método.** El banco de software repitió los mismos 3 000 mensajes en cuatro condiciones: E0 sin protección, E1 con TLS, E2 con cifrado de carga y E3 con selección por contenido. En E3, P3 protegió la carga de telemetría, el enlace para control y ambos para configuración y credenciales. Se aleatorizó el orden de las condiciones en 30 bloques de 100 mensajes. Cada bloque aportó un conjunto de cuatro medias comparables. Así, las 12 000 filas no se tratan como 12 000 réplicas independientes.

**1:40–2:40 · Resultado principal.** Mostrar la primera figura. Frente a la red, la exposición media de E3 bajó de 1,000 en la referencia a 0,1771, una reducción del 82,29 %. El intervalo del 95 % para la media de E3 va de 0,1756 a 0,1785. E1 obtuvo incluso menos exposición en la red, 0,1000. La contrapartida está en lo que vio el bróker: su índice fue 1,0000 con E1 y 0,4743 con E3. La elección depende, por tanto, del observador. Al retirar los mensajes discordantes, el índice de E3 ante la red fue 0,1785. También se detectaron las 30 alteraciones ensayadas con E3.

**2:40–3:40 · Rendimiento.** Mostrar la segunda figura. Con E3 la sobrecarga media de envío fue de 73,88 bytes por mensaje frente a 36,32 con E0. El tiempo de CPU del proceso pasó de 0,693 a 1,365 ms por mensaje. Friedman detectó diferencias entre condiciones en CPU, pero no en latencia. Esta última promedió 10,046 ms con E3 y 10,558 ms con E0. La diferencia media fue de aproximadamente medio milisegundo a favor de E3, pero su intervalo incluye cero. Esto impide afirmar una mejora concluyente.

**3:40–4:25 · Limitación principal.** Todas esas mediciones proceden de software en una estación Windows. La lectura de memoria residente falló y dejó sin datos la columna `rss_kb`. El tiempo de procesador describe al anfitrión; por sí solo no permite saber cuánto durará la batería de un sensor ni si una placa podrá mantener el ritmo de publicación.

**4:25–5:00 · Siguiente paso.** La réplica física requiere mantener constantes el nivel de servicio, el intervalo y los mensajes, y medir energía y memoria en las placas. Para comprobar los resultados actuales, mostrar el manifiesto y explicar cómo el script coteja los nueve crudos, las parejas de mensajes y el orden de las corridas antes de generar las tablas y figuras.

## Preguntas probables y respuestas con evidencia

1. **¿Por qué conservar los 1 348 desajustes?** Se indujeron para comparar reglas de selección. El banco procesó 337 por escenario. Solo se retiraron en la sensibilidad, que conserva 10 652 registros. No son rechazos por admisión estricta de la pasarela física (`B5_bitacora.csv`, pasos 5 y 6).
2. **¿Mejoró la latencia?** El IC puntual de E3−E0 fue de −1,222 a 0,176 ms; dz = −0,249. Friedman dio p = 0,329 entre los cuatro escenarios. Ninguno demuestra superioridad ni equivalencia (`B5_resultados.csv`).
3. **¿Qué representa el aumento de CPU?** Unos 0,672 ms adicionales de CPU del proceso anfitrión por mensaje, un 96,97 % respecto a E0. El contraste global dio W = 0,184. El diseño no aísla el costo de cada operación (`B5_supuestos.csv`).
4. **¿Por qué no P4 si usa menos bytes?** Su sobrecarga media fue 60,13 B, pero la exposición del bróker alcanzó 0,7440 frente a 0,4743 con P3 (`B5_sensibilidad.csv`).
5. **¿Son comparables los 13,3 ms de las políticas y los 10,046 ms de E3?** Las políticas se midieron en una sesión independiente y con orden fijo. La comparación válida se restringe a esa sesión (`B4_diseno_experimental.md`).
6. **¿Cómo se verifica la procedencia?** Con `B3_hashes_crudos.txt` y la verificación automática de B5. El commit de B4 identifica la copia versionada; el hash del ejecutable de noviembre queda pendiente.
7. **¿Por qué falta la memoria?** La función `rss_kb()` de `metrics.py` devolvió nulo en todos los registros principales. Se documentó la llamada a `GetProcessMemoryInfo` sin `argtypes` y se dejó la medición sin imputar (`B2_validez_confiabilidad.md`).
8. **¿Qué verificó el navegador?** Gajewski y Sałabun, Gentile y Has respondieron HTTP 200. Chien respondió 203 y se cotejó con la tabla 6 del PDF. Las dos páginas de JTIT respondieron 200 (`fuentes/verificacion.csv`).

## Cierre y pendientes

La autoevaluación `B9_autoevaluacion_CTA.csv` identifica cinco eslabones íntegros y tres parciales. La entrega incluye una declaración de asistencia de IA y un formato de integridad pendiente de revisión personal.
