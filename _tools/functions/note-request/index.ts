// 분석노트 요청: 카카오 로그인 회원, 하루 모의고사 1개 · 부교재 1개 (한국 시간 기준) + 워크북 문법 1개 · 어휘 1개 (kind 'wb') + 학원문법자료 1개 (kind 'acad') = 워크북 메뉴 하루 최대 3개 (2026-12-01 원장님) + 순차 단어학습 1개 (kind 'seq', 2026-12-06) + 난이도별 모의고사 1개 (kind 'lvl', 2026-12-09)
// 구글드라이브 분석노트 폴더에서 파일을 찾아 24시간짜리 링크를 만들고 카카오톡 '나에게 보내기'로 전송
// 파일이 없으면 'missing'으로 기록 → 관리자 페이지에 알림
import { createClient } from 'npm:@supabase/supabase-js@2';

const LINK_HOURS = 24;
const LIMIT: Record<string, number> = { moe: 1, book: 1, wb: 1, acad: 1, seq: 1, lvl: 1 }; // 하루에 받을 수 있는 개수 (lib.js NOTE_LIMIT·WB_LIMIT 와 같게)
const LIMIT_MSG: Record<string, string> = { moe: '모의고사 분석노트는 하루 1개', book: '부교재 분석노트는 하루 1개', wb: '워크북은 문법·어휘 각각 하루 1개', acad: '학원문법자료는 하루 1개', seq: '순차 단어학습은 하루 1개', lvl: '난이도별 모의고사는 하루 1개' }; // 워크북은 문법 1개 · 어휘 1개를 따로 셈 (2026-12-01 원장님, 학원문법자료 1개와 합쳐 하루 3개)
// 문법 워크북 (2026-11-29 원장님): 드라이브 비공개 '기타자료/문법 워크북' 폴더의 '<이름>_워크북.pdf' 를 찾아 24시간 링크로 카톡 발송
// 자료실 페이지 /workbook/<slug>/ 의 data-wb 값 = 파일 이름에서 '_워크북.pdf' 를 뺀 부분 (build.py _tools/workbooks/*.json 의 stem)
const WB_FOLDER = '문법 워크북';
const VOCAB_FOLDER = '어휘 워크북'; // 어휘 워크북은 '기타자료/어휘 워크북' (2026-11-30 원장님: 폴더 나눔)
const TR_FOLDER = '번역 워크북'; // 번역 워크북 (2026-12-08 원장님): '기타자료/번역 워크북/번역_…_워크북.pdf', 하루 1개 따로
const PR_FOLDER = '전치사 워크북'; // 전치사 워크북 (2026-12-11 원장님): '기타자료/전치사 워크북/전치사_…_워크북.pdf', 하루 1개 따로
// 파일 이름 앞부분으로 종류: '어휘_' 어휘 · '번역_' 번역 · '전치사_' 전치사 · 나머지 문법
const wbKind = (stem: string) => stem.startsWith('어휘_') ? '어휘 워크북' : stem.startsWith('번역_') ? '번역 워크북' : stem.startsWith('전치사_') ? '전치사 워크북' : '문법 워크북';
const wbLabel = (stem: string) => { const k = wbKind(stem); return `${k} ${(k === '문법 워크북' ? stem : stem.replace(/^[^_]+_/, '')).replace(/_/g, ' ')}`; };
const ORIGINS = ['https://data.likasuni.com', 'http://localhost:8765'];
// 부교재 목록 → 단위(강/회). 이름의 각 단어가 드라이브 폴더 이름에 들어가야 함 (lib.js NOTE_BOOK_CFG 와 같게)
const BOOKS: Record<string, string> = { '수능특강 라이트': '강', '리딩파워 기본': '강', '리딩파워 완성': '강', '올림포스 영어독해 기본1': '강', '하루 6개 1등급 모의고사 고1': '회', '하루 6개 1등급 모의고사 고2': '회', '올림포스 전국연합학력평가 기출문제집 고1': '강', '올림포스 전국연합학력평가 기출문제집 고2': '강' };
// 번호 0(1번 앞) 이름: 수능특강 라이트는 Gateway, 아래 교재는 예시문제 (lib.js zeroName 과 같게)
const ZERO: Record<string, string> = { '리딩파워 기본': '예시문제', '리딩파워 완성': '예시문제', '올림포스 영어독해 기본1': '예시문제', '올림포스 전국연합학력평가 기출문제집 고1': '예시문제', '올림포스 전국연합학력평가 기출문제집 고2': '예시문제' };

const cors = (req: Request) => {
  const o = req.headers.get('origin') || '';
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) ? o : ORIGINS[0],
    'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Vary': 'Origin',
  };
};
const reply = (req: Request, status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors(req), 'Content-Type': 'application/json' } });

