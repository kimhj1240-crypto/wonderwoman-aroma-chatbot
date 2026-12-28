# -*- coding: utf-8 -*-
"""📕 회원용 레시피북 v8 — 보기 전용 페이지 뷰어 (2026-12-23, 2단계)
- 전체본 PDF 링크(새 창)를 없애고, books/pages/p001~p304.webp 를 카드 안 뷰어로만 넘겨 본다
- 현재 쪽 ±2쪽만 loading="lazy" 미리 받기 · 이전/다음 · 쪽 번호 · 슬라이더 · 스와이프 · ✕ 닫기
- 길게 눌러 저장/이미지 저장 메뉴 차단(user-select/touch-callout/투명 오버레이/draggable/contextmenu)
- 잠금(비밀번호 '천사') · localStorage 기억 로직은 그대로
"""
p = 'index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)

# ─────────────────────────────────────────────────────────────
# 1) CSS: 뷰어 스타일 추가 (rb-shake 애니메이션 뒤)
# ─────────────────────────────────────────────────────────────
anchor_css = "  @keyframes rbShake{0%,100%{transform:translateX(0)}30%{transform:translateX(-3px)}70%{transform:translateX(3px)}}\n"
assert s.count(anchor_css) == 1
viewer_css = anchor_css + """
  /* 📕 레시피북 보기 전용 페이지 뷰어 (2026-12-23) */
  .rb-view{position:relative;margin-top:8px;padding:8px;border:1.5px solid #C9DFD2;border-radius:12px;background:#F7FBF8;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
  .rb-view[hidden]{display:none}
  .rb-vtop{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .rb-vcnt{font-size:13px;font-weight:800;color:#17452D;font-variant-numeric:tabular-nums}
  .rb-vclose{flex:0 0 auto;margin:0;padding:6px 10px;border-radius:8px;border:1.5px solid #C9DFD2;background:#fff;color:#2F5D46;font-family:inherit;font-size:12.5px;font-weight:800;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}
  .rb-vclose:active{opacity:.85}
  .rb-stage{position:relative;margin-top:7px;border-radius:8px;overflow:hidden;border:1px solid #D7E4DB;background:#fff;touch-action:pan-y pinch-zoom}
  .rb-img{display:block;width:100%;height:auto;pointer-events:none;-webkit-user-drag:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
  .rb-shield{position:absolute;top:0;right:0;bottom:0;left:0;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
  .rb-vnav{display:flex;gap:7px;margin-top:8px}
  .rb-vbtn{flex:1 1 0;margin:0;padding:11px 8px;border-radius:10px;border:1.5px solid #2F7A4F;background:#fff;color:#17452D;font-family:inherit;font-size:13.5px;font-weight:800;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}
  .rb-vbtn:active{opacity:.85}
  .rb-vbtn[disabled]{opacity:.38;cursor:default}
  .rb-range{display:block;width:100%;height:28px;margin:9px 0 0;padding:0;background:transparent;accent-color:#2F5D46;cursor:pointer}
  .rb-vjump{display:flex;align-items:center;gap:7px;margin-top:4px}
  .rb-vjl{flex:0 0 auto;font-size:12.5px;font-weight:800;color:#5F8470}
  .rb-num{flex:1 1 auto;min-width:0;box-sizing:border-box;margin:0;padding:8px 10px;border:1.5px solid #C9DFD2;border-radius:9px;background:#fff;color:#17452D;font-family:inherit;font-size:16px;line-height:1.3;outline:none;-webkit-appearance:none;appearance:none}
  .rb-num:focus{border-color:#2F7A4F;box-shadow:0 0 0 3px rgba(47,122,79,.13)}
  .rb-vgo{flex:0 0 auto;margin:0;padding:9px 14px;border-radius:9px;border:1.5px solid #2F5D46;background:#2F5D46;color:#fff;font-family:inherit;font-size:13px;font-weight:800;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}
  .rb-vgo:active{opacity:.9}
  .rb-vmsg{margin-top:5px;font-size:12px;font-weight:700;color:#B0563F;line-height:1.4}
  .rb-vmsg:empty{display:none}
  .rb-vnote{margin-top:6px;font-size:11.5px;font-weight:600;color:#7B9487;line-height:1.45;text-align:center;word-break:keep-all}
  .rb-pre{position:absolute;left:0;top:0;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none}
  .rb-pre img{display:block;width:1px;height:1px;border:0}
"""
s = s.replace(anchor_css, viewer_css, 1)

