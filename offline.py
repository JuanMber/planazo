"""Build a self-contained demo with a fixed agenda and no service worker."""
from pathlib import Path
import base64,json,re,sys

root=Path('site')
def uri(path, mime):
    return 'data:'+mime+';base64,'+base64.b64encode((root/path).read_bytes()).decode()

html=(root/'index.html').read_text()
css=(root/'style.css').read_text()
js=(root/'app.js').read_text().split('let installer,reg')[0]
for path in root.glob('fonts/*.woff2'):
    css=css.replace(str(path.relative_to(root)),uri(path.relative_to(root),'font/woff2'))
css=css.replace('madrid.svg',uri('madrid.svg','image/svg+xml'))
html=re.sub('<link[^>]+>|<script.*?</script>','',html)
for image in ('sea','coast'):
    css=css.replace('img/'+image+'.webp',uri('img/'+image+'.webp','image/webp'))
html=html.replace('</head>','<style>'+css+'</style></head>')
html=html.replace('<body>','<body>'+(root/'icons.svg').read_text().replace('<svg ','<svg style="display:none" '))
html=html.replace('logo.svg',uri('logo.svg','image/svg+xml'))
html=html.replace('<button onclick="installApp()">Instalar Planazo</button>','<small>Copia sin actualizaciones</small>')
images={p.stem:uri(p.relative_to(root),'image/webp') for p in (root/'img').glob('*.webp')}
js=js.replace('icons.svg#','#').replace('img/${p.img}.webp','${photos[p.img]}').replace('photos.txt',uri('photos.txt','text/plain'))
js+='\nconst photos='+json.dumps(images)+';db='+(root/'data.json').read_text().replace('<','\\u003c')+';render()'
Path(sys.argv[1]).write_text(html.replace('</body>','<script>'+js+'</script></body>'))
