/* =========================================
   자료실 페이지 공통: 로그인 표시 + 페이지 댓글 + 분석노트 요청
   - 댓글은 어느 페이지에 달든 미션 개수에 합산
   - 분석노트 요청: 카카오 회원, 하루 모의고사 1개 · 부교재 1개, 24시간 링크를 카톡으로 자동 발송
   ========================================= */
// 부교재 목록: 이름은 드라이브 '부교재 분석노트' 안 폴더 이름과 같게 (note-request 함수의 BOOKS, build.py BOOKS와 같게)
// u: 단위(강/회), max: 마지막 강·회, n: 문항 수, gw: Gateway 있음, ex: 1번 앞 예시문제 있음 (둘 다 번호 0, 파일 이름 '강-0.pdf')
const NOTE_BOOK_CFG = {
  '수능특강 라이트': { u: '강', max: 22, n: 10, gw: true },
  '리딩파워 기본': { u: '강', max: 30, n: 10, ex: true },
  '리딩파워 완성': { u: '강', max: 30, n: 10, ex: true },
  '올림포스 영어독해 기본1': { u: '강', max: 30, n: 10, ex: true },
  '하루 6개 1등급 모의고사 고1': { u: '회', max: 40, n: 6 },
  '하루 6개 1등급 모의고사 고2': { u: '회', max: 40, n: 6 },
  '올림포스 전국연합학력평가 기출문제집 고1': { u: '강', max: 20, n: 12, ex: true },
  '올림포스 전국연합학력평가 기출문제집 고2': { u: '강', max: 20, n: 12, ex: true },
};
const NOTE_BOOKS = Object.keys(NOTE_BOOK_CFG);
const zeroName = b => { const c = NOTE_BOOK_CFG[b] || {}; return c.gw ? 'Gateway' : c.ex ? '예시문제' : ''; }; // 번호 0 이름
const NOTE_LIMIT = { moe: 1, book: 1 }; // 하루에 받을 수 있는 개수 (note-request 함수 LIMIT 와 같게)
// 하루 한도 안내 (build.py LIM_NOTE 와 같게, 2026-11-27 원장님: 각각 1개씩, 같은 종류 2개는 안 됨)
const LIM_NOTE = `<p class="lim-note"><b>하루 최대 2개</b><span class="lim-pair"><span class="lim-k">모의고사 1개</span>+<span class="lim-k">부교재 1개</span></span><small>각각 1개씩만 돼요. 모의고사 2개, 부교재 2개는 안 돼요. (요청·받기 모두, 한국 시간 자정에 다시 채워져요)</small></p>`;

// 옛 '기타 자료 요청' 링크(/notes/#etc-req)는 첫 화면 '자료 문의'로 (2026-11-14)
if (location.pathname.startsWith('/notes') && location.hash === '#etc-req') location.replace('/#talk');

(async function () {
  const user = await getUser();
  renderAuth(user);
  noteRequest(user);
  wbRequest(user);
  acadRequest(user);
  seqRequest(user);
  seqRequest(user, 'lvl-req', 'lvl', '난이도별 모의고사'); // 난이도별 모의고사 (2026-12-09, /levels/)
  wbAsk(user);
  readyBanner(user);
  myPage(user);
  recentComments();
  talkBoard(user);
  naesinMember(user);

  const box = document.getElementById('comments');
  if (!box) return;
  const key = box.dataset.pageKey;
  const title = box.dataset.pageTitle;

  async function load() {
    const { data } = await sb.from('comments')
      .select('id,author_name,content,approved,created_at,user_id,reply')
      .eq('page_key', key).order('created_at', { ascending: true });
    const list = (data || []).filter(c => c.approved || (user && c.user_id === user.id));
    const items = list.map(c => `
      <div class="comment">
        <div class="row">
          <strong>${OWNER_IDS.includes(c.user_id) ? '리카수니 원장 <span class="rc-badge">운영자</span>' : esc(maskName(c.author_name))}</strong>
          ${!c.approved ? '<span class="tag wait">비공개</span>' : ''}
          ${c.content.startsWith('[자료 요청]') ? (/제공이 어려워요/.test(c.reply || '') ? '<span class="rq-st">제공 어려움</span>' : /보내 드렸어요/.test(c.reply || '') ? '<span class="rq-st ok">완료 · 카톡 발송</span>' : /준비됐어요/.test(c.reply || '') ? '<span class="rq-st rd">준비 완료</span>' : '<span class="rq-st">진행 중</span>') : ''}
          <span class="meta">${fmtDate(c.created_at)}</span>
        </div>
        <p class="body">${esc(c.content)}</p>
        ${c.reply ? `<div class="reply"><b>리카수니 원장</b><br>${esc(c.reply)}</div>` : ''}
      </div>`).join('') || '<p class="muted">아직 댓글이 없어요. 첫 댓글을 남겨 주세요!</p>';

    const form = user ? `
      <p class="muted">이 시험에 대한 질문이나 공부 후기를 <b>댓글</b>로 남겨 주세요. 짧은 질문도 괜찮아요. 원장님이 확인하고 답글을 달아 드려요.<br>
      분석노트를 받고 싶다면 댓글 대신 <a href="/notes/"><b>분석노트 요청</b></a>을 이용해 주세요.</p>
      <textarea id="cbody" maxlength="1000" placeholder="댓글 예) 31번 빈칸이 어려웠는데 해설을 보고 근거를 찾았어요. 다음엔 시간 배분을 더 신경 써야겠어요."></textarea>
      <div class="row between mt"><span class="meta"><span id="ccount">0</span>자</span>
      <button class="btn btn-navy" id="cbtn">댓글 등록</button></div>`
      : `<p class="muted">카카오로 로그인하면 이 시험에 대한 질문이나 공부 후기를 댓글로 남길 수 있어요.<br>분석노트는 댓글이 아니라 <a href="/notes/"><b>분석노트 요청</b></a>에서 받을 수 있어요.</p>${loginButtons()}`;

    box.innerHTML = `<h2>댓글 <span class="meta">${list.filter(c => c.approved).length}개</span></h2>${form}<div class="mt">${items}</div>`;
    if (user) {
      const t = document.getElementById('cbody');
      t.oninput = () => (document.getElementById('ccount').textContent = t.value.trim().length);
      document.getElementById('cbtn').onclick = submit;
    }
  }

  async function submit() {
    const content = document.getElementById('cbody').value.trim();
    if (content.length < 2) return toast('댓글 내용을 입력해 주세요.');
    const btn = document.getElementById('cbtn'); btn.disabled = true;
    const { error } = await sb.from('comments').insert({
      page_key: key, page_title: title, author_name: displayName(user), content
    });
    if (error) { btn.disabled = false; return toast('등록 실패: ' + error.message); }
    toast('댓글이 등록됐어요!');
    load();
  }
  window.reloadComments = load;
  load();
})();

/* ---------- 이름 가리기: 김나윤 → 김*윤, 홍길 → 홍*, 운영자는 그대로 ---------- */
const OWNER_IDS = ['6363d675-9fa4-4539-af39-0028444f80f0']; // 원장님 카카오 계정 (댓글에 '리카수니 원장'으로 표시)
function maskName(n) {
  n = String(n || '회원').trim();
  if (n === '리카수니') return n;
  const a = Array.from(n);
  if (a.length < 2) return n;
  return a.length === 2 ? a[0] + '*' : a[0] + '*'.repeat(a.length - 2) + a[a.length - 1];
}

/* ---------- 상자 안 자동 광고 밖으로 ----------
   자동 광고(관련 검색 '자세히 알아보기' 등)가 '자료 요청'·'소통하기' 상자 안에 끼어들면 목록이 찌그러지고 30초마다 다시 그릴 때 지워짐
   → 상자 안에 들어온 자동 광고는 바로 상자 바로 아래로 옮김 (광고는 그대로 보임, 수익 유지) */
function keepAdsOut(sec) {
  if (!sec || sec.dataset.adsOut) return;
  sec.dataset.adsOut = '1';
  const sweep = () => sec.querySelectorAll('.google-auto-placed, ins.adsbygoogle:not(.rc-ad ins)').forEach(ad => {  // .rc-ad = 원장님이 넣은 직접 광고(소통하기 위)는 그대로
    const w = ad.closest('.google-auto-placed') || ad;
    if (sec.contains(w)) sec.after(w);
  });
  sweep();
  new MutationObserver(sweep).observe(sec, { childList: true, subtree: true });
}

/* ---------- 분석노트 미리보기 팝업: 첫 쪽 윗부분 그림 + '나도 받기' ---------- */
function showPreview(key, title, go) {
  const d = document.createElement('div');
  d.className = 'pv-wrap';
  d.innerHTML = `<div class="pv-box" role="dialog" aria-label="${esc(title)} 분석노트 미리보기"><div class="pv-hd"><b>${esc(title)} 분석노트 미리보기</b><button type="button" class="pv-x" aria-label="닫기">✕</button></div>
    <img src="/notes/pv/${key}.jpg" alt="${esc(title)} 분석노트 첫 쪽 미리보기"><p class="meta">첫 쪽 윗부분만 보여 드려요. 전체 PDF는 카카오로 로그인해서 카톡으로 받아요.</p>
    <a class="pv-go" href="${esc(go)}">나도 받기 →</a></div>`;
  const close = () => { d.remove(); document.removeEventListener('keydown', esc_); };
  const esc_ = e => { if (e.key === 'Escape') close(); };
  d.onclick = e => { if (e.target === d || e.target.closest('.pv-x')) close(); };
  document.addEventListener('keydown', esc_);
  document.body.appendChild(d);
}