# ─────────────────────────────────────────────────────────────
# 2) rb JS 블록 전체 교체 (주석 시작 ~ blockHTML 앞까지)
# ─────────────────────────────────────────────────────────────
start_marker = "  /* ══════════════════════════════════════════════════════════\n     📕 회원용 레시피북 v8 (2026-12-23)"
end_marker = "\n  function blockHTML(b){"
i = s.find(start_marker)
assert i >= 0 and s.count(start_marker) == 1
j = s.find(end_marker, i)
assert j > i and s.count(end_marker) == 1

new_rb_js = r"""  /* ══════════════════════════════════════════════════════════
     📕 회원용 레시피북 v8 (2026-12-23)
     - 미리보기(6쪽 PDF)는 누구나 · 전체본(304쪽)은 회원 비밀번호로 잠금
     - 전체본은 PDF 링크 대신 books/pages/p001~p304.webp 를 카드 안 페이지 뷰어로만 넘겨 본다
     - 뷰어: ◀ 이전 / 다음 ▶ · 쪽 표시 · 쪽 번호 입력 · 슬라이더 · 좌우 스와이프 · ✕ 닫기
     - 현재 쪽 ±2쪽만 loading="lazy" 로 미리 받아 폰 데이터를 아낀다
     - 길게 눌러 저장 메뉴 차단: user-select/touch-callout · 투명 오버레이 · draggable=false · contextmenu
     - 공개 페이지(GitHub Pages)라 정식 보안은 아님. 잠금을 통과해야만 뷰어 DOM이 생긴다
     - 잠금 해제는 localStorage(ww_chatbot_rb8_v1)에 기억해 다음 방문엔 다시 묻지 않는다
     ══════════════════════════════════════════════════════════ */
  var RB_KEY = 'ww_chatbot_rb8_v1';
  var RB_PASS = String.fromCharCode(0xCC9C, 0xC0AC);   /* 회원 비밀번호 (한글 두 글자) */
  var RB_PREVIEW = 'books/rb8p-z97q9f.pdf';
  var RB_COVER = 'books/rb8c-g8cdv3.jpg';
  var RB_PAGES = 304;
  var RB_PAGE_BASE = 'books/pages/';
  var RB_OPEN_LABEL = '📖 전체본 보기 (304쪽)';

  function rbPageUrl(n){
    n = parseInt(n, 10) || 1;
    if (n < 1) n = 1;
    if (n > RB_PAGES) n = RB_PAGES;
    var s = String(n);
    while (s.length < 3) s = '0' + s;
    return RB_PAGE_BASE + 'p' + s + '.webp';
  }
  function rbIsUnlocked(){
    return lsGet(RB_KEY) === '1';
  }
  function rbWrapOf(el){
    var n = el;
    while (n && n.getAttribute){
      if (n.getAttribute('data-rb-wrap') !== null) return n;
      n = n.parentNode;
    }
    return null;
  }
  function rbViewerOf(el){
    var wrap = rbWrapOf(el);
    return wrap ? wrap.querySelector('[data-rb-view]') : null;
  }
  function rbOpenBtnHTML(){
    return '<button type="button" class="rb-btn rb-full" data-rb-openbook="1">' + RB_OPEN_LABEL + '</button>';
  }
  function rbViewerHTML(){
    return '<div class="rb-vtop">' +
             '<span class="rb-vcnt" data-rb-count="1">1 / ' + RB_PAGES + '</span>' +
             '<button type="button" class="rb-vclose" data-rb-vclose="1" aria-label="레시피북 뷰어 닫기">✕ 닫기</button>' +
           '</div>' +
           '<div class="rb-stage" data-rb-stage="1">' +
             '<img class="rb-img" data-rb-img="1" alt="레시피북 1쪽" loading="lazy" decoding="async" draggable="false">' +
             '<div class="rb-shield" aria-hidden="true"></div>' +
           '</div>' +
           '<div class="rb-vnav">' +
             '<button type="button" class="rb-vbtn" data-rb-prev="1">◀ 이전</button>' +
             '<button type="button" class="rb-vbtn" data-rb-next="1">다음 ▶</button>' +
           '</div>' +
           '<input type="range" class="rb-range" data-rb-range="1" min="1" max="' + RB_PAGES + '" step="1" value="1" aria-label="쪽 이동 슬라이더">' +
           '<div class="rb-vjump">' +
             '<span class="rb-vjl">쪽 번호</span>' +
             '<input type="number" class="rb-num" data-rb-num="1" min="1" max="' + RB_PAGES + '" inputmode="numeric" pattern="[0-9]*" value="1" placeholder="1~' + RB_PAGES + '" aria-label="쪽 번호">' +
             '<button type="button" class="rb-vgo" data-rb-jump="1">이동</button>' +
           '</div>' +
           '<div class="rb-vmsg" data-rb-vmsg="1"></div>' +
           '<div class="rb-vnote">손가락으로 벌려 크게 보거나, 좌우로 밀어 넘길 수 있어요</div>' +
           '<div class="rb-pre" data-rb-pre="1" aria-hidden="true"></div>';
  }
  function rbPreload(view, cur){
    var pre = view.querySelector('[data-rb-pre]');
    if (!pre) return;
    var want = [];
    for (var d = -2; d <= 2; d++){
      var n = cur + d;
      if (n >= 1 && n <= RB_PAGES && n !== cur) want.push(n);
    }
    var imgs = pre.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++){
      var pg = parseInt(imgs[i].getAttribute('data-pg'), 10);
      if (want.indexOf(pg) < 0 && imgs[i].parentNode === pre) pre.removeChild(imgs[i]);
    }
    for (var j = 0; j < want.length; j++){
      var wn = want[j];
      if (pre.querySelector('img[data-pg="' + wn + '"]')) continue;
      var im = document.createElement('img');
      im.setAttribute('data-pg', String(wn));
      im.setAttribute('loading', 'lazy');
      im.setAttribute('decoding', 'async');
      im.setAttribute('draggable', 'false');
      im.setAttribute('alt', '');
      im.setAttribute('aria-hidden', 'true');
      im.src = rbPageUrl(wn);
      pre.appendChild(im);
    }
  }
  function rbShowPage(wrap, n){
    var view = wrap ? wrap.querySelector('[data-rb-view]') : null;
    if (!view) return;
    n = parseInt(n, 10) || 1;
    if (n < 1) n = 1;
    if (n > RB_PAGES) n = RB_PAGES;
    view.setAttribute('data-rb-cur', String(n));
    var img = view.querySelector('[data-rb-img]');
    if (img){
      var url = rbPageUrl(n);
      if (img.getAttribute('src') !== url) img.setAttribute('src', url);
      img.setAttribute('alt', '레시피북 ' + n + '쪽');
    }
    var cnt = view.querySelector('[data-rb-count]');
    if (cnt) cnt.textContent = n + ' / ' + RB_PAGES;
    var rng = view.querySelector('[data-rb-range]');
    if (rng && parseInt(rng.value, 10) !== n) rng.value = n;
    var num = view.querySelector('[data-rb-num]');
    if (num) num.value = n;
    var pv = view.querySelector('[data-rb-prev]');
    if (pv) pv.disabled = (n <= 1);
    var nx = view.querySelector('[data-rb-next]');
    if (nx) nx.disabled = (n >= RB_PAGES);
    var vm = view.querySelector('[data-rb-vmsg]');
    if (vm) vm.textContent = '';
    rbPreload(view, n);
  }
  function rbOpenViewer(wrap){
    if (!wrap) return;
    var open = wrap.querySelector('[data-rb-open]');
    if (!open) return;
    var view = wrap.querySelector('[data-rb-view]');
    if (!view){
      view = document.createElement('div');
      view.className = 'rb-view';
      view.setAttribute('data-rb-view', '1');
      view.hidden = true;
      view.innerHTML = rbViewerHTML();
      open.appendChild(view);
      rbBindSwipe(view, wrap);
    }
    var cur = parseInt(view.getAttribute('data-rb-cur'), 10) || 1;
    rbShowPage(wrap, cur);
    view.hidden = false;
  }
  function rbCloseViewer(wrap){
    var view = wrap ? wrap.querySelector('[data-rb-view]') : null;
    if (view) view.hidden = true;
  }
  function rbStepPage(wrap, d){
    var view = wrap ? wrap.querySelector('[data-rb-view]') : null;
    if (!view) return;
    var cur = parseInt(view.getAttribute('data-rb-cur'), 10) || 1;
    rbShowPage(wrap, cur + d);
  }
  function rbJumpNum(wrap){
    var view = wrap ? wrap.querySelector('[data-rb-view]') : null;
    if (!view) return;
    var num = view.querySelector('[data-rb-num]');
    var cur = parseInt(view.getAttribute('data-rb-cur'), 10) || 1;
    var n = parseInt(num ? num.value : '', 10);
    if (!n || n < 1 || n > RB_PAGES){
      var vm = view.querySelector('[data-rb-vmsg]');
      if (vm) vm.textContent = '1~' + RB_PAGES + ' 사이 쪽 번호를 넣어 주세요';
      if (num) num.value = cur;
      return;
    }
    rbShowPage(wrap, n);
    if (num && num.blur) num.blur();
  }
  function rbRangePreview(el){
    var view = rbViewerOf(el);
    if (!view) return;
    var cnt = view.querySelector('[data-rb-count]');
    if (cnt) cnt.textContent = String(el.value) + ' / ' + RB_PAGES;
  }
  function rbBindSwipe(view, wrap){
    var stage = view.querySelector('[data-rb-stage]');
    if (!stage || !stage.addEventListener) return;
    var sx = 0, sy = 0, st = 0, multi = false;
    stage.addEventListener('touchstart', function(ev){
      var ts = ev.touches;
      if (!ts || ts.length !== 1){ multi = true; return; }
      multi = false;
      sx = ts[0].clientX; sy = ts[0].clientY; st = (new Date()).getTime();
    }, {passive: true});
    stage.addEventListener('touchend', function(ev){
      if (multi){ multi = false; return; }
      var ts = ev.changedTouches;
      if (!ts || !ts.length) return;
      var dx = ts[0].clientX - sx, dy = ts[0].clientY - sy, dt = (new Date()).getTime() - st;
      if (dt < 700 && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4){
        rbStepPage(wrap, dx < 0 ? 1 : -1);
      }
    }, {passive: true});
  }
  function rbShowOpen(wrap){
    if (!wrap) return;
    var lock = wrap.querySelector('[data-rb-lock]');
    var open = wrap.querySelector('[data-rb-open]');
    var subl = wrap.querySelector('[data-rb-sublock]');
    if (subl) subl.textContent = '🔓 전체본 · 304쪽 — 잠금 해제됨';
    if (lock) lock.hidden = true;
    if (!open) return;
    if (!open.getAttribute('data-rb-ready')){
      open.innerHTML = rbOpenBtnHTML();
      open.setAttribute('data-rb-ready', '1');
    }
    open.hidden = false;
  }
  function rbTryUnlock(el){
    var wrap = rbWrapOf(el);
    if (!wrap) return;
    var inp = wrap.querySelector('[data-rb-in]');
    var msg = wrap.querySelector('[data-rb-msg]');
    var v = inp ? String(inp.value || '').replace(/^\s+|\s+$/g, '') : '';
    if (!v){
      if (msg) msg.textContent = '비밀번호를 넣어 주세요';
      if (inp && inp.focus) inp.focus();
      return;
    }
    if (v === RB_PASS){
      if (msg) msg.textContent = '';
      lsSet(RB_KEY, '1');
      rbShowOpen(wrap);
      return;
    }
    if (msg) msg.textContent = '비밀번호가 달라요';
    if (wrap.className && wrap.className.indexOf && wrap.className.indexOf('rb-shake') >= 0) wrap.className = wrap.className.replace(/\s*rb-shake/g, '');
    if (wrap.offsetWidth !== undefined) wrap.className += ' rb-shake';
    if (inp){ if (inp.focus) inp.focus(); if (inp.select) inp.select(); }
  }
  function recipebookBlockHTML(){
    var unlocked = rbIsUnlocked();
    var h = '<div class="sec rb-wrap" data-rb-wrap="1">';
    h += '<div class="rb-head">' +
           '<img class="rb-cover" src="' + RB_COVER + '" alt="실패 없는 실전 블렌딩 레시피북 v8 표지" loading="lazy" draggable="false">' +
           '<div class="rb-meta"><b>실패 없는 실전 블렌딩 레시피북</b><span>v8 · 304쪽 · 회원 무료</span></div>' +
         '</div>';
    h += '<div class="rb-sub">👀 미리보기 · 6쪽 — 누구나 볼 수 있어요</div>';
    h += '<a class="rb-btn rb-prev" href="' + RB_PREVIEW + '" target="_blank" rel="noopener noreferrer">📄 미리보기 열기 (6쪽 PDF)</a>';
    h += '<div class="rb-sub" data-rb-sublock="1">' + (unlocked ? '🔓 전체본 · 304쪽 — 잠금 해제됨' : '🔒 전체본 · 304쪽 — 회원 비밀번호') + '</div>';
    h += '<div class="rb-lock" data-rb-lock="1"' + (unlocked ? ' hidden' : '') + '>' +
           '<div class="rb-row">' +
             '<input type="text" class="rb-in" data-rb-in="1" placeholder="비밀번호" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-label="레시피북 비밀번호">' +
             '<button type="button" class="rb-go" data-rb-go="1">확인</button>' +
           '</div>' +
           '<div class="rb-msg" data-rb-msg="1"></div>' +
         '</div>';
    h += '<div class="rb-open" data-rb-open="1"' + (unlocked ? ' data-rb-ready="1"' : ' hidden') + '>' +
           (unlocked ? rbOpenBtnHTML() : '') +
         '</div>';
    h += '</div>';
    return h;
  }
"""
# r-string 의 \s 가 그대로 들어가도록 확인 (JS 정규식)
assert r"\s*rb-shake" in new_rb_js
s = s[:i] + new_rb_js + s[j:]

