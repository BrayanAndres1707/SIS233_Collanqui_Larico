## Discusión

La elección entre proteger el enlace y cifrar la carga depende de quién puede observar el mensaje. En la red, TLS por sí solo obtuvo la menor exposición (0,1000), pero el bróker conservó acceso al contenido (1,0000). Al cifrar solo la carga, el índice del bróker descendió a 0,3000 y el de la red quedó en 0,6500. El nombre del tópico siguió siendo legible, un problema que Hue et al. (2022) abordan mediante ofuscación. E3 ofreció una solución intermedia: 0,1771 ante la red y 0,4743 ante el bróker. La reducción del 82,29 % corresponde al primer índice frente al tráfico plano, no a una probabilidad de ataque.

De Rango et al. (2025) compararon el tráfico agregado de distintas formas de proteger los tópicos. En nuestro banco, la sobrecarga de envío pasó de 36,32 a 73,88 bytes por mensaje; la medida excluye las confirmaciones y no representa el volumen de la sesión completa. Gajewski y Sałabun (2026) separaron la preparación de la carga de su publicación. Aquí también importa esa distinción: el reloj de latencia arranca después del cifrado. El tiempo medio de CPU del proceso aumentó de 0,693 a 1,365 ms por mensaje. Friedman detectó diferencias globales en CPU (W = 0,184), pero no en latencia (W = 0,038; p = 0,329). El intervalo para la diferencia media E3−E0, de −1,222 a 0,176 ms, admite tanto una disminución como un aumento.

Al excluir los 337 desajustes inducidos por escenario, la exposición de E3 fue 0,1785. Esto respalda la estabilidad de la estimación frente a esa decisión de depuración. La prueba evalúa la clasificación por contenido, no los rechazos de la admisión estricta de la pasarela física. Tres limitaciones restringen el alcance del resultado. El banco funcionó en una sola estación Windows. La instrumentación de memoria residente falló y dejó los 12 000 registros de `rss_kb` sin valor. Por último, las políticas se ejecutaron en orden fijo dentro de otra sesión, por lo que su comparación puede reflejar también cambios de carga del equipo.

## Conclusiones

1. Seleccionar la protección por contenido redujo la exposición respecto del tráfico plano y permitió detectar las alteraciones ensayadas.
2. La protección selectiva exigió más tiempo de procesador y más bytes de envío. No se detectaron diferencias globales de latencia ni pérdidas en la serie observada.
3. La reducción de exposición persistió al retirar los mensajes discordantes. La elección entre las políticas depende del observador y del costo de transmisión que se acepte.

## Trabajo futuro

1. Corregir la lectura de memoria residente y medir por separado recursos y energía en una réplica física con ESP32.
2. Aleatorizar el orden de las políticas y repetir la comparación bajo diferentes condiciones de carga y red.
