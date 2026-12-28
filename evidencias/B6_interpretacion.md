# Interpretación de figuras (Bloque 6)

## Figura 1 — Comparación principal con incertidumbre (`B6_fig1.png`)

**Observado:** El índice de exposición al observador pasivo cae de 1,000 en E0 a 0,100 en E1, 0,650 en E2 y 0,1771 en E3 (IC 95 % bootstrap: 0,1756–0,1785), es decir, una reducción del 82,29 % frente a E0; la latencia media es 10,558 ms en E0 (IC 95 %: 9,404–11,707) y 10,046 ms en E3 (IC 95 %: 8,926–11,216), sin diferencia significativa entre los cuatro escenarios (Friedman χ² = 3,44; p = 0,329; W = 0,0382).

**Inferido:** El orden de exposición fue consistente entre los bloques (W = 1). E1 obtuvo la menor exposición de red y E3 redujo también la visibilidad frente al bróker respecto de E1. La diferencia media de latencia E3−E0 fue −0,512 ms (IC 95 %: −1,222 a 0,176 ms). El intervalo admite cambios en ambas direcciones.

## Figura 2 — Distribución de los datos (`B6_fig2.png`)

**Observado:** Los 12 000 mensajes (3 000 por escenario) presentan latencias con mediana 10,22 ms en E0, 9,81 ms en E1, 12,87 ms en E2 y 8,33 ms en E3, con p95 cercano a 16 ms en todos los casos; la sobrecarga por mensaje crece monotonicamente de 36,32 B (E0) a 58,32 B (E1), 68,32 B (E2) y 73,88 B (E3).

**Inferido:** La mediana más baja de E3 no prueba una mejora en la cola de la distribución: el contraste global usó medias por bloque. Los diagramas omiten visualmente los puntos fuera de los bigotes, pero el análisis los conserva. La sobrecarga de envío (`wire_bytes − app_bytes`) se describe sin incluir las confirmaciones y sin atribuirle un contraste propio.