/* ---------- 최근 댓글 (첫 화면): 30초마다 새로 불러옴 ---------- */
function recentComments() {
  const box = document.getElementById('recent-cmt');
  if (!box) return;
  const list = box.querySelector('.rc-list');
  const ago = t => {
    const m = Math.floor((Date.now() - new Date(t)) / 60000);
    if (m < 1) return '방금'; if (m < 60) return m + '분 전';
    const h = Math.floor(m / 60); if (h < 24) return h + '시간 전';
    const d = new Date(t); return `${d.getMonth() + 1}월 ${d.getDate()}일`;
  };
  // 자료 요청 댓글: [자료 요청] … 부탁드려요. 상태 3단계 (답글 문구로 구분)
  // 진행 중(주황, '접수했어요') → 준비 완료(파랑, '준비됐어요' — 드라이브에 올라옴, 요청하면 바로 카톡) → 카톡 발송(초록, '보내 드렸어요')
  const isReq = c => c.content.startsWith('[자료 요청]') && !/다시 요청해 주세요|제공이 어려워요/.test(c.reply || '');  // 연락이 안 돼 정리된 요청(3일)·제공이 어려운 기타 요청(관리자 버튼)은 목록에서 뺌
  const isDone = c => /보내 드렸어요/.test(c.reply || '');
  const isReady = c => !isDone(c) && /준비됐어요/.test(c.reply || '');
  // '나도 받기' 링크: 요청 칸에 같은 회차·번호가 미리 골라져 있게 (y·m·g·n 또는 book·unit·n)
  const reqLink = c => {
    const t = c.content.replace('[자료 요청] ', '').replace(' 분석노트 부탁드려요.', '');
    let m = t.match(/^(\d{4})년 (\d{1,2})월 고(\d) 영어 모의고사 (\d+)번$/), q = '';
    if (m) q = `?y=${m[1]}&m=${m[2]}&g=${m[3]}&n=${m[4]}`;
    else if ((m = t.match(/^(\d{4})학년도 수능 영어 (\d+)번$/))) q = `?y=${m[1]}&m=0&g=3&n=${m[2]}`;  // 수능 (m=0, 학년도)
    else if ((m = t.match(/^(.+) (\d+)(?:강|회) (?:Gateway|예시문제|(\d+)번)$/))) q = `?book=${encodeURIComponent(m[1])}&unit=${m[2]}&n=${m[3] || 0}`;
    return `/${c.page_key}/${q}#note-req`;
  };
  const short = c => c.content.replace('[자료 요청] ', '').replace(' 분석노트 부탁드려요.', '').replace(' 부탁드려요.', '').replace(' 영어 모의고사', '');
  const shown = { pre: 6, rdy: 6 };
  let cache = null, gf = 'all';  // gf: 학년 필터 (all·1·2·3·b=부교재)
  const gradeOf = c => { if (c.content.startsWith('[자료 요청] 기타 ·')) return 'e'; if (/\d학년도 수능 /.test(c.content)) return '3'; const m = c.content.match(/ 고(\d) /); return m ? m[1] : 'b'; };  // e = 기타 자료 요청
  // 미리보기: notes/pv/index.json 에 있는 번호만 (분석노트 첫 쪽 윗부분 그림, _tools/note_preview.py 로 만듦)
  let pv = new Set();
  fetch('/notes/pv/index.json').then(r => r.ok ? r.json() : []).then(a => { pv = new Set(a); if (cache) render(); }).catch(() => {});
  // 전자책: notes/view/list.json (번호 키 → 해설 페이지 #ebook, _tools/note_view.py 로 만든 번호) — 있으면 [미리보기] 대신 [전자책 보기]
  let eb = {};
  fetch('/notes/view/list.json').then(r => r.ok ? r.json() : {}).then(a => { eb = a; if (cache) render(); }).catch(() => {});
  const pvKey = c => {  // 모의고사 moe-g2-2026-10-37 · 부교재 bk-수능특강라이트-20-1 (Gateway·예시문제는 0)
    let m = c.content.match(/(\d{4})년 (\d{1,2})월 고(\d) 영어 모의고사 (\d+)번/);
    if (m) return `moe-g${m[3]}-${m[1]}-${+m[2]}-${+m[4]}`;
    m = c.content.match(/(\d{4})학년도 수능 영어 (\d+)번/);  // 수능: moe-g3-2027-0-31
    if (m) return `moe-g3-${m[1]}-0-${+m[2]}`;
    m = c.content.replace('[자료 요청] ', '').replace(' 분석노트 부탁드려요.', '').match(/^(.+) (\d+)(?:강|회) (?:Gateway|예시문제|(\d+)번)$/);
    return m ? `bk-${m[1].replace(/ /g, '')}-${+m[2]}-${+(m[3] || 0)}` : '';
  };
  function reqItem(c) {
    const done = isDone(c), ready = isReady(c), ek = (ready || done) && eb[pvKey(c)], k = !ek && (ready || done) && pv.has(pvKey(c)) ? pvKey(c) : '';
    return `<li class="rq${done ? ' ok' : ready ? ' rd' : ''}"><span class="rq-st">${done ? '카톡 발송' : ready ? '준비 완료' : '진행 중'}</span>
      <span class="rq-tx"><b>${esc(short(c))}</b><span class="meta">${esc(maskName(c.author_name))} · ${ago(c.created_at)}</span></span>
      ${ek ? `<a class="rq-go rq-pv rq-eb" href="${esc(ek)}">전자책 보기</a>` : ''}
      ${k ? `<button type="button" class="rq-go rq-pv" data-pv="${k}" data-t="${esc(short(c))}" data-go="${esc(reqLink(c))}">미리보기</button>` : ''}
      ${c.page_key ? `<a class="rq-go" href="${esc(reqLink(c))}"${ready || done ? ' title="요청하면 기다리지 않고 바로 받아요"' : ''}>나도 받기</a>` : ''}</li>`;
  }
  const more = (key, total) => total > shown[key] ? `<button class="rc-more" data-k="${key}">더보기 (${total - shown[key]}개)</button>` : '';
  function render() {
    const all = cache || [];
    const reqs = all.filter(isReq);
    const cnt = k => k === 'all' ? reqs.length : reqs.filter(c => gradeOf(c) === k).length;
    const chips = [['all', '전체'], ['1', '고1'], ['2', '고2'], ['3', '고3'], ['b', '부교재']].filter(([k]) => k === 'all' || cnt(k))  // '기타' 칩은 뺌 (2026-12-07 원장님: 단어는 위 '모의고사 단어' 버튼으로)
      .map(([k, t]) => `<button class="rq-chip${gf === k ? ' on' : ''}" data-g="${k}">${t} <small>${cnt(k)}</small></button>`).join('');
    const rf = reqs.filter(c => gf === 'all' || gradeOf(c) === gf);
    // 두 칸 (블로그 위젯과 같게): 만드는 중(진행 중) · 받을 수 있어요(준비 완료 → 카톡 발송), 줄마다 상태 뱃지
    const pre = rf.filter(c => !isDone(c) && !isReady(c));
    const rdy = rf.filter(c => isReady(c) || isDone(c)).sort((a, b) => new Date(b.replied_at || b.created_at) - new Date(a.replied_at || a.created_at));  // 방금 완성된 자료가 위로
    const col = (cls, title, items, key, empty) => `<div class="rq-col ${cls}"><h3>${title} <span>${items.length}</span></h3><ul${shown[key] > 6 ? ' class="open"' : ''}>${items.slice(0, shown[key]).map(reqItem).join('') || `<li class="rq-empty">${empty}</li>`}</ul>${more(key, items.length)}</div>`;
    list.innerHTML = `<div class="rq-top"><h3 class="rc-sub">최근 자료 요청</h3><div class="rq-chips">${chips}</div></div>
      <div class="rq-cols">${col('', '만드는 중', pre, 'pre', gf === 'e' ? '기타 자료 요청이 아직 없어요. 필요한 자료는 <a href="/#talk"><b>신간교재 요청 →</b></a>' : '기다리는 요청이 없어요.')}${col('rd', '받을 수 있어요', rdy, 'rdy', '아직 준비된 자료가 없어요. 필요한 분석노트를 요청해 주세요.')}</div>`;
    list.querySelectorAll('.rq-chip').forEach(b => b.onclick = () => { gf = b.dataset.g; shown.pre = shown.rdy = 6; render(); });
    list.querySelectorAll('.rc-more').forEach(btn => btn.onclick = () => { shown[btn.dataset.k] += 6; render(); });
    list.querySelectorAll('.rq-pv').forEach(b => b.onclick = () => showPreview(b.dataset.pv, b.dataset.t, b.dataset.go));
  }
  async function load() {
    const { data } = await sb.from('comments')
      .select('id,user_id,author_name,content,created_at,reply,replied_at,page_key,page_title')
      .eq('approved', true).like('content', '[자료 요청]%').order('created_at', { ascending: false }).limit(80);
    cache = data || [];
    render();
  }
  // 자동 광고가 요청 목록 칸 사이(첫 줄 옆)에 끼어들면 줄이 한 글자 폭으로 찌그러지고, 30초마다 다시 그릴 때 광고도 지워짐
  // → 목록 안에 들어온 자동 광고는 바로 목록 아래로 옮김 (광고는 그대로 보임)
  keepAdsOut(box);
  load();
  setInterval(() => { if (!document.hidden) load(); }, 30000);
  // 이미 로그인한 회원에게는 로그인 버튼을 숨김
  getUser().then(u => { const b = box.querySelector('.rc-login'); if (u && b) b.remove(); }).catch(() => {});
}

/* ---------- 자료 문의 게시판 (첫 화면, 옛 '소통하기'): 목록에 없는 자료를 먼저 묻는 곳 + 원장 답변, 비밀글은 글쓴이·관리자만 ----------
   2026-11-14 원장님: 기타 자료 바로 요청 대신 '이런 자료 가능할까요?' 문의 → 가능하면 부교재·모의고사 요청 목록에 추가.
   답변 상태(ask_status): 없음 = 검토 중/답변 완료, 'added' = 추가했어요(ask_link 로 요청하러 가기), 'no' = 어려워요 — 관리자 페이지에서 정함 */
// 글은 comments 의 page_key='talk'. 목록은 talk_list RPC (비밀글 내용 가림, 고정 공지가 맨 위). 답변은 관리자 페이지 '댓글 → 소통하기'에서
// 관리자 계정으로 로그인하면 '공지로 고정'으로 쓰고, 목록에서 고정/해제할 수 있음 (해제하면 날짜 순서로 내려감)
async function talkBoard(user) {
  const box = document.getElementById('talk');
  if (!box) return;
  keepAdsOut(box);
  const formEl = box.querySelector('.tk-form'), listEl = box.querySelector('.tk-list');
  const ago = t => {
    const m = Math.floor((Date.now() - new Date(t)) / 60000);
    if (m < 1) return '방금'; if (m < 60) return m + '분 전';
    const h = Math.floor(m / 60); if (h < 24) return h + '시간 전';
    const d = new Date(t); return `${d.getMonth() + 1}월 ${d.getDate()}일`;
  };
  // 교재 소식 글의 [신간교재 요청 남기기] → /?ask=<교재 이름>#talk : 글 칸을 미리 채움 (로그인 전이면 기억해 뒀다가 로그인 뒤 채움, 2026-11-23)
  let ask = '';
  try {
    ask = new URLSearchParams(location.search).get('ask') || sessionStorage.getItem('lks_ask') || '';
    if (ask) { ask = ask.slice(0, 80); sessionStorage.setItem('lks_ask', ask); }
  } catch (e) {}
  let limit = 10, open = false; // 처음엔 맨 위 글 1개만 (공지가 있으면 공지), '이전 글 보기'로 펼침
  // 평소엔 한 줄로 접어 둠 (2026-12-06 원장님: 글이 한 달에 몇 개라 자리를 줄임). [요청 글 쓰기]·#talk 주소·?ask= 로 오면 펼침
  const tog = box.querySelector('.tk-tog');
  const setFold = f => { box.classList.toggle('tk-fold', f); if (tog) { tog.textContent = f ? '요청 글 쓰기' : '접기'; tog.setAttribute('aria-expanded', String(!f)); } if (f) { open = false; limit = 10; } };
  if (tog) tog.onclick = () => { const f = !box.classList.contains('tk-fold'); setFold(f); load(); };
  const unfoldIfHash = () => { if (location.hash === '#talk' && box.classList.contains('tk-fold')) { setFold(false); load(); setTimeout(() => box.scrollIntoView({ block: 'start' }), 50); } };
  window.addEventListener('hashchange', unfoldIfHash);
  if (ask || location.hash === '#talk') setFold(false);
  const admin = user ? !!(await sb.rpc('is_admin')).data : false;
  formEl.innerHTML = user ? `
    <textarea id="tk-body" maxlength="1000" placeholder="예) 자이스토리 2027 전국연합 모의고사 고1 분석노트도 받을 수 있나요? / 리딩파워 유형편 완성 자료 가능할까요? / 올림포스 단어 시험지 있나요?"></textarea>
    <div class="row between mt tk-bar">${admin ? '<label class="tk-secret"><input type="checkbox" id="tk-pin" checked> 공지로 고정</label>' : ''}<label class="tk-secret"><input type="checkbox" id="tk-secret"> 🔒 비밀글 <span class="meta">(나와 원장님만 볼 수 있어요)</span></label>
    <span class="row" style="gap:8px"><span class="meta"><span id="tk-count">0</span>/1000</span><button class="btn btn-navy" id="tk-btn">${admin ? '글 올리기' : '문의 올리기'}</button></span></div>
    <p class="meta tk-note">요청 목록에 있는 모의고사·부교재는 위 <b>자료 요청</b>에서 바로 받아요. 신간 교재나 목록에 없는 교재·단어 시험지·변형문제는 여기에 남겨 주세요. 가능한 자료는 원장님이 <b>요청 목록에 추가</b>해 드려요. 욕설·광고 글은 지워질 수 있어요.</p>`
    : (ask ? `<p class="tk-ask"><b>${esc(ask)}</b> 자료 요청을 남기려면 먼저 카카오로 로그인해 주세요. 로그인하면 글 칸이 채워져 있어요.</p>` : '') + `<p class="muted tk-login">신간 교재나 목록에 없는 자료가 필요하면 카카오로 로그인해서 원장님께 물어봐 주세요. 가능한 자료는 요청 목록에 추가해 드려요. 개인적인 내용은 <b>비밀글</b>로 남길 수 있어요.</p>${loginButtons()}`;
  if (user) {
    const t = document.getElementById('tk-body');
    if (ask) {
      t.value = `[신간교재 요청] ${ask} 분석노트(자료)도 받을 수 있을까요? 필요한 자료: `;
      document.getElementById('tk-count').textContent = t.value.trim().length;
      try { sessionStorage.removeItem('lks_ask'); } catch (e) {}
      setTimeout(() => { box.scrollIntoView({ block: 'start' }); t.focus(); t.setSelectionRange(t.value.length, t.value.length); }, 300);
    }
    t.oninput = () => (document.getElementById('tk-count').textContent = t.value.trim().length);
    document.getElementById('tk-btn').onclick = async () => {
      const content = t.value.trim();
      if (content.length < 2) return toast('문의 내용을 입력해 주세요.');
      const btn = document.getElementById('tk-btn'); btn.disabled = true;
      const { error } = await sb.from('comments').insert({
        page_key: 'talk', page_title: '신간교재 요청', author_name: displayName(user), content,
        secret: document.getElementById('tk-secret').checked, pinned: admin && document.getElementById('tk-pin').checked
      });
      btn.disabled = false;
      if (error) return toast('등록 실패: ' + error.message);
      t.value = ''; document.getElementById('tk-count').textContent = '0'; document.getElementById('tk-secret').checked = false;
      toast('문의를 올렸어요! 원장님이 확인하고 답변해 드려요.');
      load();
    };
  }
  function item(p) {
    const hidden = p.secret && p.content == null;
    const nm = p.staff ? '리카수니 원장' : maskName(p.author_name);
    const st = p.staff ? '' : p.ask_status === 'added' ? '<span class="tk-st ok">✅ 추가했어요</span>' : p.ask_status === 'no' ? '<span class="tk-st no">어려워요</span>'
      : p.reply ? '<span class="tk-st ok">답변 완료</span>' : '<span class="tk-st">검토 중</span>';
    const go = p.ask_status === 'added' && p.ask_link && /^\//.test(p.ask_link) ? `<a class="btn btn-gold btn-sm tk-go" href="${esc(p.ask_link)}">요청하러 가기 →</a>` : '';
    return `<div class="tk-item${p.staff ? ' own' : ''}${p.pinned ? ' pin' : ''}">
      <div class="tk-top">${p.pinned ? '<span class="tk-pin">공지</span>' : ''}${st}<b>${esc(nm)}</b>${p.staff ? '<span class="rc-badge">운영자</span>' : ''}${p.mine ? '<span class="tk-mine">내 글</span>' : ''}${p.secret ? '<span class="tk-lock">🔒 비밀글</span>' : ''}<span class="meta">${ago(p.created_at)}</span>${admin ? `<button class="tk-pbtn" data-id="${p.id}" data-p="${p.pinned ? 1 : 0}">${p.pinned ? '고정 해제' : '고정'}</button>` : ''}</div>
      <p class="tk-tx${hidden ? ' tk-hid' : ''}">${hidden ? '비밀글이에요. 글쓴이와 원장님만 볼 수 있어요.' : esc(p.content)}</p>
      ${p.reply ? `<div class="tk-rp"><b>리카수니 원장</b><span class="meta">${p.replied_at ? ago(p.replied_at) : ''}</span><p>${esc(p.reply)}</p>${go}</div>` : go}
    </div>`;
  }
  async function load() {
    const { data, error } = await sb.rpc('talk_list', { p_limit: limit, p_offset: 0 });
    if (error) { listEl.innerHTML = '<p class="muted">게시판을 불러오지 못했어요. 잠시 후 다시 열어 주세요.</p>'; return; }
    const rows = data || [], total = rows.length ? Number(rows[0].total) : 0;
    const fold = box.classList.contains('tk-fold');
    const shownRows = open && !fold ? rows : rows.slice(0, 1);
    listEl.innerHTML = (shownRows.map(item).join('') || '<p class="muted">아직 문의가 없어요. 필요한 자료를 물어봐 주세요!</p>') +
      (fold ? '' : !open && total > 1 ? `<button class="pn-more" id="tk-open">이전 글 보기 (${total - 1}개)</button>`
        : open ? (total > rows.length ? `<button class="rc-more" id="tk-more">더보기 (${total - rows.length}개)</button>` : '') + `<button class="pn-more" id="tk-open">접기</button>` : '');
    const mb = document.getElementById('tk-more');
    if (mb) mb.onclick = () => { limit += 10; load(); };
    const ob = document.getElementById('tk-open');
    if (ob) ob.onclick = () => { open = !open; if (!open) { limit = 10; box.scrollIntoView({ block: 'start' }); } load(); };
    listEl.querySelectorAll('.tk-pbtn').forEach(b => b.onclick = async () => {
      const { error } = await sb.from('comments').update({ pinned: b.dataset.p !== '1' }).eq('id', +b.dataset.id);
      if (error) return toast('오류: ' + error.message);
      toast(b.dataset.p === '1' ? '고정을 풀었어요. 날짜 순서로 내려가요.' : '맨 위에 공지로 고정했어요.');
      load();
    });
  }
  load();
  setInterval(() => { if (!document.hidden) load(); }, 60000);
}

