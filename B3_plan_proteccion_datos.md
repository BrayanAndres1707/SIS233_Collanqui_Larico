# Plan de gestión y protección de datos (Bloque 3)

**Datos personales o sensibles:** El dataset **no contiene datos personales** (ni nombres, documentos, correos, teléfonos, direcciones IP reales ni geolocalización). Los 300 mensajes por escenario con `topic_category = credential` y los 300 con `content_asset = credential` son **cargas sintéticas con forma de credencial** generadas por `generate_dataset.py` para medir exposición, sin secretos operativos ni claves reales. Los identificadores `message_id` (`bNN-mNNN`) y `dispositivo-N` son ficticios.

**Anonimización:** No fue necesaria porque no se recolectaron datos de personas. Se preservan únicamente identificadores sintéticos de bloque y mensaje, necesarios para el apareamiento estadístico. El repositorio no incluye contraseñas, tokens, claves privadas ni certificados (verificación con `scripts/check_no_secrets.py` del proyecto de origen y revisión manual del paquete).

**Consentimiento:** No aplica a datos personales. El trabajo corresponde a un banco de pruebas de software sin participantes humanos; la declaración de integridad del examen cubre la autoría y procedencia de los archivos.

**Almacenamiento y respaldo:** Copia de trabajo y entrega en `evidencias/datos/crudos/` (SHA-256 en `B3_hashes_crudos.txt`); respaldo de los crudos originales en `2DA UNIDAD/results/raw/` y `2DA UNIDAD/results/tables/tamper_raw.jsonl`. El paquete se distribuye como un único `.zip` con `MANIFEST_SHA256.txt`. No se sube a servicios externos ni se publica en un remoto sin autorización del estudiante.

**Retención y acceso:** Licencia CC BY 4.0 para los datos y MIT para el código; acceso abierto a los archivos sin restricciones porque no contienen información confidencial. Cualquier ejecución futura con dispositivos físicos deberá separar claves de prueba del repositorio y documentar consentimiento si aparecieran datos personales.