// 공개 폴더 목록 읽기 (하위 폴더 포함, 5분 캐시)
type Entry = { id: string; name: string; path: string[] };
let cache: { at: number; root: string; files: Entry[] } | null = null;
const unescape = (t: string) => t.replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
async function listFolder(id: string) {
  const html = await (await fetch(`https://drive.google.com/embeddedfolderview?id=${id}`)).text();
  const out: { id: string; name: string; folder: boolean }[] = [];
  const re = /<div class="flip-entry" id="entry-([\w-]+)"[\s\S]*?<a href="([^"]+)"[\s\S]*?<div class="flip-entry-title">([^<]*)<\/div>/g;
  let m;
  while ((m = re.exec(html))) out.push({ id: m[1], name: unescape(m[3]).trim(), folder: m[2].includes('/folders/') });
  return out;
}
// 분석노트 폴더는 비공개 → 원장님 계정의 Apps Script(gas_url, 비밀키 gas_key)로 목록을 받음. 설정 전이면 공개 폴더 방식
async function listTree(root: string, db?: any): Promise<Entry[]> {
  if (cache && cache.root === root && Date.now() - cache.at < 5 * 60e3) return cache.files;
  if (db) {
    const { data: g } = await db.from('private_config').select('k,v').in('k', ['gas_url', 'gas_key']);
    const url = g?.find((x: any) => x.k === 'gas_url')?.v, key = g?.find((x: any) => x.k === 'gas_key')?.v;
    if (url && key) {
      const j = await (await fetch(`${url}?action=list&key=${encodeURIComponent(key)}`)).json().catch(() => null);
      if (j?.files) { // 맨 앞 폴더 이름(모의고사 분석노트/부교재 분석노트)은 빼서 예전 목록과 같은 모양으로
        const files = j.files.map((f: any) => ({ id: f.id, name: f.name, path: f.path.slice(1) }));
        cache = { at: Date.now(), root, files }; return files;
      }
      console.log('gas list fail');
    }
  }
  const files: Entry[] = [];
  const queue = root.split(',').map((x) => x.trim()).filter(Boolean).map((id) => ({ id, path: [] as string[] }));
  let seen = 0;
  while (queue.length && seen < 200) {
    const batch = queue.splice(0, 10); seen += batch.length;
    const lists = await Promise.all(batch.map((f) => listFolder(f.id).catch(() => [])));
    lists.forEach((l, i) => {
      for (const e of l) e.folder ? queue.push({ id: e.id, path: [...batch[i].path, e.name] }) : files.push({ id: e.id, name: e.name, path: batch[i].path });
    });
  }
  cache = { at: Date.now(), root, files };
  return files;
}
// 파일 이름에 번호가 있는지: '30번', '41-42번', 또는 이름 자체가 '30.pdf', '41-42.pdf'
function hasNum(name: string, n: number) {
  if (n === 0) return /gateway|게이트웨이|예시|예제/i.test(name); // 부교재 Gateway·예시문제
  const re = /(\d+)\s*(?:[-~]\s*(\d+))?\s*번/g;
  let m;
  while ((m = re.exec(name))) { const a = +m[1], b = m[2] ? +m[2] : a; if (n >= a && n <= b) return true; }
  const bare = name.match(/^(\d+)\s*(?:[-~]\s*(\d+))?\s*\.pdf$/i);
  if (bare) { const a = +bare[1], b = bare[2] ? +bare[2] : a; return n >= a && n <= b; }
  return false;
}
// 모의고사 회차: 파일 이름(2026-09_고1_…) 또는 폴더 이름(2026년 9월 고1)에서 읽음
function moeKey(f: Entry): number[] | null {
  let m = f.name.match(/^(\d{4})-(\d{2})_고(\d)/);
  if (m) return [+m[1], +m[2], +m[3]];
  for (const p of [...f.path].reverse()) {
    m = p.match(/(\d{4})\s*년\s*(\d{1,2})\s*월\s*고\s*(\d)/);
    if (m) return [+m[1], +m[2], +m[3]];
    m = p.match(/(\d{4})\s*학년도\s*수능/); // 수능 = [학년도, 0, 3] (폴더 '수능 모의고사/2027학년도 수능', 2026-11-20~)
    if (m) return [+m[1], 0, 3];
  }
  return null;
}

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// 요청 → 라벨·검색 조건
type Spec = { kind: string; label: string; query: any; words: RegExp[]; unitRe: RegExp; n: number };
function makeSpec(b: any): Spec | { error: string } {
  const n = Number(b.n);
  if (b.kind === 'moe') {
    const y = Number(b.y), m = Number(b.m), g = Number(b.g);
    if (!(y >= 2015 && y <= 2030 && m >= 0 && m <= 12 && g >= 1 && g <= 3) || (m === 0 && g !== 3)) return { error: '회차를 확인해 주세요.' };
    // m = 0 은 수능 (y = 학년도, 2026-11-20~)
    if (m === 0) return { kind: 'moe', label: `${y}학년도 수능 영어 ${n}번 분석노트`, query: { y, m, g, n }, words: [], unitRe: /$^/, n };
    return { kind: 'moe', label: `${y}년 ${m}월 고${g} 영어 모의고사 ${n}번 분석노트`, query: { y, m, g, n }, words: [], unitRe: /$^/, n };
  }
  if (b.kind === 'book') {
    const book = String(b.book || ''), unit = Number(b.unit);
    if (!BOOKS[book] || !(unit >= 1 && unit <= 60)) return { error: '교재와 강을 확인해 주세요.' };
    return { kind: 'book', label: `${book} ${unit}${BOOKS[book]} ${n === 0 ? (ZERO[book] || 'Gateway') : n + '번'} 분석노트`, query: { book, unit, n },
      words: book.split(/\s+/).map((w) => new RegExp(esc(w))), unitRe: new RegExp(`(^|\\D)${unit}\\s*${BOOKS[book]}`), n };
  }
  return { error: '요청 종류를 확인해 주세요.' };
}
function findFiles(all: Entry[], sp: Spec) {
  const { n, query } = sp;
  return all.filter((f) => {
    if (!/\.pdf$/i.test(f.name) || /문제|정답|해설|듣기/.test(f.name)) return false;
    if (sp.kind === 'moe') { const k = moeKey(f); return hasNum(f.name, n) && !!k && k[0] === query.y && k[1] === query.m && k[2] === query.g; }
    const full = [...f.path, f.name].join(' ');
    if (!sp.words.every((re) => re.test(full))) return false;
    // 부교재 파일 이름 '강-번호.pdf' (0 = Gateway·예시문제) 예: 1-0.pdf, 20-3.pdf
    const ku = f.name.match(/^(\d+)\s*-\s*(\d+)\s*\.pdf$/i);
    if (ku) return +ku[1] === query.unit && +ku[2] === n;
    return hasNum(f.name, n) && sp.unitRe.test(full); // 또는 '1강' 폴더 안 '1.pdf', 'gateway.pdf'
  });
}

