// usage: node render_crystal.js "<query>" out.png [frames] [step]
// frames>1 -> out is a pattern like dir/f_%03d.png
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const srv = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  const ext = path.extname(p);
  res.writeHead(200, { 'Content-Type': ext === '.js' ? 'text/javascript' : ext === '.html' ? 'text/html' : 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0, async () => {
  const port = srv.address().port;
  const [query, out, framesS, stepS] = process.argv.slice(2);
  const frames = +(framesS || 1), step = +(stepS || 0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage();
  pg.on('console', m => console.log('page:', m.text()));
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto(`http://localhost:${port}/crystal.html?${query}`);
  await pg.waitForFunction('window.ready', null, { timeout: 60000 });
  for (let i = 0; i < frames; i++) {
    const url = await pg.evaluate(t => window.renderAt(t), i * step);
    const f = frames > 1 ? out.replace('%03d', String(i).padStart(3, '0')) : out;
    fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close(); srv.close();
});
