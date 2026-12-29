# Planazo

Aplicación web instalable para descubrir planes en familia en Madrid, Valencia y San Sebastián. Sin registro. Preferencias, favoritos e historial se conservan en el navegador.

## Desarrollo

Con Python 3.11 o superior, ejecuta `python3 agenda.py` para renovar la instantánea y `python3 -m http.server 8000 --directory site` para abrir http://localhost:8000. El script también acepta una ruta a una copia JSON de la API.

## Publicación

GitHub Pages con origen GitHub Actions. El flujo publica site en cada push a main y consulta cada cuatro horas la agenda. Si falla la importación, se mantiene el último despliegue. Los datos se consultan cada 15 minutos y al volver a la app. Cada cambio de commit actualiza la versión del service worker. Se ofrece instalación al detectar una versión en espera. Si se cierran todas las pestañas, el navegador puede activarla automáticamente.

## Alcance

Se usa la [agenda de datos abiertos del Ayuntamiento de Madrid](https://datos.madrid.es/egob/catalogo/206974-0-agenda-eventos-culturales-100.json). Se seleccionan eventos de un día para niños o familias, se normalizan edades mediante reglas y se agrupan duplicados por título, fecha, hora y recinto. El [calendario iCal del Teatro de Títeres de El Retiro](https://teatrotiteresretiro.es/programacion/?ical=1) aporta funciones infantiles y completa horarios y enlaces de las coincidencias municipales. Las funciones de Grupo Smedia se revisan manualmente y caducan por fecha en fuentes.py. Mamá tiene un Plan y Sapos y Princesas se enlazan como referencias editoriales. Time Out se incluye como guía externa. No hay scraping. Los paseos de esMadrid y las tarifas del MNCN son de revisión manual. Las imágenes son ilustrativas de Unsplash, con referencias en site/photos.txt. Iconos Lucide y fuentes locales con licencias en site/fonts.

Las edades no especificadas se muestran como Familiar. Interior y exterior se estiman por tipo de plan. Se debe confirmar con el organizador. No hay disponibilidad de entradas en vivo, predicción meteorológica ni acuerdos comerciales activos. Cualquier futuro enlace de afiliación o contenido patrocinado deberá marcarse de forma visible.

En Valencia se consulta el catálogo REST de Escalante y se cruzan los espectáculos publicados con sesiones de público general revisadas en ciudades.py. En San Sebastián se filtra la agenda de Kulturklik (Open Data Euskadi) por municipio, fecha y público infantil. Cada ciudad tiene planes permanentes de revisión manual. Los registros antiguos sin ciudad corresponden a Madrid.
