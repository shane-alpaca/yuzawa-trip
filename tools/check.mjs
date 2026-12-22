// node check.mjs <site folder>: catches the mistakes that break the page or mix up two trips.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm';
const dir = process.argv[2] || '.', err = [], warn = [];
const box = { window: {}, encodeURIComponent }; vm.runInNewContext(fs.readFileSync(path.join(dir, 'data.js'), 'utf8'), box);
const T = box.window.TRIP, colors = ['sky', 'lime', 'orange'], isUrl = u => /^https:\/\//.test(u);
for (const k of ['id', 'title', 'start', 'updated', 'todo', 'pack', 'hotels', 'days']) if (!T[k]) err.push(`缺少 ${k}`);
if (err.length) { console.log(err.join('\n')); process.exit(1); }
if (T.id === 'sample') warn.push('id 還是 sample');
const title = /<title>(.*?)<\/title>/.exec(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'))[1];
if (title !== T.title) err.push(`index.html 的 <title>「${title}」和 title「${T.title}」不同`);
if (!/^\d{4}-\d\d-\d\d$/.test(T.start)) err.push('start 要寫成 YYYY-MM-DD');
const [y, m, d0] = T.start.split('-').map(Number);
const steps = (w, a) => { if (!a || !a.length) return err.push(`${w} 沒有 steps`); a.forEach(s => { if (!s.n) err.push(`${w} 有一站沒有名稱`); if (s.map && !isUrl(s.map)) err.push(`${w}「${s.n}」地圖不是 https 網址`); }); };
const img = (w, i) => { if (i && !fs.existsSync(path.join(dir, 'maps', i + '.webp'))) err.push(`${w} 找不到 maps/${i}.webp`); };
T.days.forEach((d, i) => {
  const D = new Date(y, m - 1, d0 + i), want = `${D.getMonth() + 1}/${D.getDate()}`, dow = '日一二三四五六'[D.getDay()], w = `第 ${i + 1} 天`;
  if (d.date !== want || d.dow !== dow) err.push(`${w} 寫 ${d.date}（${d.dow}），應該是 ${want}（${dow}）`);
  if (d.id !== `d${i + 1}`) err.push(`${w} 的 id 應該是 d${i + 1}`);
  if (!d.wx || !d.wx.sky || !d.wx.t || !d.wx.wear) err.push(`${w} 的 wx 要有 sky、t、wear`);
  if (!colors.includes(d.color)) err.push(`${w} 的 color 要是 ${colors.join('/')}`);
  if (d.hotel != null && !T.hotels[d.hotel]) err.push(`${w} 的 hotel 編號不存在`);
  if (d.plans) {
    if (!d.plans[(T.current || {})[d.id]]) err.push(`${w} 的 current 沒有對到方案`);
    for (const [k, p] of Object.entries(d.plans)) { if (!(T.planInfo || {})[k]) err.push(`planInfo 缺少方案 ${k}`); steps(`${w} 方案 ${k}`, p.steps); img(`${w} 方案 ${k}`, p.img); }
  } else steps(w, d.steps);
  img(w, d.img);
});
T.hotels.forEach(h => { if (!colors.includes(h.color)) err.push(`住宿「${h.name}」缺少 color`); if (!isUrl(h.map)) err.push(`住宿「${h.name}」缺少地圖`); });
const names = T.todo.map(t => t[0]); if (new Set(names).size !== names.length) err.push('todo 有重複的項目名稱（打勾會連動）');
T.todo.forEach(t => { if (t[3] && !(T.guides || {})[t[3]]) err.push(`todo「${t[0]}」的說明 ${t[3]} 不存在`); });
const text = JSON.stringify(T);
for (const [re, what] of [[/訂單編號|訂位代號|確認碼|護照號碼/, '訂單或證件號碼'], [/\bNT\$ ?\d/, '付款金額'], [/example\.com/, '範例網址']]) if (re.test(text)) warn.push(`內容裡可能有${what}，公開前確認`);
warn.forEach(x => console.log('注意：' + x)); err.forEach(x => console.log('錯誤：' + x));
console.log(err.length ? `${err.length} 個錯誤` : `通過：${T.days.length} 天`); process.exit(err.length ? 1 : 0);