// 카카오 '카톡 메시지 받기'(talk_message) 동의 여부: true/false, 확인 못 하면 null
// 토큰은 화면이 보낸 것(방금 로그인) → 없으면 서버에 저장된 토큰(만료 전일 때만)
async function talkScope(db: any, uid: string, token?: string): Promise<boolean | null> {
  if (!token) {
    const { data: tk } = await db.from('kakao_tokens').select('access_token,access_expires').eq('user_id', uid).maybeSingle();
    if (tk?.access_token && tk.access_expires && new Date(tk.access_expires).getTime() > Date.now() + 60e3) token = tk.access_token;
  }
  if (!token) return null;
  const r = await fetch('https://kapi.kakao.com/v2/user/scopes', { headers: { Authorization: `Bearer ${token}` } }).catch(() => null);
  if (!r?.ok) return null;
  const j = await r.json().catch(() => ({}));
  const sc = (j.scopes || []).find((x: any) => x.id === 'talk_message');
  return sc ? !!sc.agreed : null;
}
const NO_CONSENT_NOTE = ' (카톡 받기 동의가 꺼져 있어서 완성돼도 카톡으로는 못 보내요. 완성되면 자료실에 로그인해서 받아 주세요.)';

// 오늘(한국 시간 자정) 시작 시각
function dayStartIso() {
  const kst = new Date(Date.now() + 9 * 3600e3);
  return new Date(Date.UTC(kst.getUTCFullYear(), kst.getUTCMonth(), kst.getUTCDate()) - 9 * 3600e3).toISOString();
}

// 오늘(한국 시간) 받은 개수: 종류별
async function todayCounts(db: any, uid: string) {
  const dayStart = dayStartIso();
  const { data } = await db.from('note_orders').select('kind').eq('user_id', uid).eq('status', 'sent').gte('created_at', dayStart);
  const c: Record<string, number> = { moe: 0, book: 0, wb: 0, acad: 0, seq: 0, lvl: 0 };
  for (const r of data || []) c[r.kind] = (c[r.kind] || 0) + 1;
  return c;
}

