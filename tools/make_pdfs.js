// Render the installation guide pages to PDF (assets/docs/). Needs a local server:
//   python3 -m http.server 8765   (from the repo root), then: node tools/make_pdfs.js
const { chromium } = require('playwright');
const path = require('path');
const pages = { en: 'installation-guide', nl: 'plaatsingsgids', fr: 'guide-de-pose' };
(async () => {
  const b = await chromium.launch();
  for (const [lang, slug] of Object.entries(pages)) {
    const p = await b.newPage();
    await p.goto(`http://localhost:8765/${lang}/${slug}.html`, { waitUntil: 'networkidle' });
    await p.emulateMedia({ media: 'print' });
    const out = path.join(__dirname, '..', 'assets', 'docs', `mava-${slug}-${lang}.pdf`);
    await p.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' },
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#77716a">MAVA Surface · mavasurface.com · <span class="pageNumber"></span>/<span class="totalPages"></span></div>' });
    console.log('pdf', out);
  }
  await b.close();
})();
