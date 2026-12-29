# Revisión de agendas

El flujo **Revisar agendas familiares** se programa a las 05:37 UTC. También puede iniciarse en Actions desde main. El siguiente despliegue de **Publicar Planazo** toma los datos guardados (cada cuatro horas, normalmente a las 08:17 UTC después de la revisión). El push del bot con GITHUB_TOKEN no dispara otro push de Actions.

## Cobertura

- Madrid — catálogo de niños y familias del Museo Nacional de Ciencias Naturales.
- València — actividades del IVAM con fechas de pases y horario explícito en el Centre Julio González.
- Donostia — agenda de Fundación Cristina Enea, con fecha, inicio y punto de encuentro.

El modelo multilingüe MiniLM clasifica los enlaces por afinidad con actividades infantiles. Se ejecuta localmente en el runner con ONNX Runtime. No usa claves ni envía las fichas a un proveedor de IA. La descarga está fijada por revisión y comprobada con modelo.sha256.

La selección combina esta clasificación con términos explícitos de familia. Se consulta robots.txt y un índice por centro, con hasta seis fichas diarias por fuente, pausas entre solicitudes y prioridad para volver a comprobar planes ya conocidos. No es una cobertura exhaustiva. Las reglas de cada centro extraen sesiones para 30 días. Los formatos ambiguos se omiten. Una baja explícita detectada retira la ficha automática. Una lectura fallida conserva sus datos hasta cinco días desde la última verificación si el proceso sigue ejecutándose. Si fallan las tres fuentes, el flujo falla y se conserva la publicación anterior. Los filtros de la aplicación ocultan los pases pasados.

## Operación

El primer trabajo solo lee el repositorio. El segundo valida el archivo y guarda exclusivamente automatico.json en main, sin forzar conflictos. Las fichas manuales permanecen en editorial.json y en los programas existentes. Las fuentes que carecen de adaptador conservan su tratamiento anterior.

Para diagnosticar una incidencia, consultar las líneas Verificada, Retirada y No verificable del paso de revisión en Actions. Las pruebas del agente se ejecutan con python -m unittest pruebas_agente tras instalar las dependencias del flujo. Para añadir un centro, revisar primero permisos de reutilización y preferir API o RSS. Incorporar el dominio permitido en editorial.py y probar fechas, cancelaciones y exclusiones antes de publicar.
