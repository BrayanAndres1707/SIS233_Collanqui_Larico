## Discusión

Los resultados del banco de pruebas confirman que la protección selectiva por sensibilidad con admisión estricta (E3/P3) reduce la exposición pasiva en 82,29 % respecto al tráfico plano, con un índice 0,1771 frente a 1,000, y detecta el 100 % de las alteraciones inyectadas. Esta dirección coincide con Chien et al. (2025), quienes muestran que el extremo a extremo supera al bróker plano con demoras que dependen del punto de medición; aquí la demora se tomó en el suscriptor verificado y no difirió de E0 (p = 0,329). Coincide también con De Rango et al. (2025) en que la seguridad por tópico elevó los bytes (73,88 B frente a 36,32 B), aunque aquí se aisló el costo por mensaje, y con Gajewski y Sałabun (2026) en que el trabajo criptográfico es separable de la publicación (0,014 ms de cifrado y 0,022 ms de descifrado en E3).

La diferencia principal reside en el frente del bróker: E1 oculta el contenido al observador pasivo pero mantiene exposición 1,000 frente al intermediario, y E2 reserva la carga (0,300) pero deja el tópico legible en el 100 %, tal como advirtieron Hue et al. (2022) sobre la privacidad de la ruta. E3 combina ambos planos y, a diferencia del esquema híbrido de Karmous et al. (2024), decide por activo real con admisión estricta declarada en `gateway/real_gateway_e3.py` y `common/plan.py` frente a 337 desajustes tópico/tipo por escenario conservados en la corrida principal; la sensibilidad de políticas explica que P3 supere a P1, P2 y P4 en exposición (0,1771 frente a 0,1900, 0,184867 y 0,32615) sin penalización detectable de latencia. El costo observable aparece en CPU (χ² = 16,53; p = 0,000883), no en demora ni en entrega.

Tres limitaciones reales delimitan esta conclusión: (1) los datos provienen de un banco de pruebas de software en una sola máquina Windows, no de una campaña física definitiva con ESP32 ni de tráfico WAN; (2) `rss_kb` está instrumentado en `metrics.py` pero falla en Windows (`GetProcessMemoryInfo` devuelve `None` en 12 000/12 000 filas), por lo que no se puede afirmar nada sobre memoria dinámica hasta corregirlo; (3) el análisis de políticas se ejecutó en una sesión independiente con latencias absolutas más altas (≈13,3 ms), por lo que solo se comparan políticas dentro de esa sesión y no contra la latencia de la corrida principal.

## Conclusiones

1. El mecanismo híbrido selectivo con admisión estricta cumple el objetivo de mitigar la interceptación: concentra la protección en los activos sensibles y reduce de forma estable la exposición frente al observador pasivo y al bróker, manteniendo la detección de alteraciones.
2. En el entorno evaluado, la protección aporta una sobrecarga controlada de bytes y CPU sin producir una degradación detectable de la latencia ni pérdida de mensajes.
3. La comparación emparejada por bloques y los análisis de sensibilidad confirman que la ventaja depende de la regla selectiva y no de los desajustes entre el tópico y el tipo declarado.

## Trabajo futuro

1. Corregir la instrumentación de memoria residente (`rss_kb`) y añadir consumo energético, y repetir el contraste en hardware ESP32 con enlace inalámbrico real para cerrar la limitación de entorno.
2. Extender el banco a múltiples suscriptores y tráfico WAN con pérdida deliberada, evaluando la regla P3 bajo congestión y ciclos de claves.
