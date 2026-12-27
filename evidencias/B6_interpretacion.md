# Interpretación de figuras (Bloque 6)

## Figura 1 — Comparación principal con incertidumbre (`B6_fig1.png`)

**Observado:** El índice de exposición al observador pasivo cae de 1,000 en E0 a 0,100 en E1, 0,650 en E2 y 0,1771 en E3 (IC 95 % bootstrap: 0,1756–0,1785), es decir, una reducción del 82,29 % frente a E0; la latencia media es 10,558 ms en E0 (IC 95 %: 9,404–11,707) y 10,046 ms en E3 (IC 95 %: 8,926–11,216), sin diferencia significativa entre los cuatro escenarios (Friedman χ² = 3,44; p = 0,329; W = 0,0382).

**Inferido:** La selección por sensibilidad con admisión estricta (P3) concentra protección donde el valor lo requiere y alcanza casi el mínimo de E1 sin el costo uniforme de cifrar toda la carga; el incremento de CPU (χ² = 16,53; p = 0,000883; E3 = 1,365 ms frente a E0 = 0,693 ms) es el recurso intercambiado por esa reducción de exposición, no una degradación medible de latencia en este banco.

## Figura 2 — Distribución de los datos (`B6_fig2.png`)

**Observado:** Los 12 000 mensajes (3 000 por escenario) presentan latencias con mediana 10,22 ms en E0, 9,81 ms en E1, 12,87 ms en E2 y 8,33 ms en E3, con p95 cercano a 16 ms en todos los casos; la sobrecarga por mensaje crece monotonicamente de 36,32 B (E0) a 58,32 B (E1), 68,32 B (E2) y 73,88 B (E3).

**Inferido:** La cola de latencia no se degrada al añadir cifrado selectivo, lo que sugiere que el costo criptográfico por mensaje (0,014 ms cifrado, 0,022 ms descifrado en E3) queda absorbido por la variabilidad del enlace local; la sobrecarga adicional es previsible y acotada por el formato `HMQ1 || nonce(12) || ciphertext+tag(16)` (32 B por carga cifrada más el costo de TLS), por lo que el intercambio seguro no compromete la entrega (100 % en los cuatro escenarios).
