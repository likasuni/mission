/* 새 자료 알림 버튼 (#push-btn): 구독하면 원장님이 자료를 올릴 때 휴대폰·PC 로 알림이 와요.
   아이폰은 '홈 화면에 추가'한 자료실 아이콘으로 열어야 알림을 켤 수 있어요 (iOS 16.4 이상). */
(function () {
  var FN = 'https://iiyhmskvdjgstoikonwu.supabase.co/functions/v1/push';
  var KEY = 'BNanG8J9rFSAYaR5PEI4VsWkOsWM0rIkSnnPMGzPAL07jte7xwrS3owgePJ1nW5Aetz7zV8ruhV6n9Jort-DXv8'; // 공개키 (비밀 아님)
  var btns = document.querySelectorAll('.push-btn');
  recent();
  var state = { on: false };
  window.likaPush = { supported: false, isOn: function () { return state.on; }, click: function () { return click(); } }; // lib.js 의 '알림 켜기' 권유 칸에서 씀
  if (!btns.length && !document.getElementById('note-req') && !document.querySelector('.hero')) return;
  var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var app = navigator.standalone || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
  var ok = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  if (!ok && !ios) { btns.forEach(function (b) { b.style.display = 'none'; }); return; }
  window.likaPush.supported = true;

  function set(on) { state.on = on; document.querySelectorAll('.push-ask').forEach(function (a) { if (on) a.remove(); }); btns.forEach(function (b) { b.classList.toggle('on', on); b.title = on ? '새 자료 알림 켜짐' : '새 자료 알림 받기'; var t = b.querySelector('.pt'); if (t) t.textContent = on ? '알림 켜짐' : '새 자료 알림 받기'; }); }
  function key(s) { var p = '='.repeat((4 - s.length % 4) % 4), r = atob((s + p).replace(/-/g, '+').replace(/_/g, '/')), a = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) a[i] = r.charCodeAt(i); return a; }
  function post(action, sub) { return fetch(FN, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: action, sub: sub }) }); }
  function mark(v) { try { v ? localStorage.setItem('push-sync', v) : localStorage.removeItem('push-sync'); } catch (e) { /* 무시 */ } }
  function today() { return new Date().toISOString().slice(0, 10); }

  if (ok) navigator.serviceWorker.register('/sw.js').then(function (r) { r.update().catch(function () {}); return r.pushManager.getSubscription(); }).then(function (s) {
    var on = !!s && Notification.permission === 'granted'; set(on);
    var last = ''; try { last = localStorage.getItem('push-sync') || ''; } catch (e) { /* 무시 */ }
    if (on && last !== today()) post('subscribe', s.toJSON()).then(function (r) { if (r.ok) mark(today()); }); // 하루 한 번 서버 구독 정보 확인
  }).catch(function () {});

  async function click() {
    if (!ok || (ios && !app)) {
      alert('아이폰·아이패드는 이렇게 해 주세요.\n\n1. 사파리 아래쪽 공유 버튼(네모 위 화살표)\n2. "홈 화면에 추가"\n3. 홈 화면의 "리카수니" 아이콘으로 열기\n4. 이 알림 버튼 다시 누르기\n\n(iOS 16.4 이상에서 돼요)');
      return;
    }
    var reg = await navigator.serviceWorker.ready, s = await reg.pushManager.getSubscription();
    if (s && Notification.permission === 'granted') {
      if (confirm('새 자료 알림을 끌까요?')) { await post('unsubscribe', s.toJSON()).catch(function () {}); await s.unsubscribe(); mark(''); set(false); }
      return;
    }
    var p = await Notification.requestPermission();
    if (p !== 'granted') { alert('알림이 꺼져 있어요. 브라우저 설정에서 data.likasuni.com 의 알림을 "허용"으로 바꾼 뒤 다시 눌러 주세요.'); return; }
    try {
      s = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key(KEY) });
      var r = await post('subscribe', s.toJSON());
      if (!r.ok) throw new Error(r.status);
      mark(today()); set(true);
      alert('알림을 켰어요! 새 분석노트·해설이 올라오면 바로 알려 드릴게요.');
    } catch (e) { alert('알림을 켜지 못했어요. 잠시 뒤 다시 눌러 주세요.'); }
  }
  btns.forEach(function (b) { b.addEventListener('click', click); });

  // 첫 화면 '공지사항' (#push-news, 옛 '최근 알림'): 공지(빌드 때 그림) + 알림을 날짜순으로, 처음 1개만 보이고 나머지는 '이전 공지 보기'
  function recent() {
    var box = document.getElementById('push-news');
    if (!box) return;
    // 가장 새 공지 1개만 먼저 보이고, '이전 공지 보기'와 첫 화면 띠의 '공지사항' 버튼([data-pn-open])이 전체를 펼쳐요 (2026-12-01)
    var SHOW = 1, total = 0;
    function lab() { return box.classList.contains('open') ? '접기 ▴' : '이전 공지 ' + (total - SHOW) + '개 보기 ▾'; }
    function more(n) {
      total = n;
      var cnt = document.querySelector('[data-pn-count]'); if (cnt && n) cnt.textContent = '최근 ' + n + '개 · 알림 켜는 법';
      var old = box.querySelector('.pn-more'); if (old) old.remove();
      if (n <= SHOW) return;
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'pn-more'; b.textContent = lab();
      b.onclick = function () { box.classList.toggle('open'); b.textContent = lab(); };
      box.appendChild(b);
    }
    [].forEach.call(document.querySelectorAll('[data-pn-open]'), function (x) {
      x.addEventListener('click', function (ev) { // 누르면 공지 칸이 열리고, 다시 누르면 닫혀요 (첫 화면에선 평소에 숨겨 둠)
        ev.preventDefault();
        var o = box.classList.toggle('open'); x.setAttribute('aria-expanded', o ? 'true' : 'false');
        var b = box.querySelector('.pn-more'); if (b) b.textContent = lab();
        if (o && box.scrollIntoView) box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      });
    });
    fetch(FN, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"action":"recent"}' })
      .then(function (r) { return r.json(); }).then(function (j) {
        var it = (j && j.items) || [];
        var esc = function (t) { return String(t || '').replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
        var ul = box.querySelector('ul');
        // 공지(빌드 때 그려 둔 li[data-t]) + 알림을 날짜순으로 합침 (2026-11-29 '공지사항')
        var rows = [].slice.call(ul.querySelectorAll('li[data-t]')).map(function (li) { return { t: li.getAttribute('data-t'), h: li.outerHTML }; });
        it.forEach(function (x) {
          var d = new Date(x.created_at), when = (d.getMonth() + 1) + '/' + d.getDate();
          var kst = new Date(d.getTime() + 9 * 3600e3).toISOString().slice(0, 10) + 'T' + d.toISOString().slice(11, 19);
          var href = String(x.url || '/').replace(/^https:\/\/data\.likasuni\.com/, '') || '/';
          rows.push({ t: kst, h: '<li data-t="' + kst + '"><a href="' + esc(href) + '"><span class="pn-d">' + when + '</span><b>' + esc(x.title) + '</b><span class="pn-b">' + esc(x.body) + '</span></a></li>' });
        });
        if (!rows.length) return;
        rows.sort(function (a, b) { return a.t < b.t ? 1 : a.t > b.t ? -1 : 0; });
        rows = rows.slice(0, 10);
        ul.innerHTML = rows.map(function (r) { return r.h; }).join('');
        more(rows.length);
        box.hidden = false;
      }).catch(function () { more(box.querySelectorAll('li[data-t]').length); }); // 알림 목록을 못 불러와도 공지(빌드 때 그린 것)는 펼칠 수 있게
  }
})();
