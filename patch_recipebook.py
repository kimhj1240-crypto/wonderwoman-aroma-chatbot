# -*- coding: utf-8 -*-
"""📕 회원용 레시피북 v8 (2026-12-23)
- 첫 화면 .menu-grid 에 11번째 타일(레시피북) 추가
- INDEX_CARDS 에 recipebook-index 카드 추가 (미리보기 공개 · 전체본은 '천사' 잠금)
- blockHTML/plainText 에 v:'rb' 블록 추가, answerFor 에 대표 검색어 라우트
- 잠금 위젯: 확인 버튼(click) · Enter(keydown) 위임 처리
"""
import json

p = 'index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)

RB_PREVIEW = 'books/rb8p-z97q9f.pdf'
RB_COVER = 'books/rb8c-g8cdv3.jpg'
RB_FULL_B64 = 'Ym9va3MvcmI4LXV0eDNibS5wZGY='

# ─────────────────────────────────────────────────────────────
# 1) CSS
# ─────────────────────────────────────────────────────────────
anchor_css = ".cta-btn{display:block;margin-top:6px;padding:11px 14px;border-radius:10px;background:#2f6b4f;color:#fff !important;text-decoration:none;font-weight:700;font-size:14px;text-align:center}\n.cta-btn:active{opacity:.9}\n"
assert s.count(anchor_css) == 1
rb_css = anchor_css + """
  /* 📕 회원용 레시피북 v8 (2026-12-23) */
  .rb-head{display:flex;gap:11px;align-items:center}
  .rb-cover{width:78px;height:auto;flex:0 0 auto;display:block;border-radius:6px;border:1px solid #D7E4DB;box-shadow:0 2px 7px rgba(30,58,44,.18)}
  .rb-meta{min-width:0;flex:1 1 auto}
  .rb-meta b{display:block;font-size:14px;font-weight:800;color:#17452D;line-height:1.42;word-break:keep-all}
  .rb-meta span{display:block;margin-top:3px;font-size:12px;font-weight:600;color:#5A7A69;line-height:1.5;word-break:keep-all}
  .rb-sub{margin:14px 0 0;font-size:12.5px;font-weight:800;color:#5F8470;line-height:1.4;letter-spacing:.01em;word-break:keep-all}
  .rb-btn{display:block;box-sizing:border-box;width:100%;margin-top:7px;padding:11px 12px;border-radius:10px;text-align:center;text-decoration:none;font-family:inherit;font-size:13.5px;font-weight:800;line-height:1.35;word-break:keep-all;cursor:pointer;-webkit-tap-highlight-color:transparent}
  .rb-prev{background:#F2F8F3;border:1.5px solid #2F7A4F;color:#17452D !important}
  .rb-prev:active{opacity:.85}
  .rb-full{background:#2F5D46;border:1.5px solid #2F5D46;color:#fff !important;box-shadow:0 1px 4px rgba(35,96,56,.2)}
  .rb-full:active{opacity:.9}
  .rb-row{display:flex;gap:7px;margin-top:7px}
  .rb-in{flex:1 1 auto;min-width:0;box-sizing:border-box;margin:0;padding:10px 11px;border:1.5px solid #C9DFD2;border-radius:10px;background:#fff;color:#17452D;font-family:inherit;font-size:16px;line-height:1.3;outline:none;-webkit-appearance:none;appearance:none}
  .rb-in::placeholder{font-size:14px;font-weight:600;color:#9DB3A6}
  .rb-in:focus{border-color:#2F7A4F;box-shadow:0 0 0 3px rgba(47,122,79,.13)}
  .rb-go{flex:0 0 auto;margin:0;padding:0 17px;border-radius:10px;border:1.5px solid #2F5D46;background:#2F5D46;color:#fff;font-family:inherit;font-size:13.5px;font-weight:800;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent;white-space:nowrap}
  .rb-go:active{opacity:.9}
  .rb-msg{margin-top:6px;font-size:12.5px;font-weight:700;color:#B0563F;line-height:1.4}
  .rb-msg:empty{display:none}
  .rb-lock[hidden], .rb-open[hidden]{display:none}
  .rb-shake{animation:rbShake .26s ease}
  @keyframes rbShake{0%,100%{transform:translateX(0)}30%{transform:translateX(-3px)}70%{transform:translateX(3px)}}
"""
s = s.replace(anchor_css, rb_css, 1)

