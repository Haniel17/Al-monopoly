// Gathers the static site into dist/, with the same addresses server.js uses.
import fs from 'node:fs'; import path from 'node:path';
const cp = (a, b) => fs.cpSync(a, path.join('dist', b), { recursive: true, dereference: true }), three = 'node_modules/three', ex = 'examples/jsm';
fs.mkdirSync('dist', { recursive: true }); cp('public', '.'); cp('shared', 'shared'); for (const f of ['build/three.module.js', 'build/three.core.js', `${ex}/loaders/GLTFLoader.js`, `${ex}/utils`, `${ex}/libs/meshopt_decoder.module.js`]) cp(`${three}/${f}`, `vendor/three/${f}`);
cp('node_modules/cannon-es/dist/cannon-es.js', 'vendor/cannon/cannon-es.js'); cp('node_modules/qrcode-generator/dist/qrcode.mjs', 'vendor/qr/qrcode.mjs'); cp('node_modules/@fontsource/readex-pro', 'vendor/font');
