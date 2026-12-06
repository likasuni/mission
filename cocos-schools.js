/* 코코스학원 홈페이지(www.cocosedu.co.kr) 첫 화면 '학교별 글 모아 보기' (2026-11-21 원장님 요청)
   Blogger 가젯에는 _tools/blogger_widgets/cocos-schools.html 두 줄만 있고, 내용은 이 파일이 그려요.
   제목에 학교 이름이 들어간 글을 블로그 글 목록(feed)에서 찾아 학교별로 묶어요. 새 글은 자동으로 들어가요.
   첫 화면 소개의 '03 우리 학교의 시험' 학교 목록(.cx-school-list)이 있으면 그 목록에 합쳐요 (같은 디자인):
   없는 학교 줄은 새로 만들고, 줄마다 [학교정보 N] 칩 → 누르면 그 줄 아래에 글 목록이 펼쳐짐. 목록이 없으면 따로 상자로 그려요.
   학교를 더하려면 아래 SCHOOLS 에 한 줄 추가 → main 에 합치고 deploy.sh (원장님이 다시 붙여 넣을 필요 없음). */
(function () {
  // 홈페이지 전체 글꼴을 프리텐다드로 (2026-12-01 원장님: 리카수니 블로그와 같은 방식). 테마 CSS 는 'Pretendard' 를 쓰도록 적혀 있지만
  // 글꼴 파일을 불러오지 않아서 기기에 따라 다른 글꼴(맑은 고딕·Noto Sans)로 보였어요 → 여기서 웹폰트를 불러오고 본문·글 제목까지 한 번에 입혀요.
  // 이 스크립트는 모든 화면에서 불리므로 가젯을 다시 붙여 넣을 필요가 없어요. 아이콘 글꼴(icon 클래스·i)은 건드리지 않아요.
  (function () {
    if (document.getElementById('cocos-font')) return;
    if (!document.querySelector('link[href*="pretendard"]')) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css'; document.head.appendChild(l); }
    var PF = '"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif';
    var st = document.createElement('style'); st.id = 'cocos-font';
    st.textContent = 'html body,body h1,body h2,body h3,body h4,body h5,body p,body li,body a,body button,body input,body textarea,body select,body label,body td,body th,body blockquote,body strong,body b,body em,body small,body div:not([class*="icon"]),body span:not([class*="icon"]){font-family:' + PF + '!important}body{letter-spacing:-.01em}';
    document.head.appendChild(st);
  })();
  // 메뉴·선생님 소개 보강 (2026-12-05 원장님, 홈페이지 점검 추천안):
  // ① 메뉴 '학교별 내신 > 영어 내신'에 빠진 학교(하탑중·야탑중·송림중·판교고·야탑고) 태그 페이지를 같은 모양으로 더해요.
  // ② 교육청 선행교육 광고 점검 규칙(2026-11-15)에 맞게 첫 화면 선생님 칸의 '선행'·'예비중1' 표현을 실제 학년으로 바꿔요.
  //    (테마 원문은 그대로라 원장님이 테마를 고치시면 이 부분은 할 일이 없어져요)
  (function () {
    var L = '/search/label/';
    var ADD = [['하탑중', '중등 · 기출 문항 분석', '매송중'], ['야탑중', '중등 · 기출 문항 분석', '매송중'], ['송림중', '중등 · 기출 문항 분석', '매송중'],
               ['판교고', '고등 · 기출 문항 분석', '송림고'], ['야탑고', '고등 · 내신 분석', '송림고']];
    var WORD = [['고등 선행', '고등 준비'], ['예비중1 ~ 중3', '초6 ~ 중3'], ['예비중1', '초6'], ['예비고1', '중3']];
    function menu() {
      var grids = document.querySelectorAll('.cgm-grid');
      [].forEach.call(grids, function (g) {
        var links = [].slice.call(g.querySelectorAll('a'));
        if (!links.some(function (a) { return /%EC%98%81%EC%96%B4%EB%82%B4%EC%8B%A0|영어내신/.test(a.getAttribute('href') || ''); })) return;
        ADD.slice().reverse().forEach(function (r) {
          var href = 'https://www.cocosedu.co.kr' + L + encodeURIComponent(r[0] + ' 영어내신');
          if (g.querySelector('a[href="' + href + '"]')) return;
          var after = links.filter(function (a) { return a.textContent.indexOf(r[2] + ' 영어') === 0; })[0];
          var a = document.createElement('a'); a.href = href;
          a.innerHTML = '<b>' + r[0] + ' 영어 내신</b><small>' + r[1] + '</small>';
          if (after && after.nextSibling) g.insertBefore(a, after.nextSibling); else g.appendChild(a);
        });
      });
    }
    function words() {
      [].forEach.call(document.querySelectorAll('#cocos-teachers p, #cocos-teachers small, #cocos-teachers span'), function (e) {
        if (e.children.length) return;
        var t = e.textContent, n = t;
        WORD.forEach(function (w) { n = n.split(w[0]).join(w[1]); });
        if (n !== t) e.textContent = n;
      });
    }
    // ③ 초등부 선생님 카드 (2026-12-05 원장님 확인: 홍희정·전민기 선생님 초등부 수업 중). 사진 대신 이름 그림.
    var ELEM = [['영어', '홍희정 선생님', '초등부 · 미래엔영어', '미래엔영어', 'eng', '마야'], ['수학', '전민기 선생님', '초등부 · 미래엔수학', '미래엔수학', 'math', '마야']];
    function teachers() {
      var g = document.querySelector('#cocos-teachers .cx-teachers');
      if (!g || g.querySelector('.cx-teacher-elem')) return;
      var cards = [].slice.call(g.querySelectorAll('a.cx-teacher'));
      var after = cards.filter(function (a) { return a.textContent.indexOf('마야') >= 0; })[0];
      ELEM.slice().reverse().forEach(function (t) {
        var a = document.createElement('a'); a.className = 'cx-teacher cx-teacher-elem';
        a.href = 'https://www.cocosedu.co.kr/search/label/' + encodeURIComponent(t[3]);
        a.innerHTML = '<img src="https://data.likasuni.com/img/cocos/teacher-elem-' + t[4] + '.jpg" alt="' + t[1] + ' 소개" loading="lazy" decoding="async" width="1254" height="836">' +
          '<div class="cx-teacher-info"><span>' + t[0] + '</span><h3>' + t[1] + '</h3><p>' + t[2] + '</p><b>초등부 수업 보기 ↗</b></div>';
        if (after && after.nextSibling) g.insertBefore(a, after.nextSibling); else g.appendChild(a);
      });
    }
    function run() { menu(); words(); teachers(); }
    run();
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  })();
  // 학습관리 글 버튼 줄 (2026-12-03 원장님): 첫 화면 'LEARNING IN PRACTICE' 칸의 버튼(단어시험·듣기시험·서술형·논술형·모의고사·어법강의)과
  // VOCA Writing 글에 들어가면, 본문 위·아래에 같은 버튼 줄을 그려 글끼리 바로 오가게 해요. 지금 보는 글은 남색으로 표시.
  // 버튼을 더하거나 바꾸려면 아래 REC 한 줄만 고치고 main·deploy.sh (원장님이 붙여 넣을 필요 없음).
  (function () {
    var REC = [
      ['VOCA Writing', '/2026/07/voca-writing.html'],
      ['단어시험', '/2026/07/1_0969302791.html'],
      ['듣기시험', '/2026/07/1_02052474834.html'],
      ['서술형·논술형', '/2026/02/blog-post_10.html'],
      ['모의고사', '/2026/10/blog-post_886.html'],
      ['월말평가', '/2026/12/1-grammar-1-25.html'],
      ['리카수니 어법강의', 'https://www.youtube.com/playlist?list=PLQ-BbH7phea_tR2WCozQAPsw1g9FkPciT']
    ];
    var here = location.pathname;
    // 첫 화면 'LEARNING IN PRACTICE' 칸(테마 .cx-proof): 버튼을 탭처럼 — 누르면 왼쪽 사진·오른쪽 글·사례 링크가 그 기록으로 바뀜
    // (2026-12-04 원장님). 사진은 각 글의 실제 수업 사진(듣기는 영상 캡처라 대표 그림). 페이지 이동은 아래 '… 사례 보기' 링크로.
    // ⌘/Ctrl·가운데 클릭은 그대로 새 창 이동. 탭을 더하려면 TAB 에 한 줄 + REC 에 한 줄.
    var G = 'https://blogger.googleusercontent.com/img/';
    var TAB = {
      '/2026/07/1_0969302791.html': ['ENGLISH / WORD TEST', '집에서 쓰고, 학원에서 시험 보고,<br>틀린 단어는 다시.', '매일 VOCA Writing 과제로 익힌 단어를 등원하자마자 시험 봅니다. 기준 점수에 못 미치면 복습 후 재시험을 보고 귀가합니다.', '단어시험 관리 사례 보기',
        G + 'b/R29vZ2xl/AVvXsEhve9DU2gk3s2lrRHGfWJRKW5VSt8-QaaePtB6GwXrH2tfRxKv78G_gFE0xZ4uuqyGp-MYK1QL6ex0bl5obEtcjcgCzsRmlH1RiO94U1MepevvUIZ_seJd4fgAYpZ_EIQx6Oxv3y4niPvv0DdS9WTsqLBGBjhoKB4MLy2Q1eMnhlorAshpvXZZ6_s0FXsRm/s1200-rw/word-test.png', '코코스학원 초6 단어시험 시간'],
      '/2026/07/1_02052474834.html': ['ENGLISH / LISTENING', '점수보다 먼저,<br>틀린 이유를 찾습니다.', '듣기 시험 후 대본을 직접 해석하고 정답의 근거 문장을 찾습니다. 소리·단어·문장 이해 중 어디서 놓쳤는지 구분합니다.', '듣기시험 관리 사례 보기',
        G + 'b/R29vZ2xl/AVvXsEhlgruefxN_h6cFM030rfuMNMZVO_ElaSlSHj5F5QsJ7pdPCMsDAstFlAsrapzWJ0reF-7TQFfOyWqmfMwM9XkjpNk2r5cu1d4bUFn5sHzkhZJmn1zv0rilo17PhoXD4nCX9TubLE-NiCzugjlMgCCJ5Yt3cP_DyfqizHFHQLzTTi_ubN17gaf0e9r8FBK8/s1200-rw/listening-test.png', '코코스학원 듣기 평가 오답 관리'],
      '/2026/02/blog-post_10.html': ['ENGLISH / WRITING', '직접 쓰고,<br>고쳐 쓰며 완성하는 답안.', '문제의 조건을 읽고 스스로 문장을 쓴 뒤, 개별 첨삭을 받고 다시 고쳐 씁니다. 학교별 기출 조건에 맞춰 답안을 연습합니다.', '서술형·논술형 관리 사례 보기',
        G + 'b/R29vZ2xl/AVvXsEidsXl2ulG4XVRwXQIeCC9tMAGlOV3bdTwM9YWK8_nNX5db_yqm4bF6dO6R-y4utYJkzvVR66tEcfMiQZ6yB6fwH2L7pEBQdEnT0mgozGA4YxwNMo1sC5vrL3jFN3nlUxeST76_eAZ13yDT61hZcPL_pxJ6ok2ajOsaJ3XsPEytF079v_DalfcYPkUG7EIH/s1200-rw/writing.jpeg', '코코스학원 서술형 첨삭 노트'],
      '/2026/10/blog-post_886.html': ['ENGLISH / MOCK EXAM', '시험 한 번을,<br>다음 공부의 기준으로.', '정해진 시간 안에 풀고 OMR까지 작성합니다. 매회 결과를 기록해 반복되는 오답 유형을 찾고 다음 수업에 반영합니다.', '모의고사 관리 사례 보기',
        G + 'b/R29vZ2xl/AVvXsEjHFy3IEJTy6XdAMZTXmOpp4-x01Ab0AZcreItJ95_3iMTjqaOmEo2z1LVo2YU2JvveZfuDfFk58JldpYYo3gwAt7mRGahe0XlXGzQp_AiEh4SVZ34AZez2HEKunIxu1Gk2lUcFTUe4AZlIOuzaIFP_hvKY4FLnfaEiNWrggoveL_gFUTlvCMRpOhiB1Hzq/s1200-rw/mock-exam.jpeg', '코코스학원 모의고사 시간'],
      '/2026/12/1-grammar-1-25.html': ['ENGLISH / GRAMMAR TEST', '배운 문법을,<br>시험지 위에서 정확하게.', '초6 반은 천일문 중등 GRAMMAR 1을 마칠 때마다 25문항 월말평가를 봅니다. 서술형은 철자·마침표까지 채점합니다.', '월말평가 관리 사례 보기',
        'https://data.likasuni.com/img/cocos/2026-12-monthly-test-class.jpg', '코코스학원 초6 월말평가 시간']
    };
    function addFront() {
      var box = document.querySelector('.cx-records');
      if (!box) return false;
      var lec = document.getElementById('cocos-lecture');
      REC.forEach(function (r) {
        if (r[1].indexOf('http') === 0) return;
        if ([].some.call(box.querySelectorAll('a'), function (x) { return x.getAttribute('href').indexOf(r[1]) >= 0; })) return;
        var a = document.createElement('a'); a.className = ''; a.href = r[1]; a.textContent = r[0];
        if (r[0] === 'VOCA Writing') box.insertBefore(a, box.firstChild);
        else box.insertBefore(a, lec && lec.parentNode === box ? lec : null);
      });
      var proof = box.closest('.cx-proof');
      var img = proof && proof.querySelector('figure img');
      if (!img) return true;
      var cap = proof.querySelector('figcaption small') || proof.querySelector('figcaption');
      var eye = proof.querySelector('.cx-eyebrow'), h3 = proof.querySelector('h3'), para = h3 && h3.nextElementSibling, link = proof.querySelector('.cx-textlink');
      // 처음 모습(VOCA Writing)을 그대로 기억해 두었다가 VOCA 탭에서 되돌림
      TAB['/2026/07/voca-writing.html'] = [eye ? eye.innerHTML : '', h3 ? h3.innerHTML : '', para ? para.innerHTML : '', link ? link.textContent : '', img.currentSrc || img.getAttribute('src'), cap ? cap.textContent : ''];
      var tabs = [].filter.call(box.querySelectorAll('a'), function (a) { return TAB[a.pathname]; });
      function show(a) {
        var t = TAB[a.pathname];
        tabs.forEach(function (x) {
          var on = x === a;
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
          x.style.background = on ? '#1B2A4A' : ''; x.style.color = on ? '#fff' : ''; x.style.borderColor = on ? '#1B2A4A' : '';
        });
        if (img.getAttribute('src') !== t[4]) { img.style.opacity = '.35'; img.onload = function () { img.style.opacity = ''; }; img.src = t[4]; img.removeAttribute('srcset'); }
        img.alt = t[5];
        if (cap) cap.textContent = t[5];
        if (eye) eye.innerHTML = t[0];
        if (h3) h3.innerHTML = t[1];
        if (para) para.innerHTML = t[2];
        if (link) { link.textContent = t[3]; link.href = a.href; }
      }
      img.style.transition = 'opacity .2s';
      tabs.forEach(function (a) {
        a.setAttribute('role', 'button');
        a.addEventListener('click', function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
          e.preventDefault(); show(a);
          // 휴대폰처럼 사진이 화면 위로 지나가 있으면 사진이 보이게 올려 줌
          var r = img.getBoundingClientRect();
          if (r.top < 60 || r.bottom > innerHeight) img.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });
      });
      var first = tabs.filter(function (a) { return a.pathname === '/2026/07/voca-writing.html'; })[0];
      if (first) show(first);
      // 사진 미리 받아 두기(바꿀 때 빈 화면 줄이기)
      setTimeout(function () { Object.keys(TAB).forEach(function (k) { (new Image()).src = TAB[k][4]; }); }, 2500);
      return true;
    }
    if (here === '/' || here === '/index.html') { if (!addFront()) document.addEventListener('DOMContentLoaded', addFront); return; }
    if (!REC.some(function (r) { return r[1] === here; })) return;
    function bar(pos) {
      var d = document.createElement('nav');
      d.className = 'cocos-recbar'; d.setAttribute('aria-label', '코코스 학습관리 바로 가기');
      d.style.cssText = 'box-sizing:border-box;max-width:100%;margin:' + (pos === 'top' ? '4px 0 26px' : '30px 0 8px') + ';padding:14px 16px;background:#f5f7fb;border:1px solid #dfe3ec;border-radius:12px;';
      var h = '<div style="font-size:13px;font-weight:700;color:#5b6475;margin:0 0 10px;letter-spacing:.02em;">코코스 학습관리 · 다른 기록 보기</div><div style="display:flex;flex-wrap:wrap;gap:8px;">';
      REC.forEach(function (r) {
        var on = r[1] === here, ext = r[1].indexOf('http') === 0;
        h += '<a href="' + r[1] + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + (on ? ' aria-current="page"' : '') +
          ' style="box-sizing:border-box;flex:1 1 calc(33.333% - 6px);min-width:132px;text-align:center;padding:12px 10px;font-size:15.5px;font-weight:' + (on ? '800' : '600') +
          ';text-decoration:none;border:1px solid ' + (on ? '#1B2A4A' : '#cdd5e3') + ';background:' + (on ? '#1B2A4A' : '#fff') + ';color:' + (on ? '#fff' : '#1F2430') + ';">' +
          r[0] + (ext ? ' ↗' : '') + '</a>';
      });
      d.innerHTML = h + '</div>';
      return d;
    }
    function put() {
      var body = document.querySelector('.post-body') || document.querySelector('article .entry-content') || document.querySelector('article');
      if (!body || document.querySelector('.cocos-recbar')) return !!body;
      body.insertBefore(bar('top'), body.firstChild);
      body.appendChild(bar('bottom'));
      return true;
    }
    if (!put()) document.addEventListener('DOMContentLoaded', put);
  })();
  // 상단 돋보기 검색 (2026-12-06 원장 요청). 테마의 옛 검색창은 옛 머리글과 함께 숨겨져 있어 새 상단에 다시 넣는다.
  (function () {
    function add() {
      var inner = document.querySelector('#cx-site-header .cx-headerinner');
      if (!inner) return false;
      if (document.getElementById('cx-search-btn')) return true;
      var st = document.createElement('style');
      st.textContent = '#cx-search-btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;flex:0 0 auto;border:1px solid #dbe3ec;border-radius:5px;background:#fff;color:#1B2A4A;cursor:pointer;padding:0}' +
        '#cx-search-btn svg{width:22px;height:22px}' +
        '#cx-search-panel{box-sizing:border-box;border-top:1px solid #e6eaf1;background:#fff;padding:16px 0 18px}' +
        '#cx-search-panel[hidden]{display:none}' +
        '#cx-search-panel form{display:flex;gap:8px;max-width:640px}' +
        '#cx-search-panel input{box-sizing:border-box;flex:1 1 auto;min-width:0;height:48px;padding:0 14px;border:1px solid #cdd5e3;border-radius:8px;font-size:16px;color:#1F2430}' +
        '#cx-search-panel button{box-sizing:border-box;flex:0 0 auto;height:48px;padding:0 18px;border:0;border-radius:8px;background:#1B2A4A;color:#fff;font-size:15.5px;font-weight:700;cursor:pointer}' +
        '#cx-search-panel .cx-search-tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}' +
        '#cx-search-panel .cx-search-tags a{padding:6px 11px;border:1px solid #dfe3ec;border-radius:999px;font-size:13.5px;color:#3b4456;text-decoration:none;background:#f5f7fb}' +
        '@media (max-width:420px){#cx-search-btn{width:42px;height:42px}#cx-site-header .cx-headerinner{gap:8px}#cx-site-header .cx-btn{white-space:nowrap;padding-left:11px!important;padding-right:11px!important;font-size:14px}#cx-site-header .cx-toggle{width:44px;min-width:44px;height:42px;padding:0}}';
      document.head.appendChild(st);
      var btn = document.createElement('button');
      btn.type = 'button'; btn.id = 'cx-search-btn';
      btn.setAttribute('aria-label', '검색'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'cx-search-panel');
      btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg>';
      var lv = inner.querySelector('.cx-btn');
      inner.insertBefore(btn, lv || inner.querySelector('.cx-toggle'));
      var panel = document.createElement('div');
      panel.id = 'cx-search-panel'; panel.hidden = true;
      var TAGS = ['하탑중', '이매고', '월말평가', '코코스 교실일지', '모의고사', '고1 영수통합반'];
      panel.innerHTML = '<div class="cx-container"><form action="/search" method="get" role="search">' +
        '<input type="search" name="q" placeholder="학교 이름, 학년, 교재로 찾아보세요" aria-label="홈페이지 글 검색" autocomplete="off" required>' +
        '<button type="submit">검색</button></form><div class="cx-search-tags">' +
        TAGS.map(function (t) { return '<a href="/search?q=' + encodeURIComponent(t) + '">' + t + '</a>'; }).join('') + '</div></div>';
      inner.parentNode.insertBefore(panel, inner.nextSibling);
      btn.addEventListener('click', function () {
        var open = panel.hidden;
        panel.hidden = !open;
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (open) panel.querySelector('input').focus();
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { panel.hidden = true; btn.setAttribute('aria-expanded', 'false'); btn.focus(); } });
      return true;
    }
    if (!add()) document.addEventListener('DOMContentLoaded', add);
  })();
  // 교실일지 글 끝 '영어 말고도 함께 배우는 과목' 안내 + 첫 화면 교실일지 칸 아래 한 줄 (2026-12-06 원장 요청)
  // 선생님 담당 학년은 첫 화면 선생님 칸과 같게 둔다. 바뀌면 여기도 고친다.
  window.COCOS_SUBJECTS = [
    ['수학', '김수정 선생님', '초6 ~ 중3', 'https://www.cocosedu.co.kr/2026/09/1123.html'],
    ['과학', '최유림 선생님', '초6 ~ 고3 · 통합과학·수능', 'https://www.cocosedu.co.kr/2026/09/9.html'],
    ['국어', '이태기 선생님', '중3 ~ 고3 · 내신·수능', 'https://www.cocosedu.co.kr/2026/03/blog-post_20.html']
  ];
  (function () {
    var LABEL = '코코스 교실일지';
    // 글 자신의 라벨만 본다(사이드바 라벨 목록 제외). 2026-12-06: 전체 페이지를 보다가 모든 글에 상자가 붙던 문제 수정
    function scope() {
      var b = document.querySelector('.post-body');
      return (b && b.closest('article')) || null;
    }
    function isDiary() {
      var art = scope();
      if (!art) return false;
      return [].some.call(art.querySelectorAll('a[href*="/search/label/"]'), function (a) {
        if (a.closest('.post-body')) return false;
        try { return decodeURIComponent(a.getAttribute('href')).indexOf('/search/label/' + LABEL) >= 0; } catch (e) { return false; }
      });
    }
    // 글의 과목(라벨·제목에 '과학'·'수학'·'국어')은 상자에서 뺀다 (2026-12-06 원장 요청: 과학 글에 과학 추천이 또 나오지 않게)
    function postSubjects() {
      var art = scope();
      var t = [].map.call(art ? art.querySelectorAll('a[href*="/search/label/"]') : [], function (a) {
        if (a.closest('.post-body')) return '';
        try { return decodeURIComponent(a.getAttribute('href')).split('/search/label/')[1] || ''; } catch (e) { return ''; }
      }).join(' ');
      var h1 = art && art.querySelector('h1, .post-title, .entry-title');
      t += ' ' + (h1 ? h1.textContent : '');
      return window.COCOS_SUBJECTS.filter(function (s) { return t.indexOf(s[0]) >= 0; }).map(function (s) { return s[0]; });
    }
    function box() {
      var mine = postSubjects();
      var list = window.COCOS_SUBJECTS.filter(function (s) { return mine.indexOf(s[0]) < 0; });
      var d = document.createElement('div');
      d.className = 'cocos-subjects';
      d.style.cssText = 'box-sizing:border-box;max-width:100%;margin:28px 0 8px;padding:18px 18px 16px;background:#f5f7fb;border:1px solid #dfe3ec;border-radius:14px;';
      var h = '<div style="font-size:18px;font-weight:800;color:#1B2A4A;margin:0 0 4px;">' + (mine.length ? '다른 과목도, 코코스에서 함께 배웁니다' : '영어 말고도, 코코스에서 함께 배웁니다') + '</div>' +
        '<div style="font-size:14.5px;color:#5b6475;margin:0 0 12px;line-height:1.6;">과목마다 담당 선생님이 따로 지도합니다. 한 반 최대 7명, 무료 레벨테스트 후 반을 배정합니다.</div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:8px;">';
      list.forEach(function (s) {
        h += '<a href="' + s[3] + '" style="box-sizing:border-box;flex:1 1 calc(' + (list.length > 2 ? '33.333' : '50') + '% - 6px);min-width:150px;display:block;padding:12px 14px;background:#fff;border:1px solid #cdd5e3;border-radius:10px;text-decoration:none;color:#1F2430;">' +
          '<span style="display:inline-block;font-size:12.5px;font-weight:800;color:#fff;background:#1B2A4A;border-radius:6px;padding:2px 8px;margin-bottom:6px;">' + s[0] + '</span>' +
          '<span style="display:block;font-size:16px;font-weight:800;color:#1B2A4A;">' + s[1] + '</span>' +
          '<span style="display:block;font-size:13.5px;color:#5b6475;">' + s[2] + ' · 수업 소개 →</span></a>';
      });
      h += '</div><div style="font-size:14.5px;margin-top:12px;line-height:1.6;">고1은 <a href="https://www.cocosedu.co.kr/2026/11/1-5-7.html" style="color:#1B2A4A;font-weight:800;">영어·수학 통합반</a>도 있습니다.</div>';
      d.innerHTML = h;
      return d;
    }
    function put() {
      var body = document.querySelector('.post-body');
      if (!body) return false;
      if (body.querySelector('.cocos-subjects') || !isDiary()) return true;
      // 글 끝 '상담·등록 문의' 상자 바로 앞에 넣는다. 없으면 글 끝에 붙인다.
      var cta = [].filter.call(body.querySelectorAll('div'), function (x) { return x.firstElementChild && x.firstElementChild.textContent.trim() === '상담·등록 문의'; }).pop();
      if (cta) cta.parentNode.insertBefore(box(), cta); else body.appendChild(box());
      return true;
    }
    var here = location.pathname;
    if (here === '/' || here === '/index.html') return;
    if (!/^\/\d{4}\/\d{2}\//.test(here)) return;
    if (!put()) document.addEventListener('DOMContentLoaded', put);
  })();
  // 첫 화면: '코코스 교실일지' 최신 3편 (2026-12-06 원장 요청). 라벨 글을 불러와 맨 위 소개 바로 아래에 넣는다.
  (function () {
    var here = location.pathname;
    if (here !== '/' && here !== '/index.html') return;
    if (/[?&]cocos-course=/.test(location.search)) return;
    var LABEL = '코코스 교실일지';
    var ALL = '/search/label/' + encodeURIComponent(LABEL);
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function card(e) {
      var link = (e.link || []).filter(function (l) { return l.rel === 'alternate'; })[0];
      if (!link) return '';
      var html = (e.content && e.content.$t) || '';
      var m = html.match(/<img[^>]+src="([^"]+)"/i);
      var img = m ? m[1] : '';
      var no = (html.replace(/<[^>]+>/g, ' ').match(/교실일지\s*(\d{1,3})/) || [])[1];
      var d = new Date(e.published.$t);
      var date = d.getFullYear() + '. ' + (d.getMonth() + 1) + '. ' + d.getDate() + '.';
      var title = e.title.$t.replace(/^(분당\s*)?(이매동\s*)?(영어학원\s*)?코코스학원\s*[｜|]?\s*/, '');
      return '<a class="cx-diary-card" href="' + esc(link.href) + '">' +
        (img ? '<span class="cx-diary-img"><img src="' + esc(img) + '" alt="" loading="lazy"></span>' : '') +
        '<span class="cx-diary-meta">' + (no ? '교실일지 ' + esc(no) + ' · ' : '') + esc(date) + '</span>' +
        '<strong>' + esc(title) + '</strong></a>';
    }
    function build(list) {
      if (document.getElementById('cocos-diary') || !list.length) return true;
      var hero = document.getElementById('cocos-top');
      var next = document.getElementById('cocos-program');
      if (!hero && !next) return false;
      var st = document.createElement('style');
      st.textContent = '#cocos-diary{padding:56px 0 8px}' +
        '#cocos-diary .cx-diary-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}' +
        '#cocos-diary .cx-diary-card{box-sizing:border-box;display:flex;flex-direction:column;gap:8px;text-decoration:none;color:#1F2430;background:#fff;border:1px solid #dfe3ec;border-radius:14px;overflow:hidden;padding:0 0 16px;transition:transform .15s,box-shadow .15s}' +
        '#cocos-diary .cx-diary-card:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(27,42,74,.10)}' +
        '#cocos-diary .cx-diary-img{display:block;aspect-ratio:16/10;background:#eef1f6;overflow:hidden}' +
        '#cocos-diary .cx-diary-img img{width:100%;height:100%;object-fit:cover;display:block}' +
        '#cocos-diary .cx-diary-meta{padding:4px 16px 0;font-size:13px;font-weight:800;color:#2f5bd3;letter-spacing:.02em}' +
        '#cocos-diary .cx-diary-card strong{padding:0 16px;font-size:16.5px;line-height:1.5;font-weight:700;word-break:keep-all}' +
        '#cocos-diary .cx-diary-all{display:inline-block;margin-top:22px;padding:12px 20px;border:1px solid #1B2A4A;border-radius:999px;color:#1B2A4A;font-weight:700;text-decoration:none;font-size:15px}' +
        '#cocos-diary .cx-diary-all:hover{background:#1B2A4A;color:#fff}' +
        '#cocos-diary .cx-diary-foot{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;margin-top:22px}#cocos-diary .cx-diary-foot .cx-diary-all{margin-top:0}' +
        '#cocos-diary .cx-diary-subj{font-size:15px;color:#5b6475;line-height:1.7}#cocos-diary .cx-diary-subj a{color:#1B2A4A;font-weight:700;text-decoration:underline;text-underline-offset:3px}' +
        '@media (max-width:760px){#cocos-diary{padding:40px 0 4px}#cocos-diary .cx-diary-grid{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:78%;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}#cocos-diary .cx-diary-card{scroll-snap-align:start}}';
      var s = document.createElement('section');
      s.className = 'cx-section'; s.id = 'cocos-diary';
      s.innerHTML = '<div class="cx-container"><div class="cx-sectionhead"><div><span class="cx-eyebrow">NEW / 코코스 교실일지</span>' +
        '<h2 class="cx-heading">이번 주, 코코스 교실에서.</h2></div>' +
        '<p>원장이 직접 전하는 수업 기록입니다.<br />어떤 교재로, 무엇을, 어떻게 확인했는지 적습니다.</p></div>' +
        '<div class="cx-diary-grid">' + list.map(card).join('') + '</div>' +
        '<div class="cx-diary-foot"><a class="cx-diary-all" href="' + ALL + '">교실일지 전체 보기 →</a>' +
        '<span class="cx-diary-subj">영어 말고도 함께 배웁니다 · ' + (window.COCOS_SUBJECTS || []).map(function (x) { return '<a href="' + x[3] + '">' + x[0] + ' ' + x[1].replace(' 선생님', '') + ' 선생님</a>'; }).join(' · ') + '</span></div></div>';
      document.head.appendChild(st);
      if (next) next.parentNode.insertBefore(s, next); else hero.parentNode.insertBefore(s, hero.nextSibling);
      return true;
    }
    fetch('/feeds/posts/default/-/' + encodeURIComponent(LABEL) + '?alt=json&max-results=3')
      .then(function (r) { return r.json(); })
      .then(function (j) {
        var list = (j.feed && j.feed.entry) || [];
        if (!build(list)) document.addEventListener('DOMContentLoaded', function () { build(list); });
      })
      .catch(function () {});
  })();
  var box = document.getElementById('cocos-schools');
  if (!box) return;
  var path = location.pathname;
  var isLabel = path.indexOf('/search/label/') === 0; // 태그 페이지(예: 이매중 영어내신)는 큰 카드 대신 목록으로 (2026-11-21 원장님)
  // 그 밖의 페이지(글 페이지 등)에선 숨김
  if (!isLabel && path !== '/' && path !== '/index.html') { box.style.display = 'none'; return; }

  // [구분, 학교 이름, 제목에서 찾을 말] — 이 순서로 목록에 놓여요 (초 → 중 → 고)
  var SCHOOLS = [
    ['초등', '하탑초', /하탑초/],
    ['초등', '돌마초', /돌마초/],
    ['중등', '이매중', /이매중/],
    ['중등', '매송중', /매송중/],
    ['중등', '야탑중', /야탑중/],
    ['중등', '하탑중', /하탑중/],
    ['중등', '송림중', /송림중/],
    ['고등', '태원고', /태원고/],
    ['고등', '송림고', /송림고/],
    ['고등', '이매고', /이매고/],
    ['고등', '돌마고', /돌마고/],
    ['고등', '야탑고', /야탑고/],
    ['고등', '판교고', /판교고/]
  ];

  var SUBJ = ['영어', '수학', '과학', '국어']; // 과목 버튼 순서 (중등·고등은 네 과목 모두)
  var SUBJ_E = ['영어', '수학']; // 초등은 영어·수학 두 버튼을 늘 (2026-11-29 원장님)

  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  // 글 목록 날짜는 미국 시간으로 와서 한국 날짜로 바꿔요
  var kst = function (t) { var d = new Date(t); return isNaN(d) ? '' : new Date(d.getTime() + 9 * 3600e3).toISOString().slice(0, 10).replace(/-/g, '.'); };
  var B = 'box-sizing:border-box;max-width:100%;';

  function load(start, acc, label) {
    return fetch('/feeds/posts/summary' + (label ? '/-/' + encodeURIComponent(label) : '') + '?alt=json&max-results=150&start-index=' + start)
      .then(function (r) { return r.json(); })
      .then(function (j) {
        var es = (j.feed && j.feed.entry) || [];
        es.forEach(function (e) {
          var a = (e.link || []).filter(function (l) { return l.rel === 'alternate'; })[0];
          if (a) acc.push({ t: e.title.$t, u: a.href, d: kst(e.published.$t) });
        });
        return es.length === 150 && start < 1500 ? load(start + 150, acc, label) : acc;
      });
  }

  // 학년: 제목의 '고1·중3·초5' 또는 '2학년' (범위 '3~6학년'·학년 표시 없음은 '기타') — 2026-11-21 원장님: 학년별로 보이게
  var GRADE_RE = /(?:^|[^~\d])(?:고|중|초)\s*([1-6])(?![\d~]|\s*학기)|(?:^|[^~\d])([1-6])\s*학년/; // '돌마초 2학기'를 초2로 읽지 않게 (2026-11-29) // 옛 아이폰 사파리도 되게 뒤보기(?<!) 안 씀
  var gradeOf = function (t) { var m = t.match(GRADE_RE); return m ? (m[1] || m[2]) + '학년' : '기타'; };
  var tabBtn = 'margin:0 6px 6px 0;padding:3px 10px;border:1px solid #e0e6ee;border-radius:4px;font:inherit;font-size:13px;cursor:pointer;';

  // 펼친 학교정보: 학년 탭 + 글 목록 (목록은 높이를 정해 두고 안에서 스크롤 → 페이지가 길게 밀려 내려가지 않게)
  function drawPanel(panel, ps, full) {
    var groups = {}, order = [];
    ps.forEach(function (p) { var g = gradeOf(p.t); if (!groups[g]) { groups[g] = []; order.push(g); } groups[g].push(p); });
    order.sort(function (a, b) { return (a === '기타') - (b === '기타') || a.localeCompare(b); });
    var tabs = order.length > 1 ? ['전체'].concat(order) : [];
    function draw(sel) {
      var list = sel === '전체' ? ps : groups[sel];
      panel.innerHTML = (tabs.length ? '<div style="' + B + 'padding:10px 0 4px">' + tabs.map(function (g) {
        var on = g === sel, n = g === '전체' ? ps.length : groups[g].length;
        return '<button type="button" data-g="' + g + '" style="' + tabBtn + (on ? 'background:#2456c7;color:#fff;border-color:#2456c7' : 'background:#f1f5fb;color:#2456c7') + '">' + g + ' ' + n + '</button>';
      }).join('') + '</div>' : '')
        + '<div style="' + B + 'width:100%;' + (full ? '' : 'max-height:300px;overflow-y:auto;') + 'border-bottom:1px solid #dbe3ec">' + listHtml(list) + '</div>';
      [].forEach.call(panel.querySelectorAll('button[data-g]'), function (b) { b.onclick = function () { draw(b.getAttribute('data-g')); }; });
    }
    draw(tabs.length ? '전체' : order[0]);
  }

  // 아직 글이 없는 과목: 준비 중 + 상담 안내 (학교 홈페이지 자료로 채워 가요)
  function drawEmpty(panel, school, subj) {
    var a = 'display:inline-block;margin:4px 6px 0 0;padding:7px 14px;border-radius:6px;font-size:14px;font-weight:700;text-decoration:none;';
    panel.innerHTML = '<div style="' + B + 'width:100%;padding:14px 16px;margin:0 0 4px;background:#f6f8fc;border-bottom:1px solid #dbe3ec;color:#142943;line-height:1.7;word-break:keep-all">'
      + '<b>' + esc(school) + ' ' + esc(subj) + '</b> 자료는 준비 중이에요.<br>'
      + '<span style="font-size:14px;color:#53647a">시험 범위·교과서·평가계획이 궁금하시면 편하게 물어보세요. 학교별로 확인해서 안내해 드려요.</span><br>'
      + '<a href="https://talk.naver.com/profile/c/cocos" target="_blank" rel="noopener" style="' + a + 'background:#2456c7;color:#fff">💬 톡톡으로 묻기</a>'
      + '<a href="tel:0317060505" style="' + a + 'background:#fff;color:#2456c7;border:1px solid #c9d6ee">📞 031-706-0505</a></div>';
  }

  function listHtml(ps) {
    return '<ul style="' + B + 'width:100%;margin:0;padding:0 0 4px;list-style:none">' + ps.map(function (p, i) {
      return '<li style="' + B + 'display:flex;gap:12px;align-items:baseline;padding:9px 0;' + (i ? 'border-top:1px solid #eef2f7' : '') + '">'
        + '<a href="' + esc(p.u) + '" style="flex:1;min-width:0;color:#142943;text-decoration:none;font-size:15px;line-height:1.55">' + esc(p.t) + '</a>'
        + '<span style="flex:none;color:#8a97a8;font-size:12px">' + esc(p.d) + '</span></li>';
    }).join('') + '</ul>';
  }

  // ① 첫 화면 소개의 학교 목록에 합치기
  function merge(list, by) {
    box.style.display = 'none';
    var rows = {};
    [].forEach.call(list.querySelectorAll('.cx-schoolrow'), function (r) {
      var s = r.querySelector('strong'); if (s) rows[s.textContent.trim()] = r;
    });
    var first = list.firstChild;
    SCHOOLS.forEach(function (s) {
      var name = s[1], ps = by[name], full = true; // 글이 없어도 줄·과목 버튼을 보여요 (2026-11-29 원장님)
      var row = rows[name];
      if (!row) { // 목록에 없는 학교는 같은 모양으로 새 줄
        row = document.createElement('div');
        row.className = 'cx-schoolrow';
        row.innerHTML = '<strong>' + esc(name) + '</strong><div></div>';
      }
      list.insertBefore(row, first); // SCHOOLS 순서대로 맨 앞부터 다시 세움 (목록에만 있는 학교는 뒤에 그대로)
      var chips = row.querySelector('div') || row.appendChild(document.createElement('div'));
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cx-chip';
      btn.setAttribute('aria-expanded', 'false');
      btn.style.cssText = 'font:inherit;font-size:13px;cursor:pointer;border-style:solid;margin:0'; // 간격은 테마의 gap(8px)
      btn.innerHTML = '학교정보 ' + ps.length + ' <span aria-hidden="true">▾</span>';
      chips.appendChild(btn);
      if (!ps.length) btn.style.display = 'none';
      var panel = document.createElement('div');
      panel.style.cssText = B + 'width:100%;display:none;margin-top:-1px';
      row.parentNode.insertBefore(panel, row.nextSibling);
      // 과목 버튼 (2026-11-29 원장님: 영어 글이 있는데 '영어' 버튼이 없는 학교) — 테마에 이미 있는 과목은 그대로 두고,
      // 없는 과목만 제목에 그 과목 이름이 든 글이 있으면 붙여요. 누르면 그 과목 글만 아래에 펼쳐요.
      var shown = null, all = [btn];
      function toggle(b, list) {
        var open = !(panel.style.display === 'block' && shown === b);
        if (open) { if (list.length) drawPanel(panel, list); else drawEmpty(panel, name, b.textContent.trim()); }
        panel.style.display = open ? 'block' : 'none';
        shown = open ? b : null;
        all.forEach(function (x) {
          var on = open && x === b;
          x.setAttribute('aria-expanded', on ? 'true' : 'false');
          var arrow = x.querySelector('span'); if (arrow) arrow.textContent = on ? '▴' : '▾';
          x.style.background = on ? '#2456c7' : ''; x.style.color = on ? '#fff' : '';
        });
      }
      btn.onclick = function () { toggle(btn, ps); };
      var have = [].map.call(chips.children, function (c) { return c.textContent.trim(); });
      (s[0] === '초등' ? SUBJ_E : SUBJ).forEach(function (sj) {
        if (have.indexOf(sj) >= 0) return;
        var sp = ps.filter(function (p) { return p.t.indexOf(sj) >= 0; });
        if (!sp.length && !full) return;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'cx-chip'; b.textContent = sj;
        b.setAttribute('aria-expanded', 'false');
        b.style.cssText = 'font:inherit;font-size:13px;cursor:pointer;border-style:solid;margin:0';
        b.onclick = function () { toggle(b, sp); };
        chips.insertBefore(b, btn); all.push(b);
      });
      var nm = row.querySelector('strong'); if (nm) { nm.style.whiteSpace = 'nowrap'; nm.style.flex = 'none'; } // 휴대폰에서 '이매/중'으로 꺾이지 않게
      // 줄 사이에 끼운 패널이 다음 순서 줄보다 먼저 오도록, 다음 학교는 패널 뒤에서 시작
      row.setAttribute('data-lv', s[0]); panel.setAttribute('data-lv', s[0]);
      first = panel.nextSibling;
    });
    // 초등·중등·고등 탭 (2026-11-21 원장님: '출발점으로' 제목 아래 탭으로) — 고른 구분의 학교 줄만 보여요
    var lvs = ['초등', '중등', '고등'].filter(function (g) { return list.querySelector('.cx-schoolrow[data-lv="' + g + '"]'); });
    if (lvs.length < 2) return;
    var tabs = document.createElement('div');
    tabs.setAttribute('role', 'tablist');
    tabs.style.cssText = B + 'width:100%;display:flex;gap:8px;margin:0 0 16px';
    list.parentNode.insertBefore(tabs, list);
    function pick(g) {
      [].forEach.call(tabs.children, function (b) {
        var on = b.getAttribute('data-lv') === g;
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.style.background = on ? '#142943' : '#fff'; b.style.color = on ? '#fff' : '#142943'; b.style.borderColor = on ? '#142943' : '#dbe3ec';
      });
      [].forEach.call(list.children, function (el) {
        var lv = el.getAttribute('data-lv');
        if (!lv) return; // 원래 목록에만 있던 줄은 늘 보임
        if (el.classList.contains('cx-schoolrow')) el.style.display = lv === g ? '' : 'none';
        else if (lv !== g && el.style.display !== 'none') { // 다른 구분의 펼친 목록은 접기 (버튼을 눌러 닫아 버튼 모양도 함께 되돌림)
          var b = el.previousSibling && el.previousSibling.querySelector && el.previousSibling.querySelector('button[aria-expanded="true"]');
          if (b) b.click(); else el.style.display = 'none';
        }
      });
      try { sessionStorage.setItem('cocos-lv', g); } catch (e) {}
    }
    lvs.forEach(function (g) {
      var n = list.querySelectorAll('.cx-schoolrow[data-lv="' + g + '"]').length;
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('data-lv', g);
      b.style.cssText = B + 'flex:1 1 0;min-height:44px;padding:8px 10px;border:1px solid #dbe3ec;border-radius:4px;font:inherit;font-size:16px;font-weight:700;cursor:pointer';
      b.innerHTML = g + ' <small style="font-weight:400;opacity:.7">' + n + '</small>';
      b.onclick = function () { pick(g); };
      tabs.appendChild(b);
    });
    var saved = ''; try { saved = sessionStorage.getItem('cocos-lv') || ''; } catch (e) {}
    pick(lvs.indexOf(saved) > -1 ? saved : lvs[0]);
  }

  // ② 목록이 없을 때: 따로 상자
  function standalone(by) {
    box.innerHTML = '<div style="' + B + 'width:100%;overflow:hidden;border:1px solid #dbe3ec;border-top:4px solid #2456c7;background:#fff;padding:20px 18px;margin:18px 0;color:#142943;line-height:1.7;word-break:keep-all">'
      + '<h2 style="margin:0 0 12px;font-size:21px;color:#142943">학교별 글 모아 보기</h2><div class="cs-list"></div></div>';
    var wrap = box.querySelector('.cs-list');
    SCHOOLS.forEach(function (s) {
      var ps = by[s[1]]; if (!ps.length) return;
      var d = document.createElement('details');
      d.style.cssText = B + 'border-top:1px solid #dbe3ec;padding:10px 0';
      d.innerHTML = '<summary style="cursor:pointer;font-weight:700">' + esc(s[1]) + ' <small style="color:#53647a;font-weight:400">학교정보 ' + ps.length + '</small></summary><div></div>';
      drawPanel(d.querySelector('div'), ps);
      wrap.appendChild(d);
    });
  }

  // ③ 태그 페이지: 카드 목록을 숨기고 학년 탭 + 글 목록으로
  function labelPage() {
    box.style.display = 'none';
    var posts = document.querySelector('#Blog1 .blog-posts');
    if (!posts) return;
    var label = decodeURIComponent(path.slice('/search/label/'.length).split('/')[0]);
    load(1, [], label).then(function (ps) {
      if (!ps.length) return; // 못 읽으면 원래 카드 그대로
      var wrap = document.createElement('div');
      wrap.style.cssText = B + 'width:100%;margin:8px 0 28px;color:#142943;line-height:1.7;word-break:keep-all;border-top:2px solid #142943';
      wrap.innerHTML = '<p style="margin:12px 0 0;font-size:14px;color:#53647a">글 ' + ps.length + '개</p><div></div>';
      posts.parentNode.insertBefore(wrap, posts);
      posts.style.display = 'none';
      var pager = document.querySelector('#Blog1 .blog-pager'); if (pager) pager.style.display = 'none';
      drawPanel(wrap.lastChild, ps, true);
    }).catch(function () {});
  }
  if (isLabel) { labelPage(); return; }

  load(1, []).then(function (posts) {
    var by = {};
    SCHOOLS.forEach(function (s) { by[s[1]] = posts.filter(function (p) { return s[2].test(p.t); }); });
    var list = document.querySelector('#cocos-school .cx-school-list');
    if (list) merge(list, by); else standalone(by);
  }).catch(function () { box.style.display = 'none'; });
})();
