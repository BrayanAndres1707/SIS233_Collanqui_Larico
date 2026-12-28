# Revista objetivo (Bloque 8)

**Revista seleccionada:** *Journal of Telecommunications and Information Technology* (JTIT), e-ISSN 1899-8852, publicada trimestralmente desde 2000 por el National Institute of Telecommunications – State Research Institute (Varsovia, Polonia).

**URL oficial verificada:** `https://www.jtit.pl/jtit/about/submissions` (instrucciones a los autores, HTTP 200). Alcance, indexación y acceso abierto: `https://www.jtit.pl/jtit/about` (HTTP 200). Las fechas, el navegador y los destinos constan en `fuentes/verificacion.csv`. Las capturas, las respuestas y los textos están en `fuentes/revista.*` y `fuentes/revista_about.*`.

## Criterios verificables (3)

1. **Alineación temática y tipo de contribución:** JTIT centra su alcance en «network and information security», «network management, protocols, software and middleware, quality of service» y «original contributions … with a focus on experimental research results». El manuscrito propone y evalúa experimentalmente un mecanismo de protección selectiva para MQTT en internet de las cosas, con índices de exposición, latencia, sobrecarga y detección de alteraciones, lo que coincide con la categoría *Research article* sometida a revisión por pares a doble ciego.
2. **Indexación y visibilidad:** La revista declara estar indexada y resumida en Scopus (CiteScore 2025 = 2,7; SJR 2025 = 0,259; SNIP 2025 = 0,477), Directory of Open Access Journals (DOAJ), INSPEC, EBSCO, ProQuest, Ulrich's Periodicals Directory, BazTech, Index Copernicus, Google Scholar y la lista de revistas puntuadas del Ministerio de Ciencia y Educación Superior de Polonia.
3. **Acceso abierto, datos y política de IA:** acceso abierto bajo CC BY 4.0 sin cargos de procesamiento de artículos. La revista recomienda publicar datos y código e indicar su ubicación. El repositorio actual es privado, por lo que la disponibilidad pública queda pendiente. Desde el 1 de diciembre de 2026 todo manuscrito debe incluir una *Declaration of Generative AI Use*; `B8_declaracion_IA.md` contiene un borrador para revisión.

## Ajustes concretos para adaptar el manuscrito a la revista

1. **Anonimizar para doble ciego:** eliminar del texto del artículo el nombre, el código `P26-221095A`, la referencia al curso `SIS233` y las rutas absolutas locales `D:\UNA PUNO\...`, reemplazándolas por rutas relativas (`datos/crudos/`, `evidencias/`); conservar la identificación del estudiante únicamente en la ficha del entregable y en la carta de presentación separada.
2. **Formato y figuras:** migrar el cuerpo a la plantilla LaTeX de JTIT, mantener el resumen de 150–300 palabras sin ecuaciones ni citas, ordenar las cinco palabras clave alfabéticamente y conservar las figuras a 300 dpi.
3. **Declaraciones:** revisar el alcance de la asistencia de IA con el autor, identificar las fuentes de financiamiento y los posibles conflictos de interés, y detallar el acceso a datos (CC BY 4.0) y código (MIT). El identificador local `SIS233-2026-P26-221095A-v1.0` no es un DOI.
