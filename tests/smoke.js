#!/usr/bin/env node
/* Foil Proof Lab 冒煙測試：一鍵確認主要功能沒有壞掉。
   用法：cd tests && npm install && npx playwright install chromium && npm test
   參數：node smoke.js [要測的 html，預設 ../index.html] [--headed] [--only=名稱片段]
   結果：終端機列出每一項 ✓／✗；失敗時截圖存在 tests/out/。 */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

const args = process.argv.slice(2);
const HTML = path.resolve(__dirname, args.find(a => !a.startsWith('--')) || '../index.html');
const HEADED = args.includes('--headed');
const ONLY = (args.find(a => a.startsWith('--only=')) || '').slice(7);
const FIX = p => path.join(__dirname, 'fixtures', p);
const OUT = path.join(__dirname, 'out'); fs.mkdirSync(OUT, { recursive: true });
const NM = path.join(__dirname, 'node_modules');

/* 本機有 three／pdfjs-dist 就用本機的（不必連 CDN、比較快）；沒有就照常走網路 */
async function routeCDN(page) {
  const local = (pkg, ver) => page.route(new RegExp(`cdn\\.jsdelivr\\.net/npm/${pkg}@${ver.replace(/\./g, '\\.')}/(.*)`), async r => {
    const rel = r.request().url().match(new RegExp(`${pkg}@[^/]+/(.*)$`))[1].split('?')[0];
    const f = path.join(NM, pkg, rel);
    if (fs.existsSync(f)) r.fulfill({ path: f, contentType: 'application/javascript', headers: { 'Access-Control-Allow-Origin': '*' } }); else r.continue();
  });
  await local('three', '0.170.0'); await local('pdfjs-dist', '3.11.174'); await local('jszip', '3.10.1'); await local('utif', '3.1.0');
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort()); /* 字型不影響功能，略過加快測試 */
}

const results = []; let browser, srv, base;
async function newPage(opts = {}) {
  const ctx = opts.ctx || await browser.newContext({ viewport: { width: 1500, height: 950 }, colorScheme: 'dark', acceptDownloads: true });
  const page = await ctx.newPage(); page._errors = [];
  page.on('pageerror', e => page._errors.push(e.message));
  await routeCDN(page); await page.goto(base); await page.waitForTimeout(1500); return page;
}
const clickText = (page, t) => page.evaluate(t => { const b = [...document.querySelectorAll('button')].find(b => b.offsetParent && b.textContent.trim() === t); if (b) b.click(); return !!b; }, t);
const waitFor = async (page, fn, arg, ms = 30000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await page.evaluate(fn, arg)) return true; await page.waitForTimeout(400); } return false; };
const docNames = page => page.evaluate(() => (window.FP && FP.S && FP.S.docs || []).map(d => d.name));
const toast = page => page.evaluate(() => document.getElementById('toast').textContent);
async function openStudio(page) { await clickText(page, '攝影棚'); return waitFor(page, () => !!(window.ST3 && ST3.on && ST3.cards && ST3.cards.length), null, 90000); }
function assert(c, msg) { if (!c) throw new Error(msg); }