# ─────────────────────────────────────────────────────────────
# 2) 첫 화면 메뉴 타일 (11번째)
# ─────────────────────────────────────────────────────────────
old_comment = "  /* 첫 인사말 카드: 짧은 인사 + 홈페이지형 2열 통일 메뉴 타일 10칸(2열 5행)\n     2026-12-23: 6 🧽 생활용품 · 9 🏢 도테라 회사 이야기 · 10 🎁 회원 혜택 추가. 모두 같은 .menu-tile 크기(wide 없음) */"
new_comment = "  /* 첫 인사말 카드: 짧은 인사 + 홈페이지형 2열 통일 메뉴 타일 11칸\n     2026-12-23: 6 🧽 생활용품 · 9 🏢 도테라 회사 이야기 · 10 🎁 회원 혜택 · 11 📕 레시피북 추가. 모두 같은 .menu-tile 크기(wide 없음) */"
assert s.count(old_comment) == 1
s = s.replace(old_comment, new_comment, 1)

anchor_tile = """        '<button type="button" class="menu-tile" data-ask="회원 혜택">' +
          '<span class="mt-i">🎁</span>' +
          '<span class="mt-t">회원 혜택</span>' +
          '<span class="mt-s">회원 제도 · 포인트 적립</span>' +
        '</button>' +
      '</div>';"""
assert s.count(anchor_tile) == 1
new_tile = """        '<button type="button" class="menu-tile" data-ask="회원 혜택">' +
          '<span class="mt-i">🎁</span>' +
          '<span class="mt-t">회원 혜택</span>' +
          '<span class="mt-s">회원 제도 · 포인트 적립</span>' +
        '</button>' +
        '<button type="button" class="menu-tile" data-ask="레시피북">' +
          '<span class="mt-i">📕</span>' +
          '<span class="mt-t">레시피북</span>' +
          '<span class="mt-s">304쪽 · 회원 무료</span>' +
        '</button>' +
      '</div>';"""
s = s.replace(anchor_tile, new_tile, 1)

# ─────────────────────────────────────────────────────────────
# 3) INDEX_CARDS 에 recipebook-index 추가 (배열 끝에 항목만 덧붙임)
# ─────────────────────────────────────────────────────────────
key = 'var INDEX_CARDS = '
i = s.find(key)
assert i >= 0
i += len(key)
depth = 0
j = None
for k in range(i, len(s)):
    if s[k] == '[':
        depth += 1
    elif s[k] == ']':
        depth -= 1
        if depth == 0:
            j = k
            break
assert j is not None
cur = json.loads(s[i:j + 1])
assert not any(c.get('id') == 'recipebook-index' for c in cur)

rb_card = {
    "id": "recipebook-index",
    "ico": "📕",
    "t": "회원용 레시피북 v8",
    "s": "실패 없는 실전 블렌딩 레시피북 · 304쪽 PDF",
    "q": ["레시피북", "회원 레시피북", "회원용 레시피북", "블렌딩 레시피북", "실전 블렌딩 레시피북", "레시피북 v8", "회원 무료 레시피북"],
    "p": 1,
    "b": [
        {"v": "tx", "l": "📕 어떤 책인가요",
         "t": "도테라 에센셜 오일로 만드는 실전 블렌딩 레시피를 한 권에 담은 『실패 없는 실전 블렌딩 레시피북』 v8이에요.\n오일 98종 · 건기식 28종 · 실전 레시피 52선, 5분 DIY와 오일별 짝꿍 가이드까지 304쪽 PDF에 담았어요.\n회원님께는 무료로 열어 드려요."},
        {"v": "rb"}
    ],
    "f": [["📖 증상별 레시피", "증상별 레시피"], ["🕯 DIY", "DIY"]]
}
add = ',' + json.dumps(rb_card, ensure_ascii=False, separators=(',', ':'))
s = s[:j] + add + s[j:]

