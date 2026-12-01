// Build-time image tooling only. The Python runtime does not depend on Node.
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('@resvg/resvg-js');
const root = path.resolve(__dirname, '..');
for (const name of ['dpr-workflow', 'dpr-workflow.fr']) {
  const svg = fs.readFileSync(path.join(root, 'docs', 'assets', `${name}.svg`), 'utf8');
  const renderer = new Resvg(svg, { fitTo: { mode: 'width', value: 1600 }, font: { loadSystemFonts: true, defaultFontFamily: 'Arial' } });
  fs.writeFileSync(path.join(root, 'docs', 'assets', `${name}.png`), renderer.render().asPng());
  process.stdout.write(`${name}.png\n`);
}
