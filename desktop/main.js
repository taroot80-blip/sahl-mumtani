// السهل الممتنع — غلاف ويندوز (Electron)
// يشغّل تطبيق الويب نفسه عبر خادم محلي داخلي حتى يعمل مثل نسخة الأندرويد تمامًا
// (pdf.js وcMaps والخطوط تُحمَّل عبر http بلا قيود file://).
const { app, BrowserWindow, shell } = require('electron');
const path = require('path');
const http = require('http');
const fs = require('fs');

const ROOT = path.join(__dirname, '..', 'www');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.woff': 'font/woff',
  '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml',
  '.pdf': 'application/pdf', '.bcmap': 'application/octet-stream', '.pfb': 'application/octet-stream',
};

function serve() {
  return new Promise(resolve => {
    const srv = http.createServer((rq, rs) => {
      let p = decodeURIComponent((rq.url || '/').split('?')[0]);
      if (p === '/' || p === '') p = '/index.html';
      const safe = path.normalize(p).replace(/^(\.\.[\/\\])+/, '');
      const fp = path.join(ROOT, safe);
      fs.readFile(fp, (e, d) => {
        if (e) { rs.statusCode = 404; rs.end('404'); return; }
        rs.setHeader('Content-Type', MIME[path.extname(fp).toLowerCase()] || 'application/octet-stream');
        rs.end(d);
      });
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv.address().port));
  });
}

app.whenReady().then(async () => {
  const port = await serve();
  const win = new BrowserWindow({
    width: 1600, height: 1000, minWidth: 900, minHeight: 600,
    backgroundColor: '#f7f3ea', autoHideMenuBar: true,
    title: 'السهل الممتنع',
    webPreferences: { contextIsolation: true },
  });
  win.loadURL('http://127.0.0.1:' + port + '/index.html');
  // الروابط الخارجية تُفتح في المتصفح لا داخل التطبيق
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) { shell.openExternal(url); return { action: 'deny' }; }
    return { action: 'allow' };
  });
});

app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
