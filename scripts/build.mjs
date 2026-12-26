// Gathers the site into dist/: one small script, squeezed models, and addresses that change with their contents so phones can keep them.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import zlib from 'node:zlib'; import { build } from 'esbuild';
const D = 'dist', M = 'public/models', walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : path.join(d, e.name)).sort();
const hash = list => { const h = crypto.createHash('sha256'); for (const b of list) h.update(b); return h.digest('hex').slice(0, 10); };
fs.rmSync(D, { recursive: true, force: true }); fs.cpSync('public', D, { recursive: true, filter: s => !/public\/(models|[^/]+\.(js|css|html))/.test(s) });

// models: .glb files are gzipped here and opened in the page, because the host does not compress them
const files = walk(M), models = `/a/${hash(files.flatMap(f => [f, fs.readFileSync(f)]))}`;
for (const f of files) { const to = path.join(D, models, path.relative(M, f)), b = fs.readFileSync(f); fs.mkdirSync(path.dirname(to), { recursive: true }); fs.writeFileSync(to, b); if (f.endsWith('.glb')) fs.writeFileSync(to + '.gz', zlib.gzipSync(b, { level: 9 })); }

const roots = { '/shared/': 'shared/', '/vendor/qr/': 'node_modules/qrcode-generator/dist/', '/vendor/font/': 'node_modules/@fontsource/readex-pro/' };
const out = await build({ entryPoints: { app: 'public/app.js', style: 'public/style.css' }, bundle: true, minify: true, format: 'esm', target: ['es2022', 'safari16'], outdir: `${D}/a`, entryNames: '[name]-[hash]', assetNames: '[name]-[hash]', loader: { '.woff2': 'file' }, publicPath: '/a', metafile: true, legalComments: 'none', define: { MODELS: JSON.stringify(models), PACKED: 'true' },
  plugins: [{ name: 'site addresses', setup(b) { b.onResolve({ filter: /^\/(shared|vendor)\// }, a => { const k = Object.keys(roots).find(r => a.path.startsWith(r)); return { path: path.resolve(roots[k] + a.path.slice(k.length)) }; }); } }] });
const made = Object.keys(out.metafile.outputs), at = re => '/' + path.relative(D, made.find(f => re.test(f)));
const big = ['mosque', 'side0', 'side1', 'side2', 'side3', 'town'].map(n => `<link rel="preload" as="fetch" crossorigin href="${models}/${n}.glb.gz">`).join('');
let page = fs.readFileSync('public/index.html', 'utf8'); const swap = (a, b) => { if (!page.match(a)) throw new Error('index.html changed: ' + a); page = page.replace(a, b); };
swap(/<script type="importmap">.*?<\/script>/, `<link rel="modulepreload" href="${at(/app-.*\.js$/)}">${big}`); swap('href="style.css"', `href="${at(/style-.*\.css$/)}"`); swap('src="app.js"', `src="${at(/app-.*\.js$/)}"`); fs.writeFileSync(`${D}/index.html`, page);
