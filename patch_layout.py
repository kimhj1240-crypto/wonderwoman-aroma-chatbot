# -*- coding: utf-8 -*-
"""2026-12-17 (혜정님 피드백 #5060): 위·아래 버튼 중복 제거

- 첫 인사말 카드 안: 12개 칩 벽 → 진한 초록 '📚 전체 주제 보기' + 핵심 2칩
- 입력창 위 퀵바: '📚 주제 보기' 버튼 제거, 사람들이 많이 찾는 6개만
"""
import re
import sys

PATH = '/workspace/downloads/wonderwoman_aroma_chatbot.html'
src = open(PATH, encoding='utf-8').read()
out = src


def sub(old, new, label):
    global out
    n = out.count(old)
    if n != 1:
        sys.exit('[FAIL] %s: %d occurrences' % (label, n))
    out = out.replace(old, new, 1)
    print('   OK', label)


# ── 1. CSS: .menu-btn → 환영 카드 CTA 스타일 ────────────────────────────
sub(
    """  .menu-btn{
    flex:0 0 auto;background:#2e6b4f;border:1px solid #2e6b4f;
    color:#fff;border-radius:999px;padding:7px 12px;font-size:12.5px;font-weight:700;
    font-family:inherit;cursor:pointer;white-space:nowrap;
    box-shadow:0 1px 4px rgba(47,93,70,.25);
  }
  .menu-btn:active{transform:scale(.96);background:#255a41}
""",
    """  /* ── 환영 카드 안 '📚 전체 주제 보기' (진한 초록 큰 버튼) ── */
  .welcome-cta{margin-top:12px}
  .topic-cta{
    display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;
    width:100%;box-sizing:border-box;
    background:linear-gradient(160deg,#3F7A5C,#2F5D46);
    border:0;border-radius:12px;padding:11px 10px 10px;
    color:#fff;font-family:inherit;cursor:pointer;
    box-shadow:0 2px 9px rgba(47,93,70,.26);
    -webkit-tap-highlight-color:transparent;
  }
  .topic-cta:active{transform:scale(.985);background:linear-gradient(160deg,#356b50,#255a41)}
  .topic-cta .tc-t{font-size:14.5px;font-weight:800;letter-spacing:-.01em;line-height:1.3}
  .topic-cta .tc-s{font-size:11px;font-weight:600;color:#D8EADD;line-height:1.3}
""",
    'CSS .menu-btn → .topic-cta',
)

# ── 2. CSS: 퀵바 (버튼 없이 칩만 · 줄바꿈으로 전부 보이게) ───────────────
sub(
    """  .quickbar{display:flex;align-items:center;gap:7px;margin-bottom:7px}
  .quickbar .quicks{margin-bottom:0;flex:1 1 auto;min-width:0}
""",
    """  .quickbar{margin-bottom:7px}
  .quickbar .quicks{margin:0;gap:6px}
  .quicks .chip{font-size:12px;padding:6px 11px}
""",
    'CSS .quickbar',
)

# ── 3. HTML: 퀵바에서 '📚 주제 보기' 버튼 제거 ──────────────────────────
sub(
    """    <div class="quickbar">
      <button class="menu-btn" id="menuBtn" type="button">📚 주제 보기</button>
      <div class="chips scroll quicks" id="quicks"></div>
    </div>
""",
    """    <div class="quickbar">
      <div class="chips quicks" id="quicks"></div>
    </div>
""",
    'HTML quickbar',
)

# ── 4. 환영 칩: 11개 → 핵심 2개 ─────────────────────────────────────────
old_chips = re.search(r"  var WELCOME_CHIPS = \[\n(?:    \[.*?\],?\n)+  \];\n", src).group(0)
sub(
    old_chips,
    """  /* 2026-12-17: 위아래 중복 제거 — 환영 카드는 '전체 주제 보기' + 핵심 2개만.
     아래 퀵바(QUICK_BAR)와 겹치지 않는 항목만 둡니다. */
  var WELCOME_CHIPS = [
    ['✨ 이키세 7단계','이키세'],
    ['🏥 화요일 양재 클래스','클래스']
  ];
""",
    'WELCOME_CHIPS',
)

