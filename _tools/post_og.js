// 문항 해설 대표 그림 (og:image, 2026-12-07 원장님): _tools/posts/*.json → og/p/<시험>-<번호>.jpg (1200×630 글자 카드)
// 쓰는 법: node _tools/post_og.js [--all]   (없는 그림만 만들어요. --all 은 전부 다시)
// 새 해설을 쓴 뒤 한 번 돌리고 그림도 함께 커밋해요. 그림이 없으면 build.py 가 og.png 를 그대로 써요. 정답은 넣지 않아요.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'), OUT = path.join(ROOT, 'og', 'p'), PD = path.join(__dirname, 'posts');
const font = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, 'fonts', f)).toString('base64');
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
function name(x) { // build.py s_name 과 같게: 고3 6·9월은 시행 연도(학년도 - 1)
  const a = x.split('-');
  if (a[0] === 'sn') return [a[1] + '학년도 수능', (a[1] - 1) + ' 수능'];
  const g = +a[1], y = +a[2], m = +a[3], yy = g === 3 && (m === 6 || m === 9) ? y - 1 : y;
  return [`${yy}년 ${m}월 고${g} 모의고사`, `${yy} 고${g} ${m}모`];
}
(async () => {
  const all = process.argv.includes('--all');
  const jobs = fs.readdirSync(PD).filter(f => f.endsWith('.json')).map(f => {
    const p = JSON.parse(fs.readFileSync(path.join(PD, f), 'utf8'));
    const no = p.n2 ? `${p.n}-${p.n2}` : `${p.n}`;
    return { p, no, out: path.join(OUT, `${p.exam}-${no}.jpg`) };
  }).filter(j => (j.p.subj || '영어') === '영어' && (all || !fs.existsSync(j.out)));
  if (!jobs.length) { console.log('새로 만들 그림 없음'); return; }
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const css = `@font-face{font-family:P;font-weight:800;src:url(${font('Pretendard-ExtraBold.woff2')})}@font-face{font-family:P;font-weight:500;src:url(${font('Pretendard-Medium.woff2')})}
*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;font-family:P,sans-serif;color:#fff;background:linear-gradient(105deg,#14233a 0%,#182c44 48%,#22426c 100%);padding:64px 76px;display:flex;flex-direction:column}
.t{font-weight:500;font-size:40px;color:#cfe0f3}.t b{font-weight:800;color:#ffe103;margin-left:14px;font-size:34px}
.h{font-weight:800;font-size:112px;line-height:1.12;margin-top:26px;letter-spacing:-2px}.h small{font-size:64px;font-weight:800;color:#ffe103;margin-left:10px}
.k{margin-top:26px;font-weight:800;font-size:50px;color:#fff}.s{margin-top:14px;font-weight:500;font-size:34px;color:#cfe0f3}
.f{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-weight:800;font-size:34px}.f span{font-weight:500;font-size:28px;color:#cfe0f3}`;
  for (const j of jobs) {
    const [nm, al] = name(j.p.exam), no = j.no.replace('-', '~');
    const type = j.p.qs && j.p.qs.length > 1 ? '장문 독해' : j.p.type;
    await pg.setContent(`<style>${css}</style><div class="t">${esc(nm)}<b>${esc(al)}</b></div><div class="h">영어 ${esc(no)}번<small>해설</small></div>
<div class="k">${esc(type)}</div><div class="s">정답 근거 · 오답 이유 · 구문 · 어휘</div><div class="f">리카수니 자료실<span>data.likasuni.com</span></div>`);
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: j.out, type: 'jpeg', quality: 82 });
  }
  await b.close();
  console.log('만든 그림', jobs.length);
})();