# ─────────────────────────────────────────────────────────────
# 3) 이벤트 위임: click · change · input · keydown · contextmenu · dragstart
# ─────────────────────────────────────────────────────────────
anchor_go = "          if (t.getAttribute('data-rb-go') !== null){ rbTryUnlock(t); return; }\n"
assert s.count(anchor_go) == 1
new_go = anchor_go + """          if (t.getAttribute('data-rb-openbook') !== null){ rbOpenViewer(rbWrapOf(t)); return; }
          if (t.getAttribute('data-rb-vclose') !== null){ rbCloseViewer(rbWrapOf(t)); return; }
          if (t.getAttribute('data-rb-prev') !== null){ rbStepPage(rbWrapOf(t), -1); return; }
          if (t.getAttribute('data-rb-next') !== null){ rbStepPage(rbWrapOf(t), 1); return; }
          if (t.getAttribute('data-rb-jump') !== null){ rbJumpNum(rbWrapOf(t)); return; }
"""
s = s.replace(anchor_go, new_go, 1)

old_events = """      log.addEventListener('change', function(ev){
        var t = ev && ev.target;
        if (t && t.getAttribute && t.getAttribute('data-ipc')) plSetIpc(t.checked);
      });
      log.addEventListener('keydown', function(ev){
        var t = ev && ev.target;
        if (!t || !t.getAttribute || t.getAttribute('data-rb-in') === null) return;
        if (ev.key === 'Enter' && !ev.isComposing){ ev.preventDefault(); rbTryUnlock(t); }
      });
"""
assert s.count(old_events) == 1
new_events = """      log.addEventListener('change', function(ev){
        var t = ev && ev.target;
        if (!t || !t.getAttribute) return;
        if (t.getAttribute('data-ipc')) plSetIpc(t.checked);
        if (t.getAttribute('data-rb-range') !== null){ rbShowPage(rbWrapOf(t), t.value); return; }
      });
      log.addEventListener('input', function(ev){
        var t = ev && ev.target;
        if (!t || !t.getAttribute) return;
        if (t.getAttribute('data-rb-range') !== null){ rbRangePreview(t); }
      });
      log.addEventListener('keydown', function(ev){
        var t = ev && ev.target;
        if (!t || !t.getAttribute) return;
        if (t.getAttribute('data-rb-num') !== null){
          if (ev.key === 'Enter' && !ev.isComposing){ ev.preventDefault(); rbJumpNum(rbWrapOf(t)); }
          return;
        }
        if (t.getAttribute('data-rb-in') === null) return;
        if (ev.key === 'Enter' && !ev.isComposing){ ev.preventDefault(); rbTryUnlock(t); }
      });
      log.addEventListener('contextmenu', function(ev){
        var t = ev && ev.target;
        if (t && t.getAttribute && rbWrapOf(t)){ ev.preventDefault(); return false; }
      });
      log.addEventListener('dragstart', function(ev){
        var t = ev && ev.target;
        if (t && t.getAttribute && rbWrapOf(t)){ ev.preventDefault(); return false; }
      });
"""
s = s.replace(old_events, new_events, 1)

