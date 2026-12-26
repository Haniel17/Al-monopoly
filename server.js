import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import zlib from 'node:zlib';
import { openRooms } from './server/rooms.js'; import { memoryStore, postgresStore } from './server/store.js';

const ROOT = import.meta.dirname, PORT = +process.env.PORT || 4180, HOST = process.env.HOST || '0.0.0.0';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.glb': 'model/gltf-binary', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.webmanifest': 'application/manifest+json', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.json': 'application/json' };
const MOUNT = { '/shared/': 'shared', '/vendor/three/': 'node_modules/three', '/vendor/cannon/': 'node_modules/cannon-es/dist', '/vendor/qr/': 'node_modules/qrcode-generator/dist', '/vendor/font/': 'node_modules/@fontsource/readex-pro' };
const lan = () => Object.entries(os.networkInterfaces()).flatMap(([n, a]) => a.filter(x => x.family === 'IPv4' && !x.internal && !/^(utun|bridge|docker|vbox|vmnet)/.test(n)).map(x => x.address));
const cache = new Map();

const server = http.createServer((req, res) => {
  const end = (code, body, type = 'text/plain', extra = {}) => { res.writeHead(code, { 'content-type': type, 'x-content-type-options': 'nosniff', ...extra }); res.end(body); };
  try {
    const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (url === '/address') return end(200, JSON.stringify({ urls: HOST === '0.0.0.0' ? lan().map(a => `http://${a}:${PORT}`) : [] }), TYPES['.json']);
    const m = Object.keys(MOUNT).find(k => url.startsWith(k)), base = path.join(ROOT, m ? MOUNT[m] : 'public');
    const file = path.join(base, m ? url.slice(m.length) : url === '/' ? 'index.html' : url);
    if (!file.startsWith(base + path.sep) || !TYPES[path.extname(file)]) return end(404, 'Not found');
    const st = fs.statSync(file), tag = `"${st.mtimeMs}-${st.size}"`, head = { etag: tag, 'cache-control': 'no-cache' };
    if (req.headers['if-none-match'] === tag) return end(304, '', TYPES[path.extname(file)], head);
    const zip = /gzip/.test(req.headers['accept-encoding'] || '') && /\.(m?js|html|css|glb|json|svg)$/.test(file), key = file + tag + zip;
    if (!cache.has(key)) cache.set(key, zip ? zlib.gzipSync(fs.readFileSync(file)) : fs.readFileSync(file));
    end(200, cache.get(key), TYPES[path.extname(file)], zip ? { ...head, 'content-encoding': 'gzip', vary: 'accept-encoding' } : head);
  } catch (e) { end(e.code === 'ENOENT' || e.code === 'EISDIR' ? 404 : 400, 'Not found'); }
});

openRooms(server, process.env.DATABASE_URL ? await postgresStore(process.env.DATABASE_URL) : memoryStore(), '/api/play');
server.on('error', e => { console.error(e.code === 'EADDRINUSE' ? `Port ${PORT} is busy. Try: PORT=${PORT + 1} npm start` : e.message); process.exit(1); });
server.listen(PORT, HOST, () => {
  console.log(`\n  Omani Monopoly is ready.\n\n  This computer:  http://localhost:${PORT}`);
  if (HOST === '0.0.0.0') for (const a of lan()) console.log(`  Phones:         http://${a}:${PORT}`);
  console.log('\n  Keep this window open while you play. Press Ctrl+C to stop.\n');
});