# ─────────────────────────────────────────────────────────────
# 4) answerFor 라우트 (회원 혜택 라우트 뒤)
# ─────────────────────────────────────────────────────────────
anchor_route = """      var mbE = entryByKey('kb', 'member-index');
      if (mbE) return { kind: 'hit', type: 'kb', e: mbE, related: [], labels: [] };
    }
"""
assert s.count(anchor_route) == 1
new_route = anchor_route + """
    /* 2026-12-23: 11번째 메뉴 — 📕 회원용 레시피북 (미리보기 공개 · 전체본은 회원 비밀번호 잠금) */
    if (q === '레시피북' || q === '회원레시피북' || q === '회원용레시피북' || q === '블렌딩레시피북' || q === '실전블렌딩레시피북' || q === '레시피북v8' || q === '회원무료레시피북'){
      var rbE = entryByKey('kb', 'recipebook-index');
      if (rbE) return { kind: 'hit', type: 'kb', e: rbE, related: [], labels: [] };
    }
"""
s = s.replace(anchor_route, new_route, 1)

# ─────────────────────────────────────────────────────────────
# 5) blockHTML: rb 블록 + 헬퍼 함수
# ─────────────────────────────────────────────────────────────
anchor_block_start = "  function blockHTML(b){\n"
assert s.count(anchor_block_start) == 1
helpers = r"""  /* ══════════════════════════════════════════════════════════
     📕 회원용 레시피북 v8 (2026-12-23)
     - 미리보기(6쪽 PDF)는 누구나 · 전체본(304쪽 PDF)은 회원 비밀번호로 잠금
     - 공개 페이지(GitHub Pages)라 정식 보안은 아님. 잠금을 통과해야만 전체본 링크가 DOM에 생긴다
     - 잠금 해제는 localStorage(ww_chatbot_rb8_v1)에 기억해 다음 방문엔 다시 묻지 않는다
     ══════════════════════════════════════════════════════════ */
  var RB_KEY = 'ww_chatbot_rb8_v1';
  var RB_PASS = String.fromCharCode(0xCC9C, 0xC0AC);   /* 회원 비밀번호 (한글 두 글자) */
  var RB_PREVIEW = 'books/rb8p-z97q9f.pdf';
  var RB_COVER = 'books/rb8c-g8cdv3.jpg';
  var RB_FULL_B64 = 'Ym9va3MvcmI4LXV0eDNibS5wZGY=';
  var RB_FULL_LABEL = '📕 전체본 열기 (304쪽 PDF)';

  function rbFullUrl(){
    var u = '';
    try { u = atob(RB_FULL_B64); } catch(e){}
    return u || '';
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
  function rbShowOpen(wrap){
    if (!wrap) return;
    var lock = wrap.querySelector('[data-rb-lock]');
    var open = wrap.querySelector('[data-rb-open]');
    if (lock) lock.hidden = true;
    if (!open) return;
    if (!open.getAttribute('data-rb-ready')){
      var a = document.createElement('a');
      a.className = 'rb-btn rb-full';
      a.setAttribute('href', rbFullUrl());
      a.setAttribute('target', '_blank');
      a.setAttribute('rel', 'noopener noreferrer');
      a.textContent = RB_FULL_LABEL;
      open.appendChild(a);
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
           '<img class="rb-cover" src="' + RB_COVER + '" alt="실패 없는 실전 블렌딩 레시피북 v8 표지" loading="lazy">' +
           '<div class="rb-meta"><b>실패 없는 실전 블렌딩 레시피북</b><span>v8 · 304쪽 · PDF · 회원 무료</span></div>' +
         '</div>';
    h += '<div class="rb-sub">👀 미리보기 · 6쪽 — 누구나 볼 수 있어요</div>';
    h += '<a class="rb-btn rb-prev" href="' + RB_PREVIEW + '" target="_blank" rel="noopener noreferrer">📄 미리보기 열기 (6쪽 PDF)</a>';
    h += '<div class="rb-sub">🔒 전체본 · 304쪽 — 회원 비밀번호</div>';
    h += '<div class="rb-lock" data-rb-lock="1"' + (unlocked ? ' hidden' : '') + '>' +
           '<div class="rb-row">' +
             '<input type="text" class="rb-in" data-rb-in="1" placeholder="비밀번호" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-label="레시피북 비밀번호">' +
             '<button type="button" class="rb-go" data-rb-go="1">확인</button>' +
           '</div>' +
           '<div class="rb-msg" data-rb-msg="1"></div>' +
         '</div>';
    h += '<div class="rb-open" data-rb-open="1"' + (unlocked ? ' data-rb-ready="1"' : ' hidden') + '>' +
           (unlocked ? '<a class="rb-btn rb-full" href="' + esc(rbFullUrl()) + '" target="_blank" rel="noopener noreferrer">' + RB_FULL_LABEL + '</a>' : '') +
         '</div>';
    h += '</div>';
    return h;
  }

  function blockHTML(b){
"""
s = s.replace(anchor_block_start, helpers, 1)