# ── 5. 퀵바: 10개 → 많이 찾는 6개 ───────────────────────────────────────
old_quick = re.search(r"  var QUICK_BAR = \[\n(?:    \[.*?\],?\n)+  \];\n", src).group(0)
sub(
    old_quick,
    """  /* 2026-12-17: 입력창 위에는 사람들이 많이 찾는 6개만 (환영 카드와 겹치지 않게) */
  var QUICK_BAR = [
    ['🌙 숙면','숙면'],
    ['💊 영양제','영양제'],
    ['🌬 코·호흡','코가 답답'],
    ['💪 관절·어깨','관절'],
    ['🌸 궁테라피','궁테라피'],
    ['🌀 소화','소화']
  ];
""",
    'QUICK_BAR',
)

# ── 6. bindChips: 환영 카드의 주제 보기 버튼도 함께 연결 ────────────────
sub(
    """  function bindChips(root){
    var nodes = root.querySelectorAll('[data-ask]');
    for (var i=0;i<nodes.length;i++){
      nodes[i].addEventListener('click', function(){
        ask(this.getAttribute('data-ask'));
      });
    }
  }
""",
    """  function bindChips(root){
    var nodes = root.querySelectorAll('[data-ask]');
    for (var i=0;i<nodes.length;i++){
      nodes[i].addEventListener('click', function(){
        ask(this.getAttribute('data-ask'));
      });
    }
    /* 환영 카드의 '📚 전체 주제 보기' 버튼 */
    var tbs = root.querySelectorAll('[data-topics]');
    for (var j=0;j<tbs.length;j++){
      tbs[j].addEventListener('click', function(){ showTopics(); });
    }
  }

  /* 첫 인사말 카드: 인사 + '📚 전체 주제 보기' + 핵심 2칩 */
  function welcomeHTML(){
    var n = (TOPIC_GROUPS && TOPIC_GROUPS.length) ? TOPIC_GROUPS.length : 0;
    return '<p>' + HELLO + '</p>' +
      '<div class="welcome-cta">' +
        '<button type="button" class="topic-cta" data-topics="1">' +
          '<span class="tc-t">📚 전체 주제 보기</span>' +
          '<span class="tc-s">' + (n ? n + '개 주제 · 눌러서 펼쳐요' : '눌러서 펼쳐요') + '</span>' +
        '</button>' +
      '</div>' +
      chipsHTML(WELCOME_CHIPS);
  }
""",
    'bindChips + welcomeHTML',
)

# ── 7. 인사말 렌더 ──────────────────────────────────────────────────────
sub(
    "      html = '<p>' + HELLO + '</p>' + chipsHTML(WELCOME_CHIPS);\n      addRow('bot', html);",
    "      html = welcomeHTML();\n      addRow('bot', html);",
    'reply hello → welcomeHTML()',
)

# ── 8. 정적 menuBtn 핸들러 제거 (이제 환영 카드 안 data-topics 로 동작) ─
sub(
    """  var menuBtn = document.getElementById('menuBtn');
  if (menuBtn){ menuBtn.addEventListener('click', showTopics); }

""",
    '',
    'menuBtn handler 제거',
)

# ── 9. 환영 칩에 감정 오일 자동 삽입하던 코드 제거 (주제 보기 안에 유지) ─
sub(
    """    /* 첫 화면 환영 칩에도 추가 */
    var wdup = false;
    for (i = 0; i < WELCOME_CHIPS.length; i++){ if (WELCOME_CHIPS[i][1] === '감정 오일') wdup = true; }
    if (!wdup) WELCOME_CHIPS.splice(1, 0, ['💛 감정 오일 6종', '감정 오일']);
""",
    "",
    '환영 칩 감정 오일 splice 제거',
)

open(PATH, 'w', encoding='utf-8').write(out)
print('\n저장:', PATH, len(src), '→', len(out), '자')
