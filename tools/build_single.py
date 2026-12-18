# يجمع تطبيق «السهل الممتنع» في ملف HTML واحد مستقل
import base64, re, sys, pathlib
W = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
rd = lambda p: (W / p).read_text(encoding='utf-8')
b64 = lambda p: base64.b64encode((W / p).read_bytes()).decode()

css = rd('css/app.css')
css = re.sub(r'url\(\.\./fonts/([^)]+\.woff2)\)', lambda m: f'url(data:font/woff2;base64,{b64("fonts/"+m.group(1))})', css)
css = css.replace('url(../icon.png)', f'url(data:image/png;base64,{b64("icon.png")})')

js = rd('js/app.js')
old_head = """import * as pdfjsLib from '../lib/pdf.min.mjs';

const LIB = new URL('../lib/', import.meta.url).href;
pdfjsLib.GlobalWorkerOptions.workerSrc = LIB + 'pdf.worker.min.mjs';"""
assert old_head in js
js = js.replace(old_head, """// نسخة الملف الواحد: المكتبات مضمّنة في الصفحة نفسها
const blobOf = id => URL.createObjectURL(new Blob([document.getElementById(id).textContent], { type: 'text/javascript' }));
const pdfjsLib = await import(blobOf('src-pdfjs'));
const LIB = '';
pdfjsLib.GlobalWorkerOptions.workerSrc = blobOf('src-worker');""")
old_opts = "cMapUrl: LIB + 'cmaps/', cMapPacked: true, standardFontDataUrl: LIB + 'standard_fonts/',"
assert old_opts in js
js = js.replace(old_opts, "useSystemFonts: true,")

html = rd('index.html')
html = html.replace('<link rel="stylesheet" href="css/app.css">', '<style>\n' + css + '\n</style>')
html = html.replace('<script src="lib/pdf-lib.min.js" defer></script>', '<script>' + rd('lib/pdf-lib.min.js') + '</script>')
html = html.replace('<script type="module" src="js/app.js"></script>',
    '<script type="text/plain" id="src-pdfjs">' + rd('lib/pdf.min.mjs') + '</script>\n'
    '<script type="text/plain" id="src-worker">' + rd('lib/pdf.worker.min.mjs') + '</script>\n'
    '<script type="module">\n' + js + '\n</script>')
assert 'href="css/' not in html and 'src="lib/' not in html and 'src="js/' not in html
OUT.write_text(html, encoding='utf-8')
print(OUT, round(OUT.stat().st_size / 1048576, 2), 'MB')
