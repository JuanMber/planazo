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

## Canallita

**Revisar Canallita** se ejecuta a las 06:12 UTC. En el resumen de cada ejecución, [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) (CC0) aporta posibles locales de Madrid, Valencia y San Sebastián. MiniLM ordena los nombres por afinidad temática. Esta lista no mide popularidad ni confirma que el local esté abierto. El agente no visita las webs de los locales ni publica sus sugerencias.

Para incorporar un local, comprobar su actividad, ubicación y propuesta en la web o perfil del establecimiento. Escribir una recomendación propia, enlazar la referencia directa y registrar la fecha en `reviewed` en `site/canallita/planes.json`. Mantener ciudad y nombre para preservar favoritos. Si un local cierra, documentar la baja y actualizar la prueba de conservación en el mismo cambio. Las imágenes son ilustrativas y tienen créditos en `site/canallita/fotos.txt`.

Solo la [agenda abierta del Ayuntamiento de Madrid](https://datos.madrid.es/dataset/206974-0-agenda-eventos-culturales-100/information) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es)) alimenta automáticamente `canallita_auto.json`. Se seleccionan eventos gastronómicos de un día para adultos o público general en los próximos 45 días. Se adaptan los datos básicos y se enlaza la ficha municipal con atribución. Si falla la descarga no se sobrescribe la última agenda. Los demás eventos se seleccionan y redactan manualmente. Para automatizar otra fuente, documentar primero la licencia o el permiso, incorporar sus condiciones de atribución y probar las restricciones de origen y publicación.

Ejecutar `python -m unittest` para comprobar los favoritos antes de publicar y `python -m unittest pruebas_canallita` con las dependencias del flujo para comprobar el agente. Pages combina los dos archivos en su copia de trabajo en cada despliegue.