async function test(name, fn) {
  if (ONLY && !name.includes(ONLY)) return;
  const t0 = Date.now(); let page;
  try { page = await newPage(); await fn(page); assert(!page._errors.length, '頁面錯誤：' + page._errors.join(' / ')); const hid = await page.evaluate(() => (window.FP_ERRS || []).map(x => x.m)).catch(() => []); if (hid.length) console.log('      （略過的錯誤 ' + hid.length + '：' + hid.slice(0, 3).join('；') + '）'); results.push([true, name, Date.now() - t0]); console.log(`  ✓ ${name}  ${((Date.now() - t0) / 1000).toFixed(1)}s`); }
  catch (e) { results.push([false, name, Date.now() - t0, e.message]); console.log(`  ✗ ${name}\n      ${e.message}`); if (page) try { await page.screenshot({ path: path.join(OUT, name.replace(/[\\/:*?"<>| ]/g, '_') + '.png') }); } catch (x) {} }
  finally { if (page) await page.context().close(); }
}

(async () => {
  if (!fs.existsSync(HTML)) { console.error('找不到要測的檔案：' + HTML); process.exit(2); }
  const ROOTDIR = path.dirname(HTML), TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.js': 'application/javascript', '.png': 'image/png' };
  srv = http.createServer((q, s) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') u = '/' + path.basename(HTML); const f = path.join(ROOTDIR, path.normalize(u)); if (!f.startsWith(ROOTDIR) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.statusCode = 404; return s.end(); } s.setHeader('content-type', TYPES[path.extname(f)] || 'application/octet-stream'); s.end(fs.readFileSync(f)); }).listen(0); /* 線上版需要同資料夾的 swatch／i18n 檔案 */
  base = `http://localhost:${srv.address().port}/`;
  const linux = process.platform === 'linux';
  browser = await chromium.launch({ headless: !HEADED, args: linux ? ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : [] });
  console.log(`Foil Proof Lab 冒煙測試：${path.relative(process.cwd(), HTML)}\n`);

  await test('開頁沒有錯誤', async p => { assert(await p.evaluate(() => !!document.getElementById('btnExport')), '找不到匯出按鈕'); });

  await test('實拍紙紋與樣本卡資料載入', async p => {
    assert(await clickText(p, '燙箔金屬色'), '找不到範例卡按鈕');
    assert(await waitFor(p, () => document.querySelectorAll('#layerList > .layer[data-id]').length >= 10), '樣本卡沒有載入');
    await p.evaluate(() => FP_setLang('ja')); assert(await waitFor(p, () => [...document.querySelectorAll('button')].some(b => b.textContent.trim() === 'スタジオ'), null, 10000), '日文字典沒有載入');
  });

  await test('範例卡載入並建立效果圖層', async p => {
    assert(await clickText(p, '燙箔金屬色'), '找不到範例卡按鈕');
    assert(await waitFor(p, () => document.querySelectorAll('#layerList > .layer[data-id]').length >= 10), '效果圖層少於 10 個');
  });

  await test('三語切換並可還原', async p => {
    await clickText(p, '燙箔金屬色'); await p.waitForTimeout(3000);
    const han = () => p.evaluate(() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const el = n.parentElement; if (!el || !el.offsetParent || el.closest('script,style,#card,#cardBack,#card3d,#base,#fxs,#stage svg,[data-noi18n],.eh-n')) continue; if (/[\u4e00-\u9fff]/.test(n.nodeValue)) out.push(n.nodeValue.trim()); } return out; });
    await p.evaluate(() => FP_setLang('en')); await p.waitForTimeout(600);
    const left = await han(); assert(left.length === 0, '英文介面仍有中文：' + left.slice(0, 5).join('、'));
    await p.evaluate(() => FP_setLang('ja')); await p.waitForTimeout(400);
    await p.evaluate(() => FP_setLang('zh')); await p.waitForTimeout(400);
    assert(await p.evaluate(() => [...document.querySelectorAll('button')].some(b => b.textContent.trim() === '攝影棚')), '切回中文後沒有還原');
  });

  await test('SVG 匯入淨化', async p => {
    const ext = []; p.on('request', r => { if (/evil\.example/.test(r.url())) ext.push(r.url()); });
    await p.setInputFiles('#fpDrop input', FIX('evil.svg')); await p.waitForTimeout(3000);
    await p.evaluate(() => { const r = document.querySelector('.fp-row'); r && r.click(); }); await p.waitForTimeout(2000);
    const r = await p.evaluate(() => { const all = [...document.querySelectorAll('#card *,#base *,#cardBack *')]; return { pwn: window.__pwn || 0, on: all.filter(e => [...e.attributes].some(a => /^on/i.test(a.name))).length, js: all.filter(e => [...e.attributes].some(a => /javascript:/i.test(a.value))).length, fo: document.querySelectorAll('#card foreignObject,#base foreignObject').length }; });
    assert(!r.pwn && !r.on && !r.js && !r.fo && !ext.length, '仍有可執行內容或外部請求：' + JSON.stringify({ ...r, ext: ext.length }));
  });

  await test('AI 匯入並依圖層名稱建立效果', async p => {
    await p.setInputFiles('#fpDrop input', FIX('test-layers.ai'));
    assert(await waitFor(p, () => (FP.S.docs || []).length >= 1), '沒有建立檔案');
    assert(await waitFor(p, () => (FP.S.layers || []).length >= 3), '效果圖層太少');
  });

  await test('舊版 AI 顯示白話錯誤', async p => {
    await p.setInputFiles('#fpDrop input', FIX('legacy.ai')); await p.waitForTimeout(2500);
    assert(/PDF 相容/.test(await toast(p)), '錯誤訊息不對：' + await toast(p));
  });

  await test('多工作區域：同尺寸詢問、預設分頁', async p => {
    await p.setInputFiles('#fpDrop input', FIX('two-artboards.pdf'));
    assert(await waitFor(p, () => !!document.getElementById('aiImport')), '沒有出現匯入預覽');
    assert(await p.evaluate(() => document.querySelectorAll('#aiImport .ai-ab').length === 2 && document.querySelector('#aiImport [data-v=split]').classList.contains('on')), '預覽沒有列出 2 個工作區域或預設不是分檔');
    await p.click('#aiImportGo'); assert(await waitFor(p, () => (FP.S.docs || []).length === 2), '沒有分成 2 頁');
  });

  await test('多工作區域：合併為圖層（一區一層）', async p => {
    await p.setInputFiles('#fpDrop input', FIX('two-artboards.pdf'));
    assert(await waitFor(p, () => !!document.getElementById('aiImport')), '沒有出現匯入預覽');
    await p.click('#aiImport [data-v=merge]'); await p.click('#aiImportGo'); assert(await waitFor(p, () => (FP.S.docs || []).length === 1), '合併後不是 1 份檔案');
    await p.evaluate(() => { const r = document.querySelector('.fp-row'); r && r.click(); });
    assert(await waitFor(p, () => FP.S.layers.filter(l => /^工作區域 \d+$/.test(l.name)).length === 2), '不是每個工作區域各一層');
  });

  await test('拖放加入檔案（不取代）', async p => {
    await p.setInputFiles('#fpDrop input', FIX('test-layers.ai')); await waitFor(p, () => (FP.S.docs || []).length === 1);
    const b64 = fs.readFileSync(FIX('evil.svg')).toString('base64');
    await p.evaluate(b64 => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const dt = new DataTransfer(); dt.items.add(new File([bin], 'drop.svg', { type: 'image/svg+xml' })); document.getElementById('stage').dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true })); }, b64);
    assert(await waitFor(p, () => (FP.S.docs || []).length === 2), '拖放後檔案數不是 2：' + (await docNames(p)).join('、'));
  });

  await test('原始圖層刪除後可復原', async p => {
    await p.setInputFiles('#fpDrop input', FIX('test-layers.ai')); await waitFor(p, () => (FP.S.docs || []).length === 1);
    await p.evaluate(() => { const r = document.querySelector('.fp-row'); r && r.click(); }); await p.waitForTimeout(3000);
    await p.evaluate(() => document.querySelector('#lmSeg button[data-v="src"]').click()); await p.waitForTimeout(500);
    const count = () => p.evaluate(() => [...document.querySelectorAll('#tree .tn .tl')].filter(x => x.textContent !== 'g' && x.textContent !== 'svg').length);
    const n0 = await count(); await p.evaluate(() => document.querySelector('#tree .tn .tdel').click()); await p.waitForTimeout(3000);
    await p.evaluate(() => document.querySelector('#lmSeg button[data-v="src"]')?.click()); await p.waitForTimeout(400); const n1 = await count();
    await p.evaluate(() => document.getElementById('btnUndo').click()); await p.waitForTimeout(3000);
    await p.evaluate(() => document.querySelector('#lmSeg button[data-v="src"]')?.click()); await p.waitForTimeout(400); const n2 = await count();
    assert(n1 === n0 - 1 && n2 === n0, `圖層數 ${n0}→${n1}→${n2}`);
  });

  await test('攝影棚開啟、跨場景復原／重做', async p => {
    await clickText(p, '燙箔金屬色'); await p.waitForTimeout(3000);
    assert(await openStudio(p), '攝影棚沒有建立卡片');
    const sc = () => p.evaluate(() => (FP.S.scenes || []).length + '@' + FP.S.sceneI);
    await p.evaluate(() => document.querySelector('#sceneOutline [data-add="scene"]').click()); await p.waitForTimeout(300); const a = await sc(); /* 新增後馬上復原：場景操作要立刻記錄，不能等延遲存檔 */
    await p.evaluate(() => document.getElementById('btnUndo').click()); await p.waitForTimeout(2500); const u = await sc();
    await p.evaluate(() => document.getElementById('btnRedo').click()); await p.waitForTimeout(2500); const r = await sc();
    assert(a === '2@1' && u === '1@0' && r === '2@1', `場景 新增 ${a}／復原 ${u}／重做 ${r}`);
  });

  await test('攝影棚匯出 PNG', async p => {
    await clickText(p, '燙箔金屬色'); await p.waitForTimeout(3000); assert(await openStudio(p), '攝影棚沒有建立卡片');
    await p.evaluate(() => document.querySelector('#btnExport').click());
    assert(await waitFor(p, () => document.querySelector('#modal') && document.querySelector('#modal').classList.contains('on'), null, 120000), '匯出預覽沒有出現');
    const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 60000 }), p.evaluate(() => document.querySelector('#modalDl').click())]);
    const fp = await dl.path(); const sig = fs.readFileSync(fp).subarray(0, 8).toString('hex'); assert(sig === '89504e470d0a1a0a', '下載的不是 PNG（' + dl.suggestedFilename() + '）');
  });

  await test('外部檔案下載前先詢問', async p => {
    const f = path.join(OUT, 'share.json'); fs.writeFileSync(f, JSON.stringify({ app: 'foil-proof', v: 1, docs: [{ id: 'Dx', name: 'remote.svg', url: 'https://evil.example/a.svg' }] }));
    const ext = []; p.on('request', r => { if (/evil\.example/.test(r.url())) ext.push(r.url()); });
    await p.setInputFiles('#fileAdd', f);
    assert(await waitFor(p, () => { const m = document.querySelector('.modal.on[role=dialog] h2'); return m && /外部檔案/.test(m.textContent); }), '沒有詢問');
    await p.keyboard.press('Escape'); await p.waitForTimeout(800); assert(!ext.length, '拒絕後仍發出請求');
  });

  await test('重新整理後資料還在（含 localStorage 存不下）', async p => {
    await p.setInputFiles('#fpDrop input', FIX('test-layers.ai')); await waitFor(p, () => (FP.S.docs || []).length === 1);
    await p.evaluate(() => { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (String(v).length > 800) throw new DOMException('quota', 'QuotaExceededError'); return o.call(this, k, v); }; });
    await p.setInputFiles('#fileAdd', FIX('evil.svg')); await waitFor(p, () => (FP.S.docs || []).length === 2); await p.waitForTimeout(1000);
    await p.reload(); assert(await waitFor(p, () => window.FP && FP.S && (FP.S.docs || []).length === 2, null, 15000), '重新整理後只剩：' + (await docNames(p)).join('、'));
  });

  await test('CDN 檔案被竄改時拒絕執行（SRI）', async p => {
    await p.route(/pdfjs-dist@3\.11\.174\/legacy\/build\/pdf\.min\.js/, r => r.fulfill({ body: 'window.__tampered=1;', contentType: 'application/javascript', headers: { 'Access-Control-Allow-Origin': '*' } }));
    await p.setInputFiles('#fpDrop input', FIX('test-layers.ai')); await p.waitForTimeout(4000);
    assert(!(await p.evaluate(() => window.__tampered)), '被竄改的程式仍然執行了');
    assert((await p.evaluate(() => (FP.S.docs || []).length)) === 0, '竄改後仍讀進檔案');
    p._errors = p._errors.filter(m => !/integrity|PDF\.js/i.test(m));
  });

  await browser.close(); srv.close();
  const fail = results.filter(r => !r[0]);
  console.log(`\n${results.length - fail.length}／${results.length} 通過` + (fail.length ? `，失敗截圖在 ${path.relative(process.cwd(), OUT)}/` : ''));
  process.exit(fail.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