// 워크북 받기: 문법 하루 1개 · 어휘 하루 1개 (2026-12-01 원장님, 전엔 2개씩). 같은 워크북을 오늘 다시 받는 건 세지 않음. 파일이 없으면 기록 없이 안내만
// 요청해서 만든 워크북의 자동 카톡(query.auto, note-deliver)은 세지 않음. DB 트리거 note_orders_wb_daily 도 같은 규칙으로 최종 확인
async function workbook(req: Request, db: any, user: any, name: string, b: any) {
  const stem = String(b.wb || '').normalize('NFC').trim();
  if (!/^[\w가-힣.-]{2,80}$/.test(stem)) return reply(req, 400, { error: '워크북을 확인해 주세요.' });
  // 어휘 워크북(2026-11-30~): 파일 이름이 '어휘_' 로 시작 → 카톡·기록 이름도 '어휘 워크북 …' (같은 폴더·같은 하루 한도)
  const label = wbLabel(stem);
  const { data: got } = await db.from('note_orders').select('label,query').eq('user_id', user.id).eq('kind', 'wb').eq('status', 'sent').gte('created_at', dayStartIso());
  const kindName = wbKind(stem); // 문법·어휘·번역 따로 하루 1개씩 (2026-12-01 원장님, 번역 2026-12-08)
  const labels = new Set((got || []).filter((r: any) => !r.query?.auto).map((r: any) => r.label).filter((l: string) => String(l).startsWith(kindName)));
  if (!labels.has(label) && labels.size >= LIMIT.wb) return reply(req, 429, { error: `${kindName}은 하루 ${LIMIT.wb}개까지 받을 수 있어요 (문법·어휘·번역·전치사·학원문법자료 각각 ${LIMIT.wb}개씩). 오늘 받은 워크북은 다시 받을 수 있어요.` });
  const { data: g } = await db.from('private_config').select('k,v').in('k', ['gas_url', 'gas_key']);
  const url = g?.find((x: any) => x.k === 'gas_url')?.v, key = g?.find((x: any) => x.k === 'gas_key')?.v;
  if (!url || !key) return reply(req, 503, { error: '자료 연결 준비 중이에요. 잠시 후 다시 시도해 주세요.' });
  const j = await (await fetch(`${url}?action=list&scope=etc&key=${encodeURIComponent(key)}`)).json().catch(() => null);
  const want = `${stem}_워크북.pdf`;
  const f = (j?.files || []).find((x: any) => String(x.name).normalize('NFC') === want && (x.path || []).some((p: string) => [WB_FOLDER, VOCAB_FOLDER, TR_FOLDER, PR_FOLDER].includes(String(p).normalize('NFC'))));
  if (!f) return reply(req, 404, { error: '이 워크북 파일은 아직 준비 중이에요. 조금 뒤에 다시 눌러 주세요.' });

  const token = Array.from(crypto.getRandomValues(new Uint8Array(16))).map((x) => x.toString(16).padStart(2, '0')).join('');
  const expires = new Date(Date.now() + LINK_HOURS * 3600e3);
  const link = `https://data.likasuni.com/get/?t=${token}`;
  // 먼저 기록 (트리거가 하루 한도를 최종 확인) → 통과한 뒤에만 카톡 발송
  const { error: insErr } = await db.from('note_orders').insert({
    user_id: user.id, author_name: name, kind: 'wb', label, query: { wb: stem }, status: 'sent',
    drive_id: f.id, file_name: [...(f.path || []), f.name].join('/'), link_token: token, expires_at: expires.toISOString(), kakao_sent: false,
  });
  if (insErr) {
    if (String(insErr.message || '').includes('wb_daily_limit')) return reply(req, 429, { error: `${kindName}은 하루 ${LIMIT.wb}개까지 받을 수 있어요. 새 워크북은 내일 받아 주세요.` });
    console.log('wb insert fail', insErr.message);
    return reply(req, 500, { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' });
  }
  let kakao = false, kakaoError = '';
  if (b.kakao_token) {
    const until = new Date(expires.getTime() + 9 * 3600e3).toISOString().slice(5, 16).replace('-', '/').replace('T', ' ');
    const template = { object_type: 'text', text: `[리카수니 자료실]\n📗 ${label}\n\n👉 ${link}\n링크는 ${until}까지(24시간) 열 수 있어요.`, // 주소를 글자로도 (버튼이 안 보이는 휴대폰, 2026-11-30)
      link: { web_url: link, mobile_web_url: link }, button_title: '워크북 받기' };
    const k = await fetch('https://kapi.kakao.com/v2/api/talk/memo/default/send', {
      method: 'POST',
      headers: { Authorization: `Bearer ${b.kakao_token}`, 'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8' },
      body: new URLSearchParams({ template_object: JSON.stringify(template) }),
    });
    kakao = k.ok;
    if (!k.ok) { kakaoError = await k.text(); console.log('kakao send fail (wb)', k.status, kakaoError); }
  }
  if (kakao) await db.from('note_orders').update({ kakao_sent: true }).eq('link_token', token);
  // 요청해 둔 워크북(완성됨)을 직접 받으면 그 요청은 끝 (내 자료함 '받을 수 있어요'에서 빠짐)
  await db.from('note_orders').update({ status: 'done' }).eq('user_id', user.id).eq('kind', 'wb').in('status', ['missing', 'resolved']).eq('query->>wb', stem);
  const used = labels.has(label) ? labels.size : labels.size + 1;
  return reply(req, 200, { ok: true, label, link, left: { wb: Math.max(0, LIMIT.wb - used) }, expires_at: expires.toISOString(), kakao,
    kakao_scope: kakaoError.includes('insufficient') || kakaoError.includes('-402') });
}

// 학원문법자료 받기 (2026-12-01 원장님, 자료실 /academy/): 카카오 회원 하루 1개. 자료 1개 = PDF 여러 개(시험지·정답)
// 목록은 자료실이 공개하는 /academy/list.json (빌드가 _tools/academy/materials.json 에서 만듦, 파일 이름만 — 드라이브 id 는 없음)
// PDF 는 드라이브 비공개 '기타자료/학원문법자료' 폴더에서 이름으로 찾음 (워크북과 같은 Apps Script list&scope=etc 통로)
// 하루 1개는 여기서 먼저 확인하고, 동시에 눌러도 뚫리지 않게 DB 트리거 note_orders_acad_daily 가 insert 를 최종으로 막음
const ACAD_FOLDER = '학원문법자료';
let acadCache: { at: number; list: any[] } | null = null;
async function academy(req: Request, db: any, user: any, name: string, b: any) {
  const mat = String(b.mat || '').trim();
  if (!/^[a-z0-9-]{2,60}$/.test(mat)) return reply(req, 400, { error: '자료를 확인해 주세요.' });
  if (!acadCache || Date.now() - acadCache.at > 5 * 60e3) {
    const j = await (await fetch('https://data.likasuni.com/academy/list.json', { cache: 'no-store' })).json().catch(() => null);
    if (Array.isArray(j)) acadCache = { at: Date.now(), list: j };
  }
  const m = (acadCache?.list || []).find((x: any) => x.id === mat);
  if (!m || !Array.isArray(m.files) || !m.files.length) return reply(req, 404, { error: '이 자료는 아직 준비 중이에요. 조금 뒤에 다시 눌러 주세요.' });
  const label = `학원문법자료 ${String(m.name).slice(0, 40)}`;
  // 오늘(한국 시간) 이미 다른 자료를 받았으면 막음. 같은 자료를 다시 받는 건 세지 않음
  const { data: got } = await db.from('note_orders').select('query').eq('user_id', user.id).eq('kind', 'acad').eq('status', 'sent').gte('created_at', dayStartIso());
  const mats = new Set((got || []).map((r: any) => r.query?.mat).filter(Boolean));
  if (!mats.has(mat) && mats.size >= LIMIT.acad) return reply(req, 429, { error: `학원문법자료는 하루 ${LIMIT.acad}개까지 받을 수 있어요. 오늘 받은 자료는 다시 받을 수 있고, 새 자료는 내일 받아 주세요.` });
  const { data: g } = await db.from('private_config').select('k,v').in('k', ['gas_url', 'gas_key']);
  const url = g?.find((x: any) => x.k === 'gas_url')?.v, key = g?.find((x: any) => x.k === 'gas_key')?.v;
  if (!url || !key) return reply(req, 503, { error: '자료 연결 준비 중이에요. 잠시 후 다시 시도해 주세요.' });
  const j = await (await fetch(`${url}?action=list&scope=etc&key=${encodeURIComponent(key)}`)).json().catch(() => null);
  const inFolder = (x: any) => (x.path || []).some((p: string) => String(p).normalize('NFC') === ACAD_FOLDER);
  const found = m.files.map((f: any) => ({ part: String(f.part).slice(0, 10), drive: (j?.files || []).find((x: any) => String(x.name).normalize('NFC') === String(f.file).normalize('NFC') && inFolder(x)) }));
  if (found.some((f: any) => !f.drive)) return reply(req, 404, { error: '이 자료 파일은 아직 준비 중이에요. 조금 뒤에 다시 눌러 주세요.' });

  const expires = new Date(Date.now() + LINK_HOURS * 3600e3);
  const rows = found.map((f: any) => {
    const token = Array.from(crypto.getRandomValues(new Uint8Array(16))).map((x) => x.toString(16).padStart(2, '0')).join('');
    return { part: f.part, link: `https://data.likasuni.com/get/?t=${token}`, row: {
      user_id: user.id, author_name: name, kind: 'acad', label: `${label} (${f.part})`, query: { mat, part: f.part }, status: 'sent',
      drive_id: f.drive.id, file_name: [...(f.drive.path || []), f.drive.name].join('/'), link_token: token, expires_at: expires.toISOString(), kakao_sent: false } };
  });
  // 먼저 기록 (트리거가 하루 1개를 최종 확인) → 통과한 뒤에만 카톡 발송
  const { error: insErr } = await db.from('note_orders').insert(rows.map((r: any) => r.row));
  if (insErr) {
    if (String(insErr.message || '').includes('acad_daily_limit')) return reply(req, 429, { error: `학원문법자료는 하루 ${LIMIT.acad}개까지 받을 수 있어요. 새 자료는 내일 받아 주세요.` });
    console.log('acad insert fail', insErr.message);
    return reply(req, 500, { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' });
  }
  let kakao = false, kakaoError = '';
  if (b.kakao_token) {
    const until = new Date(expires.getTime() + 9 * 3600e3).toISOString().slice(5, 16).replace('-', '/').replace('T', ' ');
    // 카톡 본문은 200자 이내라 파일(시험지·정답)마다 한 통씩. 링크 주소를 글자로도 넣음 (버튼이 안 보이는 휴대폰, 2026-11-30)
    kakao = true;
    for (const r of rows) {
      const template = { object_type: 'text', text: `[리카수니 자료실]\n${r.row.label}\n\n👉 ${r.link}\n링크는 ${until}까지(24시간) 열 수 있어요.`.slice(0, 200),
        link: { web_url: r.link, mobile_web_url: r.link }, button_title: `${r.part} 받기` };
      const k = await fetch('https://kapi.kakao.com/v2/api/talk/memo/default/send', {
        method: 'POST',
        headers: { Authorization: `Bearer ${b.kakao_token}`, 'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8' },
        body: new URLSearchParams({ template_object: JSON.stringify(template) }),
      });
      if (k.ok) await db.from('note_orders').update({ kakao_sent: true }).eq('link_token', r.row.link_token);
      else { kakao = false; kakaoError = await k.text(); console.log('kakao send fail (acad)', k.status, kakaoError); break; }
    }
  }
  return reply(req, 200, { ok: true, label, links: rows.map((r: any) => ({ part: r.part, link: r.link })), left: { acad: mats.has(mat) || mats.size ? 0 : LIMIT.acad - 1 },
    expires_at: expires.toISOString(), kakao, kakao_scope: kakaoError.includes('insufficient') || kakaoError.includes('-402') });
}

// 순차 단어학습 받기 (2026-12-06 원장님, kind 'seq'): 모의고사 18→45번 순서 단어학습 + 파트별 테스트 PDF (회차마다 1개, 2022~2026년 고1·고2·고3)
// 난이도별 모의고사 받기 (2026-12-09 원장님, kind 'lvl'): 한 회차 독해 문항을 상·중·하로 나눈 문제지(답 정리표·정답 포함), 회차마다 3개. 같은 통로·같은 규칙
// 카카오 회원 하루 1개씩 (종류마다 따로, 분석노트·워크북과도 따로). 바로 카톡 발송 (만들 필요 없음). 목록은 자료실 /words/seq.json · /levels/list.json (빌드가 _tools/seqwords.json 에서 만듦, 파일 이름만)
// PDF 는 드라이브 비공개 '기타자료/모의고사 단어 워크북(요청)/…' · '기타자료/모의고사 난이도 시험지(요청)/<연도> 하중상 분할 모의고사/' 에서 이름으로 찾음. y·m 은 자료실 화면 표기(시행 연도·월) 그대로
// 하루 1개는 여기서 먼저 보고, 동시에 눌러도 뚫리지 않게 DB 트리거 note_orders_seq_daily(seq·lvl) 가 insert 를 최종으로 막음
const SEQ_KINDS: Record<string, any> = {
  seq: { folder: '모의고사 단어 워크북(요청)', list: 'https://data.likasuni.com/words/seq.json', name: '순차 단어학습', topic: '순차 단어학습은', btn: '단어학습 받기' },
  lvl: { folder: '모의고사 난이도 시험지(요청)', list: 'https://data.likasuni.com/levels/list.json', name: '난이도별 모의고사', topic: '난이도별 모의고사는', btn: '시험지 받기' },
};
const seqCache: Record<string, { at: number; list: any[] }> = {};
async function seqWords(req: Request, db: any, user: any, name: string, b: any) {
  const kind = b.kind === 'lvl' ? 'lvl' : 'seq', K = SEQ_KINDS[kind];
  const y = Number(b.y), m = Number(b.m), g = Number(b.g), lv = kind === 'lvl' ? String(b.lv || '') : '';
  if (!(y >= 2015 && y <= 2035 && m >= 1 && m <= 12 && g >= 1 && g <= 3)) return reply(req, 400, { error: '회차를 확인해 주세요.' });
  if (kind === 'lvl' && !['상', '중', '하'].includes(lv)) return reply(req, 400, { error: '난이도(상·중·하)를 골라 주세요.' });
  const c = seqCache[kind];
  if (!c || Date.now() - c.at > 5 * 60e3) {
    const j = await (await fetch(K.list, { cache: 'no-store' })).json().catch(() => null);
    if (Array.isArray(j)) seqCache[kind] = { at: Date.now(), list: j };
  }
  const it = (seqCache[kind]?.list || []).find((x: any) => x.y === y && x.m === m && x.g === g);
  const file = kind === 'lvl' ? it?.files?.[lv] : it?.file;
  if (!it || !file) return reply(req, 404, { error: `이 회차 ${K.topic} 아직 없어요. 2022~2026년 회차만 있어요.` });
  const label = `${y}년 ${m}월 고${g} ${K.name}` + (lv ? ` ${lv}` : '');
  const { data: got } = await db.from('note_orders').select('label').eq('user_id', user.id).eq('kind', kind).eq('status', 'sent').gte('created_at', dayStartIso());
  const labels = new Set((got || []).map((r: any) => r.label));
  if (!labels.has(label) && labels.size >= LIMIT[kind]) return reply(req, 429, { error: `${K.topic} 하루 ${LIMIT[kind]}개까지 받을 수 있어요. 오늘 받은 자료는 다시 받을 수 있고, 다른 자료는 내일 받아 주세요.` });
  const { data: gc } = await db.from('private_config').select('k,v').in('k', ['gas_url', 'gas_key']);
  const url = gc?.find((x: any) => x.k === 'gas_url')?.v, key = gc?.find((x: any) => x.k === 'gas_key')?.v;
  if (!url || !key) return reply(req, 503, { error: '자료 연결 준비 중이에요. 잠시 후 다시 시도해 주세요.' });
  const j = await (await fetch(`${url}?action=list&scope=etc&key=${encodeURIComponent(key)}`)).json().catch(() => null);
  const want = String(file).normalize('NFC');
  const f = (j?.files || []).find((x: any) => String(x.name).normalize('NFC') === want && (x.path || []).some((p: string) => String(p).normalize('NFC') === K.folder));
  if (!f) return reply(req, 404, { error: '이 회차 파일은 아직 준비 중이에요. 조금 뒤에 다시 눌러 주세요.' });

  const token = Array.from(crypto.getRandomValues(new Uint8Array(16))).map((x) => x.toString(16).padStart(2, '0')).join('');
  const expires = new Date(Date.now() + LINK_HOURS * 3600e3);
  const link = `https://data.likasuni.com/get/?t=${token}`;
  const { error: insErr } = await db.from('note_orders').insert({
    user_id: user.id, author_name: name, kind, label, query: lv ? { y, m, g, lv } : { y, m, g }, status: 'sent',
    drive_id: f.id, file_name: [...(f.path || []), f.name].join('/'), link_token: token, expires_at: expires.toISOString(), kakao_sent: false,
  });
  if (insErr) {
    if (String(insErr.message || '').includes('seq_daily_limit')) return reply(req, 429, { error: `${K.topic} 하루 ${LIMIT[kind]}개까지 받을 수 있어요. 다른 자료는 내일 받아 주세요.` });
    console.log(kind + ' insert fail', insErr.message);
    return reply(req, 500, { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' });
  }
  let kakao = false, kakaoError = '';
  if (b.kakao_token) {
    const until = new Date(expires.getTime() + 9 * 3600e3).toISOString().slice(5, 16).replace('-', '/').replace('T', ' ');
    const template = { object_type: 'text', text: `[리카수니 자료실]\n${label}\n\n👉 ${link}\n링크는 ${until}까지(24시간) 열 수 있어요.`.slice(0, 200),
      link: { web_url: link, mobile_web_url: link }, button_title: K.btn };
    const k = await fetch('https://kapi.kakao.com/v2/api/talk/memo/default/send', {
      method: 'POST',
      headers: { Authorization: `Bearer ${b.kakao_token}`, 'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8' },
      body: new URLSearchParams({ template_object: JSON.stringify(template) }),
    });
    kakao = k.ok;
    if (!k.ok) { kakaoError = await k.text(); console.log('kakao send fail (' + kind + ')', k.status, kakaoError); }
  }
  if (kakao) await db.from('note_orders').update({ kakao_sent: true }).eq('link_token', token);
  const used = labels.has(label) ? labels.size : labels.size + 1;
  return reply(req, 200, { ok: true, label, link, left: { [kind]: Math.max(0, LIMIT[kind] - used) }, expires_at: expires.toISOString(), kakao,
    kakao_scope: kakaoError.includes('insufficient') || kakaoError.includes('-402') });
}

// 워크북 만들어 주세요 요청 (2026-11-30 원장님): 회원이 원하는 문법·단어를 쓰면 note_orders(kind 'wb', status missing, query {req, cat, topic})로 남김
// → 이 Mac 예약 작업 workbook-requests 가 하루 2번 만들어 자료실에 올리고 query.wb(파일 이름)를 채워 resolved 로 → note-deliver 가 카톡 발송. 하루 문법 1개·어휘 1개
async function wbAsk(req: Request, db: any, user: any, name: string, b: any) {
  const cat = b.cat === 'vocab' ? 'vocab' : 'grammar';
  const topic = String(b.topic || '').replace(/\s+/g, ' ').trim().slice(0, 40);
  if (topic.length < 2) return reply(req, 400, { error: '원하는 문법이나 단어를 2글자 이상 써 주세요.' });
  if (/@|\d{3,4}[- ]?\d{4}|https?:|www\./i.test(topic)) return reply(req, 400, { error: '이메일·전화번호·주소는 쓸 수 없어요.' });
  const kindName = cat === 'vocab' ? '어휘 워크북' : '문법 워크북';
  const label = `${kindName} 요청: ${topic}`;
  const { data: open } = await db.from('note_orders').select('id').eq('user_id', user.id).eq('kind', 'wb').eq('label', label).in('status', ['missing', 'resolved']).limit(1);
  if (open?.length) return reply(req, 200, { ok: true, dup: true, label });
  const { data: mine } = await db.from('note_orders').select('query').eq('user_id', user.id).eq('kind', 'wb').gte('created_at', dayStartIso());
  if ((mine || []).filter((r: any) => r.query?.req && r.query?.cat === cat).length >= 1)
    return reply(req, 429, { error: `${kindName} 요청은 하루 1개까지 할 수 있어요. 내일 다시 요청해 주세요.` });
  const talk = await talkScope(db, user.id, b.kakao_token);
  await db.from('note_orders').insert({ user_id: user.id, author_name: name, kind: 'wb', label, query: { req: true, cat, topic }, status: 'missing',
    ...(talk === false ? { kakao_issue: 'no_consent', kakao_issue_at: new Date().toISOString() } : {}) });
  return reply(req, 200, { ok: true, label, talk });
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors(req) });
  if (req.method !== 'POST') return reply(req, 405, { error: 'POST only' });
  const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);

  const jwt = (req.headers.get('Authorization') || '').replace('Bearer ', '');
  const { data: { user } } = await db.auth.getUser(jwt);
  if (!user) return reply(req, 401, { error: '로그인이 필요해요.' });
  let b: any = {};
  try { b = await req.json(); } catch { /* empty */ }

  // 관리자 '드라이브 확인': 없는 자료 요청(missing)을 드라이브와 다시 맞춰 봄 (관리자는 구글 로그인이어도 됨)
  // 파일이 있으면 '준비 완료'(resolved)로 바꾸고 요청 댓글 답글도 '준비됐어요'로. 없으면 같은 회차·교재 폴더의 파일 이름을 보여 줌 (이름 오류 찾기)
  if (b.kind === 'admin_scan') {
    const { count: adm } = await db.from('admins').select('user_id', { count: 'exact', head: true }).eq('user_id', user.id);
    if (!adm) return reply(req, 403, { error: '관리자만 쓸 수 있어요.' });
    const { data: cfg } = await db.from('private_config').select('k,v').eq('k', 'notes_root').maybeSingle();
    if (!cfg?.v) return reply(req, 503, { error: 'notes_root 설정이 없어요.' });
    cache = null; // 방금 올린 파일도 보이게
    const all = await listTree(cfg.v, db);
    const { data: waits } = await db.from('note_orders').select('user_id,kind,label,query').eq('status', 'missing').limit(500);
    const out = new Map<string, any>();
    for (const w of waits || []) {
      const spec = makeSpec({ kind: w.kind, ...(w.query || {}) });
      if ('error' in spec) continue;
      const files = findFiles(all, spec);
      const r = out.get(w.label) || { label: w.label, n: 0, file: '', near: [] as string[] };
      r.n++;
      if (files.length) {
        r.file = [...files[0].path, files[0].name].join('/');
        await db.from('note_orders').update({ status: 'resolved' }).eq('user_id', w.user_id).eq('label', w.label).eq('status', 'missing');
        await db.from('comments').update({ reply: `${w.label} 준비됐어요! 자료실에 카카오로 로그인해서 '카톡으로 받기'를 누르면 바로 받을 수 있어요.`, replied_at: new Date().toISOString() })
          .eq('user_id', w.user_id).eq('content', `[자료 요청] ${w.label} 부탁드려요.`).like('reply', '%접수했어요%');
      } else if (!r.near.length) {
        const q = spec.query;
        r.near = all.filter((f) => {
          if (spec.kind === 'moe') { const k = moeKey(f); return !!k && k[0] === q.y && k[1] === q.m && k[2] === q.g; }
          const full = [...f.path, f.name].join(' ');
          return spec.words.every((re) => re.test(full)) && spec.unitRe.test(full);
        }).slice(0, 8).map((f) => [...f.path, f.name].join('/'));
      }
      out.set(w.label, r);
    }
    const list = [...out.values()];
    return reply(req, 200, { ready: list.filter((x) => x.file), missing: list.filter((x) => !x.file) });
  }

  const providers: string[] = user.app_metadata?.providers || [user.app_metadata?.provider];
  if (!providers.includes('kakao')) return reply(req, 403, { error: '카카오로 로그인한 회원만 요청할 수 있어요.' });

  const name = user.user_metadata?.full_name || user.user_metadata?.name || user.user_metadata?.nickname || '회원';

  // 카톡 받기 동의 확인 (요청 칸을 열 때). 동의돼 있으면 '동의 안 함'으로 멈춰 둔 기다리는 요청을 풀어서 다음 자동 발송 때 다시 시도
  if (b.kind === 'scope') {
    const talk = await talkScope(db, user.id, b.kakao_token);
    if (talk) await db.from('note_orders').update({ kakao_issue: null, kakao_issue_at: null })
      .eq('user_id', user.id).eq('kakao_issue', 'no_consent').in('status', ['missing', 'resolved']);
    return reply(req, 200, { talk });
  }

  // 준비된 자료 확인: 이 회원이 요청했지만 그때 없던 자료 중, 지금 드라이브에 올라온 것 (알림용, 횟수 차감 없음)
  if (b.kind === 'check') {
    const { data: waits } = await db.from('note_orders').select('kind,label,query,created_at')
      .eq('user_id', user.id).in('status', ['missing', 'resolved']).order('created_at', { ascending: true }).limit(30);
    const seen = new Set<string>(), ready: unknown[] = [];
    const today = await todayCounts(db, user.id);
    const { data: cfg } = await db.from('private_config').select('k,v').eq('k', 'notes_root').maybeSingle();
    if (!cfg?.v || !waits?.length) return reply(req, 200, { ready, today, limit: LIMIT });
    const all = await listTree(cfg.v, db);
    for (const w of waits) {
      if (seen.has(w.label)) continue; seen.add(w.label);
      const spec = makeSpec({ kind: w.kind, ...(w.query || {}) });
      if (!('error' in spec) && findFiles(all, spec).length) ready.push({ kind: w.kind, label: w.label, query: w.query });
    }
    return reply(req, 200, { ready, today, limit: LIMIT });
  }

  if (b.kind === 'wb') return await workbook(req, db, user, name, b);
  if (b.kind === 'wbreq') return await wbAsk(req, db, user, name, b);
  if (b.kind === 'acad') return await academy(req, db, user, name, b);
  if (b.kind === 'seq' || b.kind === 'lvl') return await seqWords(req, db, user, name, b);

  const n = Number(b.n);
  if (!(n >= (b.kind === 'book' ? 0 : 1) && n <= 60)) return reply(req, 400, { error: '문항 번호를 확인해 주세요.' });
  const spec = makeSpec(b);
  if ('error' in spec) return reply(req, 400, { error: spec.error });
  const { label, query } = spec;

  // 하루 '요청' 개수 제한 (한국 시간 자정 기준) — 새로 요청하는 번호만 셈: 모의고사 1개 · 부교재 1개
  // 자료가 있든 없든(나도 받기 포함) 오늘 처음 요청한 번호를 셈. 예전에 요청해 둔 자료를 받는 것('준비 완료' 받기)과
  // 자동 카톡 발송 기록은 새 요청이 아니라서 세지 않음 (받는 개수는 아래 '받기' 제한이 따로 막음)
  {
    const ds = new Date(dayStartIso()).getTime();
    const { data: mine } = await db.from('note_orders').select('kind,label,query,created_at').eq('user_id', user.id).limit(2000);
    const isToday = (r: any) => new Date(r.created_at).getTime() >= ds;
    const before = new Set((mine || []).filter((r: any) => !isToday(r)).map((r: any) => r.label));
    if (!before.has(label)) {
      const fresh = new Set((mine || []).filter((r: any) => isToday(r) && r.kind === b.kind && !r.query?.auto && !before.has(r.label)).map((r: any) => r.label));
      if (!fresh.has(label) && fresh.size >= LIMIT[b.kind])
        return reply(req, 429, { error: `${LIMIT_MSG[b.kind]}까지 요청할 수 있어요. 오늘 요청은 다 쓰셨어요. 내일 다시 요청해 주세요.` });
    }
  }

  // 하루 받기 개수 제한 (한국 시간 자정 기준, 실제로 받은 것만 계산) — 모의고사 1개 · 부교재 1개
  const today = await todayCounts(db, user.id);
  if (today[b.kind] >= LIMIT[b.kind]) return reply(req, 429, { error: `${LIMIT_MSG[b.kind]}까지 받을 수 있어요. 내일 다시 요청해 주세요.` });

  // 분석노트 폴더에서 찾기
  const { data: cfg } = await db.from('private_config').select('k,v').eq('k', 'notes_root').maybeSingle();
  if (!cfg?.v) return reply(req, 503, { error: '자료 연결 준비 중이에요. 잠시 후 다시 시도해 주세요.' });
  const all = await listTree(cfg.v, db);
  const files = findFiles(all, spec);

  if (!files.length) {
    // 같은 자료를 이미 기다리고 있으면 중복으로 쌓지 않음
    const { count: dup } = await db.from('note_orders').select('id', { count: 'exact', head: true })
      .eq('user_id', user.id).eq('label', label).in('status', ['missing', 'resolved']);
    const talk = await talkScope(db, user.id, b.kakao_token);
    if (!dup) {
      await db.from('note_orders').insert({ user_id: user.id, author_name: name, kind: b.kind, label, query, status: 'missing',
        ...(talk === false ? { kakao_issue: 'no_consent', kakao_issue_at: new Date().toISOString() } : {}) });
      // 요청한 페이지 댓글 창에 접수 댓글 + 원장 답글 (이름은 화면에서 김*윤처럼 가려짐)
      const pk = String(b.page_key || 'notes').slice(0, 200), pt = String(b.page_title || '분석노트 요청').slice(0, 200);
      await db.from('comments').insert({
        user_id: user.id, author_name: name, page_key: pk, page_title: pt, approved: true,
        content: `[자료 요청] ${label} 부탁드려요.`,
        reply: `${label} 요청 접수했어요. 원장님이 1~2일 안에 준비할게요. 완성되면 자료실에 로그인해서 받을 수 있어요. (한 번에 여러 개 요청했다면 처음 1개는 카카오톡으로도 보내 드려요)${talk === false ? NO_CONSENT_NOTE : ''}`, replied_at: new Date().toISOString(),
      });
    }
    return reply(req, 200, { missing: true, label, talk });
  }

  const f = files[0];
  const token = Array.from(crypto.getRandomValues(new Uint8Array(16))).map((x) => x.toString(16).padStart(2, '0')).join('');
  const expires = new Date(Date.now() + LINK_HOURS * 3600e3);
  const link = `https://data.likasuni.com/get/?t=${token}`;

  // 카카오톡 나에게 보내기
  let kakao = false, kakaoError = '';
  if (b.kakao_token) {
    const until = new Date(expires.getTime() + 9 * 3600e3).toISOString().slice(5, 16).replace('-', '/').replace('T', ' ');
    const template = {
      object_type: 'text',
      text: `[리카수니 자료실]\n${label}가 도착했어요 📘\n\n👉 ${link}\n링크는 ${until}까지(24시간) 열 수 있어요.`,
      link: { web_url: link, mobile_web_url: link },
      button_title: '분석노트 받기',
    };
    const k = await fetch('https://kapi.kakao.com/v2/api/talk/memo/default/send', {
      method: 'POST',
      headers: { Authorization: `Bearer ${b.kakao_token}`, 'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8' },
      body: new URLSearchParams({ template_object: JSON.stringify(template) }),
    });
    kakao = k.ok;
    if (!k.ok) { kakaoError = await k.text(); console.log('kakao send fail', k.status, kakaoError); }
  }

  await db.from('note_orders').insert({
    user_id: user.id, author_name: name, kind: b.kind, label, query, status: 'sent',
    drive_id: f.id, file_name: [...f.path, f.name].join('/'), link_token: token, expires_at: expires.toISOString(), kakao_sent: kakao,
  });
  // 기다리던 같은 자료 요청은 '받음' 처리 (준비 알림·관리자 목록에서 빠짐)
  await db.from('note_orders').update({ status: 'done' }).eq('user_id', user.id).eq('label', label).in('status', ['missing', 'resolved']);
  // 접수(진행 중)·준비 완료 댓글이 있으면 답글을 '전송 완료'로 바꿈
  await db.from('comments').update({ reply: `${label} 완성돼서 카카오톡으로 보내 드렸어요. 공부에 도움이 되면 좋겠어요!`, replied_at: new Date().toISOString() })
    .eq('user_id', user.id).eq('content', `[자료 요청] ${label} 부탁드려요.`).not('reply', 'like', '%보내 드렸어요%');
  const left = { moe: LIMIT.moe - today.moe - (b.kind === 'moe' ? 1 : 0), book: LIMIT.book - today.book - (b.kind === 'book' ? 1 : 0) };
  return reply(req, 200, { ok: true, label, link, left, expires_at: expires.toISOString(), kakao, kakao_scope: kakaoError.includes('insufficient') || kakaoError.includes('-402') });
});
