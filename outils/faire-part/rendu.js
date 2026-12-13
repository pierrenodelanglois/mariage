const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async () => {
  const px = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch({ proxy: px ? { server: px } : undefined, args: ['--ignore-certificate-errors', '--allow-file-access-from-files'] });
  const pg = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2, ignoreHTTPSErrors: true });
  await pg.goto('file://' + __dirname + '/impression.html', { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  console.log('polices:', await pg.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(', ')));
  const secs = await pg.$$('.feuille');
  for (let i = 0; i < secs.length; i++) await secs[i].screenshot({ path: __dirname + '/apercu-' + (i + 1) + '.png' });
  await pg.pdf({ path: __dirname + '/faire-part-marine-pierre.pdf', preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
