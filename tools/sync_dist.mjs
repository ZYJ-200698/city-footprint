import { cp, rm } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const excludeRe = /[/\\](assets[/\\]geo[/\\]raw|_preview|A_single)/;
await rm(`${root}dist/assets/geo/raw`, { recursive: true, force: true });
await cp(`${root}src`, `${root}dist`, {
  recursive: true,
  filter: (src) => !excludeRe.test(src),
});
console.log('src 已同步到 dist');