/* ---------- 분석노트 요청 ---------- */
/* ---------- 재방문 이어 주기 ----------
   ① 알림 권유 칸: 받은 직후·없는 자료 요청 직후·'내일 받기'가 남았을 때 "🔔 알림 켜기"를 권함 (이미 켰으면 안 보임)
   ② 첫 화면 배너: 로그인한 학생에게 '요청하신 자료 N개 준비됐어요 / 만드는 중 N개'를 보여 주고 받으러 가게 함 */
function pushAsk(msg) {
  const P = window.likaPush;
  if (!P || !P.supported || P.isOn()) return '';
  return `<div class="push-ask"><span>${msg}</span><button type="button" class="btn btn-navy btn-sm" onclick="window.likaPush && window.likaPush.click()">알림 켜기</button></div>`;
}
function nextResetText() { // 하루 한도는 한국 시간 자정에 다시 채워짐
  return '내일(자정 지나면) 다시 받을 수 있어요';
}
// 회원 구분 (학생·선생님·학부모, 2026-11-15~): 첫 요청 때 한 번만 묻고 Supabase member_roles 에 저장 (본인 것만 읽고 한 번만 씀). 고르지 않으면 요청이 나가지 않음
const ROLE_NAMES = { student: '학생', teacher: '선생님·강사', parent: '학부모' };
let _role = null;
function getRole(uid) {
  if (!_role) try { const v = localStorage.getItem('lks-role-' + uid); if (ROLE_NAMES[v]) _role = v; } catch (e) { /* 저장소 사용 불가 */ }
  return _role;
}
function setRole(uid, v) {
  _role = ROLE_NAMES[v] ? v : null;
  try { _role ? localStorage.setItem('lks-role-' + uid, _role) : localStorage.removeItem('lks-role-' + uid); } catch (e) { /* 무시 */ }
}
// 카카오 '카톡 메시지 받기' 동의 확인 (true/false, 모르면 null). 동의돼 있으면 서버가 멈춰 둔 자동 발송을 다시 풀어 줌
async function talkScope() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return null;
    const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
      body: JSON.stringify({ kind: 'scope', kakao_token: session.provider_token || '' })
    });
    return (await res.json()).talk ?? null;
  } catch (e) { return null; }
}
function talkWarn(after) {
  return `<div class="talk-warn"><b>⚠️ 카톡 받기 동의가 꺼져 있어요</b>
    <p>${after ? '요청은 접수됐어요. 그런데 ' : ''}이대로면 자료가 완성돼도 <b>카톡으로 보내 드릴 수 없어요.</b> 아래 버튼을 눌러 카카오 화면에서 <b>'카카오톡 메시지 전송'</b>에 체크해 주세요.</p>
    <button type="button" class="btn btn-gold btn-sm" onclick="login('kakao', 'talk_message')">카톡 받기 동의하기</button>
    <p class="meta">동의하지 않으면 완성된 뒤 자료실에 직접 로그인해서 받아야 하고, <b>3일 안에 받지 않으면 요청이 정리돼요.</b></p>${pushAsk('완성 소식만이라도 알림으로 받아 볼까요?')}</div>`;
}
// 전자책 목록 (번호 키 → 해설 페이지 #ebook, notes/view/list.json) 한 번만 불러옴
let _eb;
const ebList = () => _eb || (_eb = fetch('/notes/view/list.json').then(r => r.ok ? r.json() : {}).catch(() => ({})));
let _pl;
const postList = () => _pl || (_pl = fetch('/notes/view/posts.json').then(r => r.ok ? r.json() : {}).catch(() => ({})));
// 받은 직후 화면의 큰 버튼 (2026-12-07 원장님: 받은 뒤 한 장 더): 전자책 → 없으면 해설 → 없으면 회차 자료
function nextBig(q, eb, pl) {
  if (!q || !q.g) return '';
  const k = `moe-g${q.g}-${q.y}-${q.m}-${q.n}`, e = eb[k], p = pl[k];
  const round = +q.m === 0 ? `/suneung/${q.y}/eng/` : `/moe/go${q.g}/${q.y}-${String(q.m).padStart(2, '0')}/eng/`;
  const go = (href, text, t) => `<a class="btn btn-navy next-big" href="${href}" onclick="window.gtag && gtag('event','req_next',{link_type:'${t}'})">${text}</a>`;
  return e ? go(e, `${q.n}번 전자책 화면으로 바로 보기`, 'ebook') : p ? go(p, `${q.n}번 문항 해설 보기`, 'post') : go(round, '이 회차 해설·자료 보기', 'round');
}
// 받은 모의고사 분석노트 → [전자책 보기] [해설 보기] (전자책이 없으면 그 회차 자료 페이지)
function noteLinks(kind, q, eb) {
  if (kind !== 'moe' || !q || !q.g) return '';
  const e = eb[`moe-g${q.g}-${q.y}-${q.m}-${q.n}`];  // 수능은 m 0 · y 학년도
  if (+q.m === 0 && !e) return `<a class="btn btn-line btn-sm" href="/suneung/${q.y}/eng/">수능 해설·자료 보기</a>`;
  return e ? `<a class="btn btn-navy btn-sm" href="${e}">${q.n}번 전자책 보기</a> <a class="btn btn-line btn-sm" href="${e.replace('#ebook', '')}">해설 보기</a>`
    : `<a class="btn btn-line btn-sm" href="/moe/go${q.g}/${q.y}-${String(q.m).padStart(2, '0')}/eng/">회차 자료 보기</a>`;
}
async function myNotes(user) { // 내 자료함: 준비된 것(받기 가능) · 만드는 중 · 받은 자료(최근 30일)
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return null;
  // 기다리는 요청부터 읽어요. 드라이브를 훑는 'check'(처음엔 30초 넘게 걸릴 수 있음)는 분석노트 요청이 있을 때만 불러요
  // — 워크북 요청만 있는 회원의 내 자료함이 '불러오는 중'에서 멈춘 것처럼 보이던 문제 (2026-11-30)
  const { data: waits } = await sb.from('note_orders').select('label,status,kind').eq('user_id', user.id).in('status', ['missing', 'resolved']);
  let r = {};
  if ((waits || []).some(w => w.kind === 'moe' || w.kind === 'book')) {
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ kind: 'check' })
      });
      r = await res.json();
    } catch (e) { return null; }
  }
  const ready = r.ready || [];
  const readySet = new Set(ready.map(x => x.label));
  const making = [...new Set((waits || []).filter(w => !readySet.has(w.label)).map(w => w.label))];
  const { data: sent } = await sb.from('note_orders').select('kind,label,query').eq('user_id', user.id).eq('status', 'sent')
    .in('kind', ['moe', 'book']).gte('created_at', new Date(Date.now() - 30 * 86400e3).toISOString()).order('created_at', { ascending: false }).limit(30);
  const seen = new Set(), got = (sent || []).filter(o => !seen.has(o.label) && seen.add(o.label)).slice(0, 8);
  return { ready, making, got, today: r.today || {}, limit: r.limit || NOTE_LIMIT };
}
// 받은 자료 목록 (내 자료함): 이름 + 전자책·해설 링크
function gotList(got, eb, more) {
  if (!got.length) return '';
  return `<div class="got-box"><b>받은 자료</b> <span class="meta">최근 30일</span><ul>` + got.map(o =>
    `<li><span>${esc(o.label.replace(' 영어 모의고사', '').replace(/ 분석노트$/, ''))}</span><span class="got-go">${noteLinks(o.kind, o.query, eb)}</span></li>`).join('') +
    `</ul>${more ? '<p class="meta"><a href="/notes/#note-req">받은 자료 모두 보기 →</a></p>' : (got.some(o => noteLinks(o.kind, o.query, eb).includes('전자책')) ? '<p class="meta">다시 볼 땐 다운로드 없이 전자책으로 바로 봐요.</p>' : '')}</div>`;
}
async function readyBanner(user) {
  const hero = document.querySelector('.hero');
  if (!hero || document.getElementById('note-req') || !user) return;
  const isKakao = (user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao');
  if (!isKakao) return;
  const m = await myNotes(user);
  if (!m || (!m.ready.length && !m.making.length)) return;  // 확인할 것(준비됐어요·만드는 중)이 있을 때만 (받은 자료 목록은 뺌, 2026-11-04)
  const short = l => esc(l.replace(' 영어 모의고사', '').replace(/ 분석노트$/, ''));
  const el = document.createElement('section');
  el.className = 'card my-notes';
  el.innerHTML = `<h2>내 자료함 <a href="/my/" style="font-size:.85rem;font-weight:700">전체 보기 →</a></h2>` +
    (m.ready.length ? `<p class="mn-ready"><b>준비됐어요 ${m.ready.length}개</b> · ${m.ready.slice(0, 3).map(x => short(x.label)).join(', ')}${m.ready.length > 3 ? ' 외' : ''}</p>
      <p><a class="btn btn-gold" href="/notes/#note-req">받으러 가기 →</a> <span class="meta">하루 모의고사 1개 · 부교재 1개씩 받아요</span></p>` : '') +
    (m.making.length ? `<p class="meta">원장님이 만드는 중 ${m.making.length}개 · ${m.making.slice(0, 3).map(short).join(', ')}${m.making.length > 3 ? ' 외' : ''}</p>` : '');
  hero.after(el);
}

/* ---------- 📦 내 자료함 페이지 /my/ (2026-11-30 원장님): 받을 수 있어요 · 만드는 중 · 받은 자료(분석노트·워크북·기타, 최근 30일) ----------
   받기는 /notes/ 요청 칸의 이어서 받기(note-pending)를 그대로 써요. 워크북은 그 워크북 페이지의 받기 칸으로 (window.WB_MAP: stem → slug) */
async function myPage(user) {
  const box = document.getElementById('my-box');
  if (!box) return;
  if (!user) {
    box.innerHTML = `<p>카카오로 로그인하면 내가 요청한 자료와 받은 자료를 한곳에서 볼 수 있어요.</p>${loginButtons(false)}`;
    return;
  }
  const isKakao = (user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao');
  if (!isKakao) { box.innerHTML = '<p class="muted">자료 요청·받기는 카카오로 로그인한 회원만 쓸 수 있어요.</p>'; return; }
  box.innerHTML = '<p class="muted">불러오는 중...</p>';
  const m = await myNotes(user) || { ready: [], making: [] };
  const since = new Date(Date.now() - 30 * 86400e3).toISOString();
  const [{ data: waits }, { data: sent }] = await Promise.all([
    sb.from('note_orders').select('label,created_at,kind,status,query').eq('user_id', user.id).in('status', ['missing', 'resolved']).order('created_at', { ascending: true }),
    sb.from('note_orders').select('kind,label,query,created_at').eq('user_id', user.id).eq('status', 'sent').gte('created_at', since).order('created_at', { ascending: false }).limit(60),
  ]);
  const eb = await ebList();
  const day = t => { const d = new Date(t); return `${d.getMonth() + 1}.${d.getDate()}`; };
  const short = l => esc(String(l).replace(' 영어 모의고사', '').replace(/ 분석노트$/, ' 분석노트'));
  const askedAt = {}; (waits || []).forEach(w => { if (!askedAt[w.label]) askedAt[w.label] = w.created_at; });
  const seen = new Set(), got = (sent || []).filter(o => !seen.has(o.label) && seen.add(o.label));
  const WB = window.WB_MAP || {};
  // 워크북 종류 앞말·주소: '어휘_' 어휘 · '번역_' 번역(주소 /translate/, 2026-12-08) · 나머지 문법
  const wbPre = (stem) => /^어휘_/.test(stem) ? '어휘 워크북 · ' : /^번역_/.test(stem) ? '번역 워크북 · ' : /^전치사_/.test(stem) ? '전치사 워크북 · ' : '문법 워크북 · '; // 전치사 2026-12-11
  const wbHref = (w) => (w.u || `/workbook/${w.s || w}/`) + '#wb-req';
  // 요청한 워크북이 완성됨(resolved + query.wb) → 받을 수 있어요 칸에 그 워크북 받기로 (만드는 중에서는 뺌)
  const wbDone = (waits || []).filter(w => w.kind === 'wb' && w.status === 'resolved' && w.query && w.query.wb && WB[w.query.wb]);
  m.making = m.making.filter(l => !wbDone.some(w => w.label === l));
  m.ready = m.ready.concat(wbDone.map(w => ({ kind: 'wb', label: wbPre(w.query.wb) + WB[w.query.wb].n, href: wbHref(WB[w.query.wb]) })));
  const again = o => {
    if (o.kind === 'wb') { const w = WB[o.query && o.query.wb]; return w ? `<a class="btn btn-line btn-sm" href="${wbHref(w)}">워크북 다시 받기</a>` : ''; }
    if (o.kind === 'seq' && o.query) { const q = o.query, iy = q.g === 3 && (q.m === 6 || q.m === 9) ? q.y + 1 : q.y; return `<a class="btn btn-line btn-sm" href="/moe/go${q.g}/${iy}-${String(q.m).padStart(2, '0')}/eng/#words">다시 받기</a>`; }
    if (o.kind === 'lvl' && o.query) { const q = o.query; return `<a class="btn btn-line btn-sm" href="/levels/?g=${q.g}&y=${q.y}&m=${q.m}#lvl-req">다시 받기</a>`; }
    if (o.kind === 'acad') return `<a class="btn btn-line btn-sm" href="/academy/#${esc((o.query && o.query.mat) || '')}">다시 받기</a>`;
    if (o.kind === 'moe' || o.kind === 'book') return `<button type="button" class="btn btn-line btn-sm" data-get='${esc(JSON.stringify({ kind: o.kind, ...(o.query || {}), auto: undefined }))}'>다시 받기</button>`;
    return '';
  };
  const icon = k => '';
  box.innerHTML =
    `<section class="my-sec"><h2>✅ 받을 수 있어요 <small>${m.ready.length}개</small></h2>` +
    (m.ready.length ? `<ul class="my-list">${m.ready.map(x => `<li><span>${short(x.label)}</span>${x.href ? `<a class="btn btn-gold btn-sm" href="${x.href}">워크북 받기</a>` : `<button type="button" class="btn btn-gold btn-sm" data-get='${esc(JSON.stringify({ kind: x.kind, ...x.query }))}'>카톡으로 받기</button>`}</li>`).join('')}</ul>`
      : '<p class="muted">지금 받을 자료가 없어요. 요청한 자료가 완성되면 여기에 나타나요.</p>') + '</section>' +
    `<section class="my-sec"><h2>⏳ 원장님이 만드는 중 <small>${m.making.length}개</small></h2>` +
    (m.making.length ? `<ul class="my-list">${m.making.map(l => `<li><span>${short(l)}</span><span class="meta">${askedAt[l] ? day(askedAt[l]) + ' 요청' : ''}${/워크북 요청:/.test(l) ? ' · 원장님 확인 후 제작' : ''}</span></li>`).join('')}</ul><p class="meta">보통 1~2일 걸려요. 워크북 요청은 원장님이 확인한 것만 만들어요. 처음 요청한 1개는 완성되면 카톡으로 자동으로 보내 드려요.</p>`
      : '<p class="muted">만드는 중인 자료가 없어요. <a href="/notes/#note-req">새 자료 요청하기 →</a></p>') + '</section>' +
    `<section class="my-sec"><h2>받은 자료 <small>최근 30일 · ${got.length}개</small></h2>` +
    (got.length ? `<ul class="my-list">${got.map(o => `<li><span>${o.kind === 'wb' && WB[o.query && o.query.wb] && WB[o.query.wb].n ? esc(wbPre(o.query.wb) + WB[o.query.wb].n) : short(o.label)} <span class="meta">${day(o.created_at)}</span></span><span class="my-go">${noteLinks(o.kind, o.query, eb)} ${again(o)}</span></li>`).join('')}</ul>
      <p class="meta">카톡 링크는 24시간이 지나면 닫혀요. 다시 필요하면 [다시 받기]를 눌러요 (오늘 받을 수 있는 개수에 들어가요: 분석노트 모의고사 1개·부교재 1개, 워크북 문법 1개·어휘 1개·학원문법자료 1개).</p>`
      : '<p class="muted">최근 30일 동안 받은 자료가 없어요.</p>') + '</section>' +
    `<p class="mt"><a class="btn btn-navy btn-sm" href="/notes/#note-req">분석노트 요청하기</a> <a class="btn btn-line btn-sm" href="/workbook/">문법 워크북</a> <a class="btn btn-line btn-sm" href="/vocab/">어휘 워크북</a></p>`;
  box.querySelectorAll('button[data-get]').forEach(b => b.onclick = () => {
    try { sessionStorage.setItem('note-pending', b.dataset.get); } catch (e) { /* 무시 */ }
    location.href = '/notes/#note-req';
  });
}

/* ---------- 기타 자료 요청: /notes/ 자료 요청 칸의 [기타 자료] 탭 (#etc-req). 단어 시험지·변형문제·다른 교재 등.
   카카오 로그인 → 요청 댓글 → 원장님이 관리자 페이지에서 '준비 완료 · 카톡 보내기' ---------- */
// 이메일을 받지 않아요 (공개 댓글에 개인정보가 남지 않게). 원장님이 직접 만든 자료만 나눠요 (출판사 원본 파일은 안 됨)
const ETC_KINDS = [['단어 시험지', '단어 시험지', '예: 하루 6개 1등급 영어독해 고2 단어'], ['변형문제', '변형문제', '예: 2026년 9월 고2 32번'],
  ['분석노트', '분석노트', '예: 리딩파워 유형편 완성 3강'], ['기타 자료', '기타', '예: 필요한 자료를 짧게 적어 주세요']];
function etcForm(user, el) {
  let kind = ETC_KINDS[0][0];
  el.innerHTML = `<div class="etc-kinds">${ETC_KINDS.map(([v, t], i) => `<button type="button" class="chip${i ? '' : ' on'}" data-v="${v}">${t}</button>`).join('')}</div>
    <div class="row mt"><input id="etc-name" maxlength="50" placeholder="${ETC_KINDS[0][2]}" style="flex:1 1 220px">
      <button type="button" class="btn btn-navy" id="etc-go">카톡으로 요청</button></div><div id="etc-msg"></div>`;
  el.querySelectorAll('.etc-kinds .chip').forEach(c => c.onclick = () => {
    kind = c.dataset.v;
    el.querySelectorAll('.etc-kinds .chip').forEach(x => x.classList.toggle('on', x === c));
    document.getElementById('etc-name').placeholder = ETC_KINDS.find(k => k[0] === kind)[2];
  });
  document.getElementById('etc-go').onclick = async () => {
    const name = document.getElementById('etc-name').value.trim().replace(/\s+/g, ' ');
    if (name.length < 3) return toast('교재나 회차 이름을 적어 주세요.');
    if (/@|\d{3}-?\d{3,4}-?\d{4}/.test(name)) return toast('이메일·전화번호는 적지 않아도 돼요. 카톡으로 보내 드려요.');
    const btn = document.getElementById('etc-go'); btn.disabled = true;
    const content = `[자료 요청] 기타 · ${name} ${kind} 부탁드려요.`;
    const { data: same } = await sb.from('comments').select('id').eq('user_id', user.id).eq('content', content).limit(1);
    if (same?.length) { btn.disabled = false; return toast('이미 요청한 자료예요. 준비되면 카톡으로 보내 드려요.'); }
    const { error } = await sb.from('comments').insert({ page_key: 'notes', page_title: '기타 자료 요청', author_name: displayName(user), content });
    btn.disabled = false;
    if (error) return toast('요청 실패: ' + error.message);
    document.getElementById('etc-name').value = '';
    document.getElementById('etc-msg').innerHTML = `<div class="info-box"><b>${esc(name)} ${esc(kind)}</b> 요청을 원장님께 전했어요. 준비되면 카카오톡으로 보내 드려요.</div>` + pushAsk('준비되면 알림으로도 알려 드릴까요?');
  };
}

async function noteRequest(user) {
  const card = document.getElementById('note-req');
  if (!card) return;
  const qs = new URLSearchParams(location.search);
  const d = { y: qs.get('y') || card.dataset.y, m: qs.get('m') || card.dataset.m, g: qs.get('g') || card.dataset.g, book: qs.get('book') }; // 회차·교재 미리 채움
  let startBook = d.book && NOTE_BOOKS.includes(d.book);
  const hasEtc = false; // [기타 자료] 바로 요청 탭은 2026-11-14 '자료 문의'(첫 화면 #talk)로 합침 (etcForm 은 남겨 둠)
  let startEtc = hasEtc && location.hash === '#etc-req';
  const isKakao = user && ((user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao'));
  const HINT = {
    moe: '모의고사 분석노트는 <b>하루 1개</b>까지 받아요 (18~45번, 없는 번호는 요청하면 원장님이 만들어요). 받은 링크는 <b>24시간</b> 열려요.',
    book: '부교재 분석노트는 <b>하루 1개</b>까지 받아요. 없는 자료는 원장님이 <b>1~2일</b> 안에 만들어요.',
    etc: '단어 시험지·변형문제처럼 <b>다른 자료</b>를 요청해요. 원장님이 직접 만든 자료만 드려요 (출판사 교재 원본은 안 돼요).'
  };
  const head = `<h2>${hasEtc ? '자료 요청' : '분석노트 요청'}</h2>
    <p class="muted">원하는 자료를 <b>카카오톡으로</b> 보내 드려요.</p>
    ${LIM_NOTE}
    <details class="nr-more"><summary>자세히 보기</summary>
    <p class="meta"><b>받는 방법:</b> 번호를 <b>하나</b> 골라 받아요. 요청과 받기 모두 하루 모의고사 1개 · 부교재 1개까지예요 (같은 종류 2개는 안 돼요). 다른 번호는 다음 날 받을 수 있어요.</p>
    <p class="meta">아직 없는 자료는 원장님이 1~2일 안에 만들어요. 완성되면 <b>처음 요청한 1개는 카톡으로 자동</b> 보내 드리고, 나머지는 다시 로그인했을 때 이 칸 위 <b>"요청하신 자료가 준비됐어요"</b>에서 받아요.</p>
    ${hasEtc ? '<p class="meta">기타 자료는 원장님이 준비되면 카톡으로 보내 드려요. 이메일·전화번호는 적지 않아도 돼요.</p>' : ''}</details>
    <p class="meta nr-ask">신간 교재나 목록에 없는 교재·단어 시험지·변형문제는 <a href="/#talk"><b>신간교재 요청</b></a>에 먼저 물어봐 주세요. 가능한 자료는 요청 목록에 추가해 드려요.</p>
    <div id="nr-talk"></div><div id="nr-ready"></div>`;
  const TALK_NOTE = `<p class="nr-talknote">자료는 카카오톡 <b>'나와의 채팅'</b>으로 와요. 알림이 울리지 않으니 카톡에서 직접 열어 확인해 주세요.</p>`;
  const etcPanel = on => hasEtc ? `<div id="etc-req"${on ? '' : ' style="display:none"'}></div>` : '';

  if (!isKakao) {
    card.innerHTML = head + `<p class="muted">카카오로 로그인한 회원만 요청할 수 있어요.</p>${loginButtons()}`;
    return;
  }
  // 카톡 받기 동의 확인: 꺼져 있으면 요청 칸 맨 위에 안내 (자료가 완성돼도 카톡으로 못 보내서)
  talkScope().then(t => { const el = document.getElementById('nr-talk'); if (t === false && el) el.innerHTML = talkWarn(); });

  // 오늘 받은 기록 (종류별 개수)
  const kst = new Date(Date.now() + 9 * 3600e3);
  const dayStart = new Date(Date.UTC(kst.getUTCFullYear(), kst.getUTCMonth(), kst.getUTCDate()) - 9 * 3600e3).toISOString();
  // 내 기록만 (관리자 계정은 모든 회원 기록을 볼 수 있어서, 거르지 않으면 남의 받은 개수까지 세어 요청 칸이 사라짐)
  const { data: todayList } = await sb.from('note_orders').select('kind,label,link_token,expires_at,kakao_sent')
    .eq('user_id', user.id).eq('status', 'sent').gte('created_at', dayStart).order('created_at', { ascending: false });
  const used = { moe: 0, book: 0 };
  (todayList || []).forEach(o => { used[o.kind] = (used[o.kind] || 0) + 1; });
  const leftOf = k => Math.max(0, NOTE_LIMIT[k] - used[k]);
  const gotHtml = (todayList || []).length ? `<div class="info-box"><b>오늘 받은 분석노트</b>` + todayList.map(o => `
      <div class="row between mt" style="gap:8px;flex-wrap:wrap"><span>${esc(o.label)}</span>
      <a class="btn btn-gold btn-sm" href="/get/?t=${o.link_token}" target="_blank" rel="noopener">열기</a></div>`).join('') +
    `<p class="meta mt">오늘 남은 횟수: 모의고사 <b>${leftOf('moe')}개</b> · 부교재 <b>${leftOf('book')}개</b> · 링크는 받은 뒤 24시간 동안 열려요.</p></div>` : '';
  if (!leftOf('moe') && !leftOf('book')) {
    card.innerHTML = head + gotHtml + `<p class="meta mt">오늘 받을 수 있는 분석노트를 모두 받았어요. ${nextResetText()}.</p>` +
      (hasEtc ? `<p class="meta mt"><b>다른 자료</b>(단어 시험지·변형문제)는 지금도 요청할 수 있어요.</p>` + etcPanel(true) : '') + TALK_NOTE + pushAsk('새 분석노트가 올라오면 알려 드릴까요?');
    if (hasEtc) etcForm(user, document.getElementById('etc-req'));
    showReady(used);
    return;
  }

  if (!startBook && !leftOf('moe') && leftOf('book') && !card.dataset.y) startBook = true;
  const y0 = new Date().getFullYear();
  const opt = (arr, sel) => arr.map(v => `<option value="${v}"${String(v) === String(sel) ? ' selected' : ''}>${v}</option>`).join('');
  const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
  // 수능(월 칸의 '수능' = 값 0)은 학년도로 골라요 (2026-11-20~). 11월에 본 수능 = 다음 해 학년도
  const snY0 = y0 + (new Date().getMonth() >= 10 ? 1 : 0);
  const yOpts = (sn, sel) => sn
    ? range(2016, snY0).reverse().map(v => `<option value="${v}"${String(v) === String(sel) ? ' selected' : ''}>${v}학년도</option>`).join('')
    : opt(range(2020, y0).reverse(), sel);
  const bcfg = b => NOTE_BOOK_CFG[b] || { u: '강', max: 30, n: 10 };
  const curBook = () => (document.getElementById('nr-b') || {}).value || d.book || NOTE_BOOKS[0];
  const numOpts = k => {
    if (k !== 'book') {  // 모의고사 18~40번 + 묶음 41~42번·43~45번 (값 41·43 — 서버가 '41-42.pdf'·'43-45.pdf' 이름의 범위로 찾음, 2026-11-04)
      const q = +qs.get('n'), sel = q >= 18 && q <= 40 ? q : q === 41 || q === 42 ? 41 : q >= 43 && q <= 45 ? 43 : 30;
      return range(18, 40).map(v => `<option value="${v}"${v === sel ? ' selected' : ''}>${v}</option>`).join('')
        + `<option value="41"${sel === 41 ? ' selected' : ''}>41~42</option><option value="43"${sel === 43 ? ' selected' : ''}>43~45</option>`;
    }
    const c = bcfg(curBook()), qn = qs.get('n'); // 주소의 번호(나도 받기)는 같은 교재일 때만
    const z = zeroName(curBook());
    const sel = qn !== null && curBook() === d.book && (+qn === 0 ? !!z : +qn >= (c.from || 1) && +qn <= c.n) ? +qn : (c.from || 1);
    return (z ? `<option value="0"${sel === 0 ? ' selected' : ''}>${z}</option>` : '') + opt(range(c.from || 1, c.n), sel);
  };
  if (startEtc) startBook = false;
  card.innerHTML = head + gotHtml + `
    <div class="tabs mt"><button class="tab${startBook || startEtc ? '' : ' on'}" data-k="moe">모의고사</button><button class="tab${startBook ? ' on' : ''}" data-k="book">부교재</button>${hasEtc ? `<button class="tab${startEtc ? ' on' : ''}" data-k="etc">기타 자료</button>` : ''}</div>
    <p class="nr-hint" id="nr-hint">${HINT[startEtc ? 'etc' : startBook ? 'book' : 'moe']}</p>
    <div id="nr-pick"${startEtc ? ' style="display:none"' : ''}>
    <div id="nr-moe" class="row"${startBook ? ' style="display:none"' : ''}>
      <select id="nr-y">${yOpts(d.m === '0', d.y || (d.m === '0' ? snY0 : y0))}</select>
      <select id="nr-m">${opt([3, 4, 5, 6, 7, 9, 10, 11], d.m || 9)}<option value="0"${d.m === '0' ? ' selected' : ''}>수능</option></select><span id="nr-ml">${d.m === '0' ? '' : '월'}</span>
      <select id="nr-g"${d.m === '0' ? ' style="display:none"' : ''}>${opt([1, 2, 3], d.m === '0' ? 3 : d.g || 1)}</select><span id="nr-gl">${d.m === '0' ? '영어' : '학년 영어'}</span>
    </div>
    <div id="nr-book" class="row"${startBook ? '' : ' style="display:none"'}>
      <select id="nr-b">${opt(NOTE_BOOKS, d.book)}</select>
      <select id="nr-u">${opt(range(1, bcfg(startBook ? d.book : NOTE_BOOKS[0]).max), startBook && +qs.get('unit') ? +qs.get('unit') : 1)}</select><span id="nr-ul">${bcfg(startBook ? d.book : NOTE_BOOKS[0]).u}</span>
    </div>
    <div class="row mt"><select id="nr-n">${numOpts(startBook ? 'book' : 'moe')}</select><span id="nr-nl">${startBook ? '' : '번 '}분석노트</span>
      <button class="btn btn-navy" id="nr-go">카톡으로 받기</button></div>
    <p class="meta mt" id="nr-preview"></p>
    <p class="meta" id="nr-booklink"${startBook ? '' : ' style="display:none"'}>부교재 분석노트 소개·샘플·구매는 <a href="/books/">부교재 요청방 →</a></p>
    </div>${etcPanel(startEtc)}${TALK_NOTE}`;
  if (hasEtc) etcForm(user, document.getElementById('etc-req'));

  let kind = startBook ? 'book' : 'moe'; // 분석노트 종류 ([기타 자료] 탭을 눌러도 마지막 분석노트 종류를 기억)
  const $v = id => document.getElementById(id).value;
  const preview = () => {
    const n = $v('nr-n');
    const nn = n === '41' ? '41~42' : n === '43' ? '43~45' : n;
    document.getElementById('nr-preview').textContent = kind === 'moe'
      ? ($v('nr-m') === '0' ? `요청: ${$v('nr-y')}학년도 수능 영어 ${nn}번 분석노트` : `요청: ${$v('nr-y')}년 ${$v('nr-m')}월 고${$v('nr-g')} 영어 모의고사 ${nn}번 분석노트`)
      : `요청: ${$v('nr-b')} ${$v('nr-u')}${bcfg($v('nr-b')).u} ${n === '0' ? zeroName($v('nr-b')) : n + '번'} 분석노트`;
  };
  const tabs = [...card.querySelectorAll('.tabs .tab')];
  tabs.forEach(t => t.onclick = () => {
    tabs.forEach(x => x.classList.toggle('on', x === t));
    document.getElementById('nr-hint').innerHTML = HINT[t.dataset.k];
    const etc = t.dataset.k === 'etc';
    document.getElementById('nr-pick').style.display = etc ? 'none' : '';
    if (hasEtc) document.getElementById('etc-req').style.display = etc ? '' : 'none';
    if (etc) return;
    kind = t.dataset.k;
    document.getElementById('nr-booklink').style.display = kind === 'book' ? '' : 'none';
    document.getElementById('nr-moe').style.display = kind === 'moe' ? '' : 'none';
    document.getElementById('nr-book').style.display = kind === 'book' ? '' : 'none';
    document.getElementById('nr-n').innerHTML = numOpts(kind);
    document.getElementById('nr-nl').textContent = kind === 'book' ? '분석노트' : '번 분석노트';
    preview();
  });
  card.querySelectorAll('select').forEach(s => s.onchange = preview);
  let wasSn = $v('nr-m') === '0';
  document.getElementById('nr-m').onchange = () => { // 수능 ↔ 모의고사: 연도는 학년도로, 학년은 고3 고정
    const sn = $v('nr-m') === '0';
    if (sn !== wasSn) {
      const yv = +$v('nr-y');
      document.getElementById('nr-y').innerHTML = yOpts(sn, sn ? Math.min(yv + 1, snY0) : Math.min(yv - 1, y0));
      document.getElementById('nr-g').style.display = sn ? 'none' : '';
      if (sn) document.getElementById('nr-g').value = '3';
      document.getElementById('nr-ml').textContent = sn ? '' : '월';
      document.getElementById('nr-gl').textContent = sn ? '영어' : '학년 영어';
      wasSn = sn;
    }
    preview();
  };
  // 페이지의 주황 번호 버튼(요청 가능한 번호)을 누르면 요청 칸에 그 번호를 바로 선택
  document.querySelectorAll('a.nb.req[data-n]').forEach(a => a.addEventListener('click', () => {
    if (kind !== 'moe' || document.getElementById('nr-pick').style.display) card.querySelector('.tab[data-k="moe"]').click();
    document.getElementById('nr-n').value = a.dataset.n; preview();
  }));
  document.getElementById('nr-b').onchange = () => { // 교재를 바꾸면 강/회 범위와 번호 목록도 바꿈
    const c = bcfg($v('nr-b'));
    document.getElementById('nr-u').innerHTML = opt(range(1, c.max), 1);
    document.getElementById('nr-ul').textContent = c.u;
    document.getElementById('nr-n').innerHTML = numOpts('book');
    preview();
  };
  preview();

  const body = () => kind === 'moe'
    ? { kind, y: +$v('nr-y'), m: +$v('nr-m'), g: +$v('nr-g'), n: +$v('nr-n') }
    : { kind, book: $v('nr-b'), unit: +$v('nr-u'), n: +$v('nr-n') };

  document.getElementById('nr-go').onclick = () => send(body());
  // '다른 자료 요청 →' 링크(#etc-req)로 오면 [기타 자료] 탭을 열고 그 칸으로
  const goEtc = () => { if (hasEtc && location.hash === '#etc-req') { card.querySelector('.tab[data-k="etc"]').click(); card.scrollIntoView({ block: 'start' }); } };
  if (startEtc) setTimeout(goEtc, 50);
  window.addEventListener('hashchange', goEtc);
  showReady(used);

  // 카카오 메시지 권한을 받으러 다녀온 경우 이어서 요청
  try {
    const pending = sessionStorage.getItem('note-pending');
    if (pending) { sessionStorage.removeItem('note-pending'); send(JSON.parse(pending), true); }
  } catch (e) { /* 저장소 사용 불가 */ }

  // 예전에 요청했지만 그때 없던 자료가 지금 준비됐으면 알림 (하루 1개씩 받기)
  async function showReady(used) {
    const slot = document.getElementById('nr-ready');
    if (!slot) return;
    const m = await myNotes(user);
    if (!m || (!m.ready.length && !m.making.length)) return;
    const list = m.ready;
    const left = { moe: NOTE_LIMIT.moe - (used.moe || 0), book: NOTE_LIMIT.book - (used.book || 0) };
    const ok = list.map(x => left[x.kind]-- > 0);  // 오늘 남은 횟수만큼만 '받기', 나머지는 '내일 받기'
    const canGet = x => ok[list.indexOf(x)];
    const later = ok.filter(v => !v).length;
    slot.innerHTML = (list.length ? `<div class="ready-box"><b>요청하신 자료가 준비됐어요</b><ul>` + list.map((x, i) =>
      `<li><span>${esc(x.label)}</span>${canGet(x) ? `<button class="btn btn-gold btn-sm" data-i="${i}">받기</button>` : '<span class="meta" style="white-space:nowrap">내일 받기</span>'}</li>`).join('') +
      `</ul><p class="meta">하루에 모의고사 1개 · 부교재 1개까지 받을 수 있어요.${later ? ` 남은 ${later}개는 ${nextResetText()}.` : ''}</p>` +
      (later ? pushAsk('내일 잊지 않게, 새 자료 소식을 알림으로 받아 볼까요?') : '') + `</div>` : '') +
      (m.making.length ? `<div class="making-box"><b>원장님이 만드는 중 ${m.making.length}개</b><ul>${m.making.map(l => `<li>${esc(l)}</li>`).join('')}</ul>
        <p class="meta">완성되면 이 칸 위 '준비됐어요'와 <a href="/my/">내 자료함</a>에 나타나요. (처음 요청한 1개는 카톡으로 자동 발송)</p>${later ? '' : pushAsk('완성되면 알림으로 바로 알려 드릴까요?')}</div>` : '');  // 받은 자료는 첫 화면 '내 자료함'에만 (요청 칸은 간단하게, 2026-11-04)
    slot.querySelectorAll('button[data-i]').forEach(btn => btn.onclick = () => {
      const x = list[+btn.dataset.i];
      if (!document.getElementById('nr-go')) { // 받은 직후 화면에서 누르면 요청 칸을 다시 열고 이어서 받기
        try { sessionStorage.setItem('note-pending', JSON.stringify({ kind: x.kind, ...x.query })); } catch (e) { /* 무시 */ }
        return location.reload();
      }
      slot.innerHTML = '';
      send({ kind: x.kind, ...x.query });
    });
  }

  // 첫 요청 때 한 번: 학생·선생님·학부모 중 고르면 이어서 요청
  function askRole(b) {
    const box = document.getElementById('nr-preview');
    box.innerHTML = `<div class="info-box"><b>처음 한 번만 알려 주세요. 어떤 분이세요?</b>
      <div class="row mt" style="gap:8px;flex-wrap:wrap">${Object.entries(ROLE_NAMES).map(([k, v]) => `<button type="button" class="btn btn-navy btn-sm" data-role="${k}">${v}</button>`).join('')}</div>
      <p class="meta mt">골라 주셔야 자료를 보내 드려요. 어떤 분들이 쓰시는지 알고 자료를 준비하려고 여쭤봐요. 다음부터는 묻지 않아요.</p></div>`;
    box.querySelectorAll('button[data-role]').forEach(x => x.onclick = async () => {
      box.innerHTML = '저장하는 중...';
      const { error } = await sb.from('member_roles').insert({ user_id: user.id, role: x.dataset.role });
      if (error && error.code !== '23505') { box.innerHTML = '<span style="color:var(--danger)">저장하지 못했어요. 잠시 후 다시 눌러 주세요.</span>'; return; } // 23505 = 이미 저장돼 있음
      setRole(user.id, x.dataset.role); box.innerHTML = ''; send(b);
    });
    box.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }

  async function send(b, retried) {
    if (!getRole(user.id)) { // 다른 기기에서 이미 골랐으면 다시 묻지 않음
      const { data: mr } = await sb.from('member_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (mr && mr.role) setRole(user.id, mr.role); else return askRole(b);
    }
    const btn = document.getElementById('nr-go'); btn.disabled = true; btn.textContent = '찾는 중...';
    const { data: { session } } = await sb.auth.getSession();
    if (!session.provider_token && !retried) {
      // 카톡 발송에 필요한 카카오 권한(메시지 전송)을 받아옴 → 돌아오면 자동으로 이어서 요청
      try { sessionStorage.setItem('note-pending', JSON.stringify(b)); } catch (e) { /* 무시 */ }
      return login('kakao', 'talk_message');
    }
    const cbox = document.getElementById('comments');
    let r = {};
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ ...b, kakao_token: session.provider_token || '', page_key: cbox ? cbox.dataset.pageKey : 'notes', page_title: cbox ? cbox.dataset.pageTitle : '분석노트 요청' })
      });
      r = await res.json();
    } catch (e) { r = { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' }; }
    btn.disabled = false; btn.textContent = '카톡으로 받기';

    const box = document.getElementById('nr-preview');
    if (r.error) { box.innerHTML = `<span style="color:var(--danger)">${esc(r.error)}</span>`; return; }
    if (r.missing) {
      const d = new Date(Date.now() + 2 * 86400e3);
      const when = `${d.getMonth() + 1}월 ${d.getDate()}일(${'일월화수목금토'[d.getDay()]})`;
      box.innerHTML = (r.talk === false ? talkWarn(true) : '') + `<b>${esc(r.label)}</b>는 지금 원장님이 준비하고 있어요. 1~2일 뒤(${when}쯤) 다시 로그인하면 이 칸 위에 <b>"준비됐어요"</b> 알림이 떠요. 그때 받기를 눌러 주세요. (오늘 요청 횟수는 차감되지 않아요)<br><span class="meta">아래 댓글 창에도 요청이 접수됐다고 남겨 두었어요.</span>` + pushAsk('완성되면 알림으로 바로 알려 드릴까요?');
      if (window.reloadComments) window.reloadComments();
      return;
    }
    card.innerHTML = head + `<div class="info-box"><b>${esc(r.label)}</b>
      ${r.kakao ? '를 카카오톡 <b>\'나와의 채팅\'</b>으로 보냈어요!' : '가 준비됐어요. (카톡 발송이 안 돼서 아래 버튼으로 바로 열어 주세요)'}
      <br><span class="meta">링크는 ${fmtDate(r.expires_at)}까지(24시간) 열려요.</span>
      <p class="mt"><a class="btn btn-gold btn-sm" href="${esc(r.link)}" target="_blank" rel="noopener">지금 열기</a></p>
      ${b.kind === 'moe' ? `<div class="next-box"><b>이어서 공부하기</b><p>${nextBig(b, await ebList(), await postList())}</p><p class="meta">받은 자료는 <a href="/my/"><b>내 자료함</b></a>에 남아요. 다음에 올 땐 다운로드 없이 전자책으로 바로 볼 수 있어요.</p></div>` : ''}
      ${r.left && (r.left.moe > 0 || r.left.book > 0) ? `<p class="meta mt">오늘 더 받을 수 있어요: 모의고사 ${r.left.moe}개 · 부교재 ${r.left.book}개 <a href="#" onclick="location.reload();return false"><b>다른 번호 받기 →</b></a></p>` : `<p class="meta mt">오늘 받을 수 있는 분석노트를 모두 받았어요. ${nextResetText()}.</p>`}</div>` + pushAsk('다음 분석노트가 올라오면 바로 알려 드릴까요?');
    showReady({ ...used, [b.kind]: (used[b.kind] || 0) + 1 });
  }
}

/* ---------- 문법 워크북 받기 (/workbook/<slug>/ 의 #wb-req, 2026-11-29 원장님) ----------
   카카오 회원, 문법 하루 1개 · 어휘 하루 1개 (2026-12-01 원장님, 전엔 2개씩. 분석노트 한도와 따로). 파일은 드라이브 비공개 '기타자료/문법 워크북' → 함수 note-request kind 'wb' 가 24시간 링크를 카톡으로 */
const WB_LIMIT = 1; // note-request LIMIT.wb 와 같게
async function wbRequest(user) {
  const card = document.getElementById('wb-req');
  if (!card) return;
  const stem = card.dataset.wb, title = card.dataset.title || '문법';
  const isKakao = user && ((user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao'));
  const head = `<h2>${esc(title)} 워크북 PDF 받기</h2>
    <p class="muted">카카오로 로그인하면 워크북 PDF(A4)를 <b>카카오톡 '나와의 채팅'</b>으로 보내 드려요. 워크북은 <b>문법 · 어휘 · 번역 · 전치사 · 학원문법자료 하루 ${WB_LIMIT}개씩</b>(따로 세요)까지 받을 수 있어요 (분석노트 한도와 따로).</p>`;
  if (!isKakao) { card.innerHTML = head + `<p class="muted">카카오로 로그인한 회원만 받을 수 있어요.</p>${loginButtons()}`; return; }
  card.innerHTML = head + `<p class="mt"><button type="button" class="btn btn-gold" id="wb-go">카톡으로 워크북 받기</button></p><div id="wb-out"></div>`;
  const go = document.getElementById('wb-go'), out = document.getElementById('wb-out');
  function askRole() { // 분석노트 요청과 같은 회원 구분 (회원당 한 번)
    out.innerHTML = `<div class="info-box"><b>처음 한 번만 알려 주세요. 어떤 분이세요?</b>
      <div class="row mt" style="gap:8px;flex-wrap:wrap">${Object.entries(ROLE_NAMES).map(([k, v]) => `<button type="button" class="btn btn-navy btn-sm" data-role="${k}">${v}</button>`).join('')}</div>
      <p class="meta mt">골라 주셔야 자료를 보내 드려요. 다음부터는 묻지 않아요.</p></div>`;
    out.querySelectorAll('button[data-role]').forEach(x => x.onclick = async () => {
      out.innerHTML = '저장하는 중...';
      const { error } = await sb.from('member_roles').insert({ user_id: user.id, role: x.dataset.role });
      if (error && error.code !== '23505') { out.innerHTML = '<span style="color:var(--danger)">저장하지 못했어요. 잠시 후 다시 눌러 주세요.</span>'; return; }
      setRole(user.id, x.dataset.role); out.innerHTML = ''; send(false);
    });
  }
  async function send(retried) {
    if (!getRole(user.id)) {
      const { data: mr } = await sb.from('member_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (mr && mr.role) setRole(user.id, mr.role); else return askRole();
    }
    go.disabled = true; go.textContent = '보내는 중...';
    const { data: { session } } = await sb.auth.getSession();
    if (!session.provider_token && !retried) { // 카톡 발송 권한을 받으러 다녀오면 이어서 받기
      try { sessionStorage.setItem('wb-pending', stem); } catch (e) { /* 무시 */ }
      return login('kakao', 'talk_message');
    }
    let r = {};
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ kind: 'wb', wb: stem, kakao_token: session.provider_token || '' })
      });
      r = await res.json();
    } catch (e) { r = { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' }; }
    go.disabled = false; go.textContent = '카톡으로 워크북 받기';
    if (r.error) { out.innerHTML = `<p style="color:var(--danger)">${esc(r.error)}</p>`; return; }
    try { gtag('event', 'wb_get', { wb: stem }); } catch (e) { /* 무시 */ }
    out.innerHTML = `<div class="info-box"><b>${esc(r.label)}</b> — ${r.kakao ? '카카오톡 <b>\'나와의 채팅\'</b>으로 보냈어요!' : '준비됐어요. (카톡 발송이 안 돼서 아래 버튼으로 바로 열어 주세요)'}
      <br><span class="meta">링크는 ${fmtDate(r.expires_at)}까지(24시간) 열려요. 오늘 더 받을 수 있는 ${/어휘 워크북/.test(r.label || '') ? '어휘' : /번역 워크북/.test(r.label || '') ? '번역' : /전치사 워크북/.test(r.label || '') ? '전치사' : '문법'} 워크북: ${r.left ? r.left.wb : 0}개</span>
      <p class="mt"><a class="btn btn-gold btn-sm" href="${esc(r.link)}" target="_blank" rel="noopener">지금 열기</a> <a class="btn btn-line btn-sm" href="${/^번역_/.test(stem) ? '/translate/' : /^전치사_/.test(stem) ? '/preposition/' : '/workbook/'}">다른 ${/^번역_/.test(stem) ? '번역 글' : /^전치사_/.test(stem) ? '전치사' : '워크북'} 보기</a></p></div>` + pushAsk('새 워크북이 올라오면 알려 드릴까요?');
  }
  go.onclick = () => send(false);
  try { if (sessionStorage.getItem('wb-pending') === stem) { sessionStorage.removeItem('wb-pending'); send(true); } } catch (e) { /* 무시 */ }
}

/* ---------- 학원문법자료 받기 (/academy/ 목록의 [카톡으로 받기], 2026-12-01 원장님) ----------
   카카오 회원 하루 1개 (워크북·분석노트 한도와 따로). 자료 1개 = 시험지·정답 PDF 여러 개.
   함수 note-request kind 'acad' 가 24시간 /get/?t= 링크들을 카톡 '나와의 채팅'으로 보내요. 하루 1개는 서버(함수 + DB 트리거)가 막고, 화면은 안내만 */
async function acadRequest(user) {
  const box = document.getElementById('ac-box');
  if (!box) return;
  const note = document.getElementById('ac-login');
  const isKakao = user && ((user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao'));
  if (!isKakao) { note.innerHTML = `카카오로 로그인한 회원만 받을 수 있어요.${loginButtons()}`; return; }
  note.innerHTML = '받은 자료는 <a href="/my/"><b>내 자료함</b></a>에 남아요.';
  async function send(li, retried) {
    const go = li.querySelector('.ac-go'), out = li.querySelector('.ac-out'), mat = li.dataset.mat;
    if (!getRole(user.id)) { // 분석노트·워크북과 같은 회원 구분 (회원당 한 번)
      const { data: mr } = await sb.from('member_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (mr && mr.role) setRole(user.id, mr.role);
      else {
        out.innerHTML = `<div class="info-box"><b>처음 한 번만 알려 주세요. 어떤 분이세요?</b>
          <div class="row mt" style="gap:8px;flex-wrap:wrap">${Object.entries(ROLE_NAMES).map(([k, v]) => `<button type="button" class="btn btn-navy btn-sm" data-role="${k}">${v}</button>`).join('')}</div>
          <p class="meta mt">골라 주셔야 자료를 보내 드려요. 다음부터는 묻지 않아요.</p></div>`;
        out.querySelectorAll('button[data-role]').forEach(x => x.onclick = async () => {
          out.innerHTML = '저장하는 중...';
          const { error } = await sb.from('member_roles').insert({ user_id: user.id, role: x.dataset.role });
          if (error && error.code !== '23505') { out.innerHTML = '<span style="color:var(--danger)">저장하지 못했어요. 잠시 후 다시 눌러 주세요.</span>'; return; }
          setRole(user.id, x.dataset.role); out.innerHTML = ''; send(li, false);
        });
        return;
      }
    }
    go.disabled = true; go.textContent = '보내는 중...';
    const { data: { session } } = await sb.auth.getSession();
    if (!session.provider_token && !retried) { // 카톡 발송 권한을 받으러 다녀오면 이어서 받기
      try { sessionStorage.setItem('acad-pending', mat); } catch (e) { /* 무시 */ }
      return login('kakao', 'talk_message');
    }
    let r = {};
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ kind: 'acad', mat, kakao_token: session.provider_token || '' })
      });
      r = await res.json();
    } catch (e) { r = { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' }; }
    go.disabled = false; go.textContent = '카톡으로 받기';
    if (r.error) { out.innerHTML = `<p style="color:var(--danger);margin:4px 0 0">${esc(r.error)}</p>`; return; }
    try { gtag('event', 'acad_get', { mat }); } catch (e) { /* 무시 */ }
    out.innerHTML = `<div class="info-box"><b>${esc(r.label)}</b> — ${r.kakao ? '카카오톡 <b>\'나와의 채팅\'</b>으로 보냈어요!' : '준비됐어요. (카톡 발송이 안 돼서 아래 버튼으로 바로 열어 주세요)'}
      <br><span class="meta">링크는 ${fmtDate(r.expires_at)}까지(24시간) 열려요. 학원문법자료는 하루 1개예요.</span>
      <p class="mt">${(r.links || []).map(x => `<a class="btn btn-gold btn-sm" href="${esc(x.link)}" target="_blank" rel="noopener">${esc(x.part)} 열기</a>`).join(' ')}</p></div>` + pushAsk('새 학원문법자료가 올라오면 알려 드릴까요?');
  }
  box.querySelectorAll('li[data-mat]').forEach(li => { const b = li.querySelector('.ac-go'); b.disabled = false; b.onclick = () => send(li, false); });
  try {
    const p = sessionStorage.getItem('acad-pending');
    const li = p && box.querySelector(`li[data-mat="${CSS.escape(p)}"]`);
    if (li) { sessionStorage.removeItem('acad-pending'); li.scrollIntoView({ block: 'center' }); send(li, true); }
  } catch (e) { /* 무시 */ }
}

/* 순차 단어학습 고르기 칸 채우기: 로그인 확인 전에 바로 (data-pick 이 없으면 null) */
function seqFill(box) {
  if (!box || !box.dataset.pick) return null;
  if (box._pick) return box._pick;
  let pick; try { pick = JSON.parse(box.dataset.pick); } catch (e) { pick = []; }
  box._pick = pick;
  const sel = k => box.querySelector(`select[data-k="${k}"]`);
  const P = new URLSearchParams(location.search);
  const fill = (k, vals, fmt, want) => { const el = sel(k), cur = want || el.value; el.innerHTML = vals.map(v => `<option value="${v}">${fmt(v)}</option>`).join(''); if (vals.map(String).includes(String(cur))) el.value = cur; };
  const uniq = a => [...new Set(a)];
  const redraw = first => {
    fill('g', uniq(pick.map(x => x[0])).sort(), v => `고${v}`, first && P.get('g'));
    const g = +sel('g').value;
    fill('y', uniq(pick.filter(x => x[0] === g).map(x => x[1])).sort((a, b) => b - a), v => `${v}년`, first && P.get('y'));
    const y = +sel('y').value;
    fill('m', uniq(pick.filter(x => x[0] === g && x[1] === y).map(x => x[2])).sort((a, b) => a - b), v => `${v}월`, first && P.get('m'));
  };
  redraw(true);
  const lv = sel('lv'); if (lv && ['상', '중', '하'].includes(P.get('lv'))) lv.value = P.get('lv');
  box.querySelectorAll('select[data-k="g"],select[data-k="y"],select[data-k="m"]').forEach(el => el.onchange = () => redraw(false));
  return pick;
}
seqFill(document.getElementById('seq-req'));
seqFill(document.getElementById('lvl-req'));

/* ---------- 순차 단어학습 받기 (회차 영어 페이지 단어 칸 · /notes/ · /words/ 의 #seq-req, 2026-12-06 원장님) ----------
   회차별 '18→45번 순차 단어학습 + 파트별 테스트' PDF. 카카오 회원 하루 1개 (분석노트·워크북과 따로) → 함수 note-request kind 'seq' 가 24시간 /get/?t= 링크를 카톡으로.
   data-pick 이 있으면 학년·연도·월을 고르는 칸, 없으면 그 회차(data-g·y·m) 고정. 하루 1개는 서버(함수 + DB 트리거)가 막음
   난이도별 모의고사 (/levels/ 의 #lvl-req, kind 'lvl', 2026-12-09 원장님)도 같은 함수 — 난이도 고르기(select data-k="lv")가 하나 더 있음 */
async function seqRequest(user, id = 'seq-req', kind = 'seq', nm = '순차 단어학습') {
  const box = document.getElementById(id);
  if (!box) return;
  const go = box.querySelector('.seq-go'), out = box.querySelector('.seq-out'), note = box.querySelector('.seq-note');
  const pick = seqFill(box);
  const lvSel = box.querySelector('select[data-k="lv"]');
  const cur = () => Object.assign(pick ? { g: +box.querySelector('select[data-k="g"]').value, y: +box.querySelector('select[data-k="y"]').value, m: +box.querySelector('select[data-k="m"]').value }
    : { g: +box.dataset.g, y: +box.dataset.y, m: +box.dataset.m }, lvSel ? { lv: lvSel.value } : {});
  const isKakao = user && ((user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao'));
  if (!isKakao) { note.innerHTML = `카카오로 로그인한 회원만 받을 수 있어요 (하루 1개).${loginButtons()}`; return; }
  async function send(retried) {
    const q = cur();
    if (!getRole(user.id)) { // 분석노트·워크북과 같은 회원 구분 (회원당 한 번)
      const { data: mr } = await sb.from('member_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (mr && mr.role) setRole(user.id, mr.role);
      else {
        out.innerHTML = `<div class="info-box"><b>처음 한 번만 알려 주세요. 어떤 분이세요?</b>
          <div class="row mt" style="gap:8px;flex-wrap:wrap">${Object.entries(ROLE_NAMES).map(([k, v]) => `<button type="button" class="btn btn-navy btn-sm" data-role="${k}">${v}</button>`).join('')}</div>
          <p class="meta mt">골라 주셔야 자료를 보내 드려요. 다음부터는 묻지 않아요.</p></div>`;
        out.querySelectorAll('button[data-role]').forEach(x => x.onclick = async () => {
          out.innerHTML = '저장하는 중...';
          const { error } = await sb.from('member_roles').insert({ user_id: user.id, role: x.dataset.role });
          if (error && error.code !== '23505') { out.innerHTML = '<span style="color:var(--danger)">저장하지 못했어요. 잠시 후 다시 눌러 주세요.</span>'; return; }
          setRole(user.id, x.dataset.role); out.innerHTML = ''; send(false);
        });
        return;
      }
    }
    const label0 = go.textContent;
    go.disabled = true; go.textContent = '보내는 중...';
    const { data: { session } } = await sb.auth.getSession();
    if (!session.provider_token && !retried) { // 카톡 발송 권한을 받으러 다녀오면 이어서 받기
      try { sessionStorage.setItem(kind + '-pending', JSON.stringify(q)); } catch (e) { /* 무시 */ }
      return login('kakao', 'talk_message');
    }
    let r = {};
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ kind, ...q, kakao_token: session.provider_token || '' })
      });
      r = await res.json();
    } catch (e) { r = { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' }; }
    go.disabled = false; go.textContent = label0;
    if (r.error) { out.innerHTML = `<p style="color:var(--danger);margin:6px 0 0">${esc(r.error)}</p>`; return; }
    try { gtag('event', kind + '_get', { y: q.y, m: q.m, g: q.g, lv: q.lv }); } catch (e) { /* 무시 */ }
    out.innerHTML = `<div class="info-box"><b>${esc(r.label)}</b> — ${r.kakao ? '카카오톡 <b>\'나와의 채팅\'</b>으로 보냈어요!' : '준비됐어요. (카톡 발송이 안 돼서 아래 버튼으로 바로 열어 주세요)'}
      <br><span class="meta">링크는 ${fmtDate(r.expires_at)}까지(24시간) 열려요. ${nm}${kind === 'lvl' ? '는' : '은'} 하루 1개예요.</span>
      <p class="mt"><a class="btn btn-gold btn-sm" href="${esc(r.link)}" target="_blank" rel="noopener">지금 열기</a></p></div>`;
  }
  go.disabled = false; go.onclick = () => send(false);
  try {
    const p = JSON.parse(sessionStorage.getItem(kind + '-pending') || 'null');
    if (p) {
      sessionStorage.removeItem(kind + '-pending');
      if (pick) ['g', 'y', 'm'].forEach(k => { const el = box.querySelector(`select[data-k="${k}"]`); el.value = p[k]; el.dispatchEvent(new Event('change')); });
      if (lvSel && p.lv) lvSel.value = p.lv;
      const c = cur();
      if (c.g === p.g && c.y === p.y && c.m === p.m && c.lv === p.lv) { box.scrollIntoView({ block: 'center' }); send(true); }
    }
  } catch (e) { /* 무시 */ }
}

/* ---------- 워크북 만들어 주세요 (/workbook/·/vocab/ 의 #wb-ask, 2026-11-30 원장님) ----------
   회원이 원하는 문법·단어를 적으면 note_orders(kind 'wb', missing) → 이 Mac 예약 작업이 하루 2번 만들어 올리고 → note-deliver 가 카톡으로. 하루 문법 1개·어휘 1개 */
async function wbAsk(user) {
  const card = document.getElementById('wb-ask');
  if (!card) return;
  const home = !!card.dataset.home; // 첫 화면: [문법][어휘] 골라서 요청
  let g = card.dataset.cat !== 'vocab', what = g ? '문법' : '단어';
  const cats = () => home ? `<div class="wa-cats"><button type="button" data-c="grammar" class="${g ? 'on' : ''}">문법</button><button type="button" data-c="vocab" class="${g ? '' : 'on'}">어휘(단어)</button></div>` : '';
  const head = () => `<h2>원하는 ${home ? '' : what + ' '}워크북 요청하기</h2>
    <p class="muted">찾는 워크북이 없으면 ${home ? '문법 이름이나 헷갈리는 단어' : g ? '문법 이름' : '헷갈리는 단어'}를 적어 주세요. 원장님이 요청을 확인한 뒤 워크북(정리 + 연습문제 20문항 + 정답·해설)을 만들어 자료실에 올리고, 완성되면 <b>카카오톡 '나와의 채팅'으로 보내 드려요</b>. 요청에 따라 만들지 않을 수도 있어요. (${home ? '요청은 하루 문법 1개 · 어휘 1개' : (g ? '문법' : '어휘') + ' 요청은 하루 1개'})</p>` + cats();
  document.querySelectorAll('a[data-askcat]').forEach(a => a.addEventListener('click', () => setCat(a.dataset.askcat)));
  function setCat(c) {
    if (!home) return;
    card.dataset.cat = c; g = c !== 'vocab'; what = g ? '문법' : '단어';
    card.querySelectorAll('.wa-cats button').forEach(b => b.classList.toggle('on', b.dataset.c === c));
    const i = document.getElementById('wa-topic'); if (i) i.placeholder = g ? '예: 관계대명사 what, 가정법 과거, 분사구문' : '예: compose / comprise, economic / economical';
  }
  const bindCats = () => card.querySelectorAll('.wa-cats button').forEach(b => b.onclick = () => setCat(b.dataset.c));
  const isKakao = user && ((user.app_metadata?.providers || [user.app_metadata?.provider]).includes('kakao'));
  if (!isKakao) { card.innerHTML = head() + `<p class="muted">카카오로 로그인한 회원만 요청할 수 있어요.</p>${loginButtons()}`; bindCats(); return; }
  card.innerHTML = head() + `<div class="row"><input id="wa-topic" maxlength="40" placeholder="${g ? '예: 관계대명사 what, 가정법 과거, 분사구문' : '예: compose / comprise, economic / economical'}">
    <button type="button" class="btn btn-navy" id="wa-go">만들어 주세요</button></div><div id="wa-out"></div>`;
  bindCats();
  const inp = document.getElementById('wa-topic'), go = document.getElementById('wa-go'), out = document.getElementById('wa-out');
  const q = document.getElementById('wb-q'); // 검색해도 없을 때 그 말을 그대로 옮겨 줌
  if (q) q.addEventListener('input', () => { if (!inp.dataset.typed) inp.value = q.value.trim(); });
  inp.addEventListener('input', () => { inp.dataset.typed = '1'; });
  try { const p = sessionStorage.getItem('wa-pending'); if (p) { const o = JSON.parse(p); if (home) setCat(o.cat); if (o.cat === card.dataset.cat) { sessionStorage.removeItem('wa-pending'); inp.value = o.topic; setTimeout(() => send(true), 0); } } } catch (e) { /* 무시 */ }
  async function send(retried) {
    const topic = inp.value.trim().replace(/\s+/g, ' ');
    if (topic.length < 2) { toast(`원하는 ${what}을 2글자 이상 적어 주세요.`); return inp.focus(); }
    if (!getRole(user.id)) {
      const { data: mr } = await sb.from('member_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (mr && mr.role) setRole(user.id, mr.role);
      else {
        out.innerHTML = `<div class="info-box"><b>처음 한 번만 알려 주세요. 어떤 분이세요?</b><div class="row mt" style="gap:8px;flex-wrap:wrap">${Object.entries(ROLE_NAMES).map(([k, v]) => `<button type="button" class="btn btn-navy btn-sm" data-role="${k}">${v}</button>`).join('')}</div></div>`;
        out.querySelectorAll('button[data-role]').forEach(x => x.onclick = async () => {
          const { error } = await sb.from('member_roles').insert({ user_id: user.id, role: x.dataset.role });
          if (error && error.code !== '23505') { out.innerHTML = '<span style="color:var(--danger)">저장하지 못했어요. 잠시 후 다시 눌러 주세요.</span>'; return; }
          setRole(user.id, x.dataset.role); out.innerHTML = ''; send(retried);
        });
        return;
      }
    }
    const { data: { session } } = await sb.auth.getSession();
    if (!session.provider_token && !retried) { // 카톡 받기 동의를 확인하러 다녀오면 이어서 요청
      try { sessionStorage.setItem('wa-pending', JSON.stringify({ cat: card.dataset.cat, topic })); } catch (e) { /* 무시 */ }
      return login('kakao', 'talk_message');
    }
    go.disabled = true; go.textContent = '요청하는 중...';
    let r = {};
    try {
      const res = await fetch(`${SUPABASE_URL}/functions/v1/note-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: SUPABASE_KEY, Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ kind: 'wbreq', cat: card.dataset.cat, topic, kakao_token: session.provider_token || '' })
      });
      r = await res.json();
    } catch (e) { r = { error: '요청 중 오류가 났어요. 잠시 후 다시 시도해 주세요.' }; }
    go.disabled = false; go.textContent = '만들어 주세요';
    if (r.error) { out.innerHTML = `<p style="color:var(--danger)">${esc(r.error)}</p>`; return; }
    try { gtag('event', 'wb_ask', { cat: card.dataset.cat }); } catch (e) { /* 무시 */ }
    out.innerHTML = `<div class="info-box"><b>✅ ${esc(topic)}</b> — ${r.dup ? '이미 요청해 둔 워크북이에요. 완성되면 카톡으로 보내 드려요.' : '요청 접수됐어요! 원장님이 확인한 뒤 만들어서 카카오톡으로 보내 드려요.'}
      <br><span class="meta">진행 상황은 <a href="/my/">내 자료함</a>에서 볼 수 있어요.</span></div>` + (r.talk === false ? talkWarn(true) : pushAsk('워크북이 완성되면 알림으로도 받아 볼까요?'));
    inp.value = ''; delete inp.dataset.typed;
  }
  go.onclick = () => send(false);
  inp.addEventListener('keydown', ev => { if (ev.key === 'Enter') send(false); });
}

/* ---------- 학교별 내신 분석 (코코스 학원생 전용): 카카오 로그인 → 인증 신청 → 원장님 승인 → 분석 글 ---------- */
async function naesinMember(user) {
  const box = document.getElementById('ns-member');
  if (!box) return;
  const school = box.dataset.school;
  const schools = JSON.parse(box.dataset.schools || '[]');
  const short = Object.fromEntries(schools);
  const head = '<h2>🔒 학원생 전용 분석</h2>';
  if (!user) return; // 로그인 전: 빌드 때 넣은 이용 방법·로그인 버튼 그대로
  const grades = ['중1', '중2', '중3', '고1', '고2', '고3'];
  const opt = (v, t, sel) => `<option value="${esc(v)}"${sel ? ' selected' : ''}>${esc(t)}</option>`;
  function form(m, again) {
    box.innerHTML = head + `${again ? '<p class="info-box">신청이 승인되지 않았어요. 이름·학교를 확인하고 다시 신청해 주세요. 궁금하면 원장님께 말씀해 주세요.</p>' : '<p>코코스학원 학생이면 아래 정보를 적어 <b>학원생 인증</b>을 신청해 주세요. 원장님이 확인하고 승인해요.</p>'}
      <div class="ns-form">
        <label>이름 <input id="ns-name" maxlength="20" placeholder="실명" value="${esc(m?.name || displayName(user) || '')}"></label>
        <label>학교 <select id="ns-school">${schools.map(([v, t]) => opt(t, t, (m?.school || short[school]) === t)).join('')}${opt('기타', '기타', m?.school === '기타')}</select></label>
        <label>학년 <select id="ns-grade">${grades.map(g => opt(g, g, m?.grade === g)).join('')}</select></label>
        <button type="button" class="btn btn-gold" id="ns-go">학원생 인증 신청</button>
      </div>`;
    document.getElementById('ns-go').onclick = async () => {
      const row = { name: document.getElementById('ns-name').value.trim(), school: document.getElementById('ns-school').value, grade: document.getElementById('ns-grade').value };
      if (row.name.length < 2) return toast('이름을 2글자 이상 적어 주세요.');
      const btn = document.getElementById('ns-go'); btn.disabled = true;
      const { error } = again
        ? await sb.from('naesin_members').update({ ...row, status: 'pending' }).eq('user_id', user.id)
        : await sb.from('naesin_members').insert(row);
      if (error) { btn.disabled = false; return toast('신청 오류: ' + error.message); }
      toast('신청했어요. 원장님이 승인하면 바로 볼 수 있어요.');
      naesinMember(user);
    };
  }
  async function posts() {
    let q = sb.from('naesin_posts').select('id,school,title,body,items,created_at,updated_at').eq('published', true).order('created_at', { ascending: false });
    if (school) q = q.eq('school', school);
    const { data, error } = await q;
    if (error) { box.innerHTML = head + '<p class="muted">분석을 불러오지 못했어요. 잠시 후 다시 열어 주세요.</p>'; return; }
    const list = data || [];
    if (!school) {
      const cnt = {}; list.forEach(p => (cnt[p.school] = (cnt[p.school] || 0) + 1));
      box.innerHTML = head + '<p class="ok-line">✅ 학원생 인증 완료. 학교를 골라 분석을 보세요.</p><div class="chips">'
        + schools.map(([v, t]) => `<a class="chip" href="/naesin/${esc(v)}/">${esc(t)}<small>${cnt[v] ? '분석 ' + cnt[v] + '개' : '준비 중'}</small></a>`).join('') + '</div>';
      return;
    }
    box.innerHTML = head + '<p class="ok-line">✅ 학원생 인증 완료</p>' + (list.length
      ? list.map((p, i) => `<details class="ns-post"${i === 0 ? ' open' : ''}><summary><b>${esc(p.title)}</b><span class="meta">${fmtDate(p.updated_at || p.created_at)}</span></summary><div class="ns-body">${p.items ? nsExamHTML(p) : p.body}</div></details>`).join('')
      : '<p class="muted">이 학교 분석을 준비하고 있어요. 시험이 끝나면 차례대로 올라와요.</p>')
      + '<p class="muted">분석 내용은 코코스 학원생 수업용이에요. 캡처·외부 공유는 하지 말아 주세요.</p>';
  }
  const { data: isAdmin } = await sb.rpc('is_admin');
  if (isAdmin) return posts().then(nsBind);
  const { data: m } = await sb.from('naesin_members').select('name,school,grade,status,created_at').eq('user_id', user.id).maybeSingle();
  if (!m) return form(null, false);
  if (m.status === 'rejected') return form(m, true);
  if (m.status === 'pending') {
    box.innerHTML = head + `<p class="info-box">⏳ <b>${esc(m.name)}</b> (${esc(m.school)} ${esc(m.grade)}) 학원생 인증을 신청했어요. 원장님이 확인하면 이 칸에서 바로 분석을 볼 수 있어요.<br><span class="meta">신청: ${fmtDate(m.created_at)}</span></p>`;
    return;
  }
  return posts().then(nsBind);
}

/* 내신 분석 한 시험: 총평(body) + 문항별 카드(items). 학생은 자기 시험지를 펴 놓고 근거 위치를 따라가며 다시 풀어요.
   틀린 번호를 고르면 그 문항만 남기고, '학습지 인쇄'로 개인별 확인 학습지를 만들어요. */
function nsExamHTML(p) {
  const it = p.items || [];
  const li = a => (a || []).map(x => `<li>${x}</li>`).join('');
  const card = q => `<section class="nq" data-n="${esc(q.n)}">
    <div class="nq-h"><b>${esc(q.n)}${/^\d+$/.test(q.n) ? '번' : ''}</b><span>${esc(q.type)}</span><span class="meta">${esc(q.points)}</span>${q.answer.length <= 3 ? `<span class="nq-ans">정답 ${esc(q.answer)}</span>` : ''}</div>
    ${q.answer.length > 3 ? `<div class="nq-model"><b>모범 답안</b> ${esc(q.answer)}</div>` : ''}
    ${q.where ? `<div class="nq-where"><b>시험지에서 볼 곳</b> ${q.where}</div>` : ''}
    ${q.steps ? `<h4>풀이 흐름</h4><ol>${li(q.steps)}</ol>` : ''}
    ${q.choices ? `<h4>선택지 판단</h4><table class="nq-ch">${q.choices.map(([c, ok, why]) => `<tr class="${String(c).trim().startsWith(q.answer) ? 'bad' : ''}"><td>${c}</td><td>${esc(ok)}</td><td>${why}</td></tr>`).join('')}</table>` : ''}
    ${q.points_more ? `<h4>꼭 알아 둘 문법·어휘</h4><ul>${li(q.points_more)}</ul>` : ''}
    ${q.checks ? `<h4>확인 문제 <span class="meta">원장님이 새로 만든 문제예요</span></h4><ol class="nq-checks">${q.checks.map(c => `<li>${c.q}<details><summary>정답·해설</summary>${c.a}</details></li>`).join('')}</ol>` : ''}
    ${q.next ? `<div class="nq-next"><b>다음 시험 대비</b> ${q.next}</div>` : ''}
  </section>`;
  return `${p.body || ''}
    <div class="nq-pick no-print"><b>틀린 번호만 보기</b> <span class="meta">번호를 누르면 그 문항만 남아요. 여러 개 고를 수 있어요.</span>
      <div class="nq-nums">${it.map(q => `<button type="button" class="nq-num" data-n="${esc(q.n)}">${esc(q.n.replace('논술형 ', '서'))}</button>`).join('')}</div>
      <p><button type="button" class="btn btn-line btn-sm nq-all">전체 보기</button> <button type="button" class="btn btn-gold btn-sm nq-print">확인 학습지 인쇄</button></p></div>
    <div class="nq-list">${it.map(card).join('')}</div>`;
}
function nsBind() {
  document.querySelectorAll('.ns-body').forEach(body => {
    const nums = body.querySelectorAll('.nq-num'), cards = body.querySelectorAll('.nq');
    if (!nums.length) return;
    const sel = new Set();
    const apply = () => cards.forEach(c => (c.hidden = sel.size > 0 && !sel.has(c.dataset.n)));
    nums.forEach(b => (b.onclick = () => { sel.has(b.dataset.n) ? sel.delete(b.dataset.n) : sel.add(b.dataset.n); b.classList.toggle('on'); apply(); }));
    body.querySelector('.nq-all').onclick = () => { sel.clear(); nums.forEach(b => b.classList.remove('on')); apply(); };
    body.querySelector('.nq-print').onclick = () => { body.closest('details').open = true; body.querySelectorAll('.nq-checks details').forEach(d => (d.open = false)); document.body.classList.add('ns-printing'); print(); document.body.classList.remove('ns-printing'); };
  });
}