# ─────────────────────────────────────────────────────────────
# 4) plainText: 페이지 경로 없이 (복사 문구)
# ─────────────────────────────────────────────────────────────
old_plain = "        out += '\\n[미리보기 PDF] 6쪽 · 카드에서 열 수 있어요\\n[전체본 PDF] 304쪽 · 카드에서 회원 비밀번호를 넣으면 열려요\\n';"
assert s.count(old_plain) == 1
new_plain = "        out += '\\n[미리보기 PDF] 6쪽 · 카드에서 열 수 있어요\\n[전체본] 304쪽 · 카드에서 회원 비밀번호를 넣으면 열어 볼 수 있어요\\n';"
s = s.replace(old_plain, new_plain, 1)

# ─────────────────────────────────────────────────────────────
# 5) 카드 문구: 전체본이 더 이상 'PDF'가 아님
# ─────────────────────────────────────────────────────────────
old_s = '"s":"실패 없는 실전 블렌딩 레시피북 · 304쪽 PDF"'
assert s.count(old_s) == 1
s = s.replace(old_s, '"s":"실패 없는 실전 블렌딩 레시피북 · 304쪽"', 1)

old_intro = '304쪽 PDF에 담았어요.'
assert s.count(old_intro) == 1
s = s.replace(old_intro, '304쪽 한 권에 담았어요.', 1)

assert len(s) != orig_len
open(p, 'w', encoding='utf-8').write(s)
print('patched ok', orig_len, '->', len(s))