anchor_block_wn = """    if (b.v === 'wn'){
      return '<div class="wn"><div class="lab">⚠️ ' + esc(b.l) + '</div><p>' + esc(fmtText(b.t)) + '</p></div>';
    }
    return '<div class="sec"><div class="lab">' + esc(b.l) + '</div><p>' + esc(fmtText(b.t)) + '</p></div>';
  }
"""
assert s.count(anchor_block_wn) == 1
new_block_wn = """    if (b.v === 'rb') return recipebookBlockHTML();
""" + anchor_block_wn
s = s.replace(anchor_block_wn, new_block_wn, 1)

# ─────────────────────────────────────────────────────────────
# 6) plainText: rb 블록
# ─────────────────────────────────────────────────────────────
anchor_plain = """      } else if (b.v === 'wn'){
        out += '\\n※ ' + b.l + ': ' + b.t + '\\n';
"""
assert s.count(anchor_plain) == 1
new_plain = """      } else if (b.v === 'rb'){
        out += '\\n[미리보기 PDF] 6쪽 · 카드에서 열 수 있어요\\n[전체본 PDF] 304쪽 · 카드에서 회원 비밀번호를 넣으면 열려요\\n';
""" + anchor_plain
s = s.replace(anchor_plain, new_plain, 1)

# ─────────────────────────────────────────────────────────────
# 7) 이벤트 위임: 확인 버튼(click) · Enter(keydown)
# ─────────────────────────────────────────────────────────────
anchor_click = """          var lo = t.getAttribute('data-plopen');
          if (lo){ openSheet('cart'); return; }
          t = t.parentNode;
"""
assert s.count(anchor_click) == 1
new_click = """          var lo = t.getAttribute('data-plopen');
          if (lo){ openSheet('cart'); return; }
          if (t.getAttribute('data-rb-go') !== null){ rbTryUnlock(t); return; }
          t = t.parentNode;
"""
s = s.replace(anchor_click, new_click, 1)

anchor_change = """      log.addEventListener('change', function(ev){
        var t = ev && ev.target;
        if (t && t.getAttribute && t.getAttribute('data-ipc')) plSetIpc(t.checked);
      });
"""
assert s.count(anchor_change) == 1
new_change = anchor_change + """      log.addEventListener('keydown', function(ev){
        var t = ev && ev.target;
        if (!t || !t.getAttribute || t.getAttribute('data-rb-in') === null) return;
        if (ev.key === 'Enter' && !ev.isComposing){ ev.preventDefault(); rbTryUnlock(t); }
      });
"""
s = s.replace(anchor_change, new_change, 1)

assert len(s) > orig_len
open(p, 'w', encoding='utf-8').write(s)
print('patched ok', orig_len, '->', len(s))
