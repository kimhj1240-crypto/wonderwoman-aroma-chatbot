# -*- coding: utf-8 -*-
"""💼 도테라 톡톡 — 보상 플랜 8장 카드 추가 (2026-12-23)

근거(공식 PDF 전수 대조, downloads/doterra_comp_2026/):
  - 2026-compensation-plan.pdf (26p, 2026 보상플랜 슬라이드)
  - 202607_compensation.pdf (1p, 2026-07-01 시행 변경 안내)
  - 260812_Distributor-Guide-Book.pdf (29p, 2026-08-12 회원수첩 · 제10조 보상플랜)

변경:
  1) CSS: comp-grid/comp-card · tblwrap/tbl(가로 스크롤·첫 열 고정) · defs
  2) 첫 화면 .menu-grid 12번째 타일 `💼 보상 플랜`
  3) blockHTML/plainText: compgrid · table · defs 블록
  4) COMP_CARDS 9장(comp-index + 8장) KB에 추가, compMatch() 라우팅
  5) answerFor/suggestFor 연결, sub 카드 열 때 comp-index 유지(closeOpenCards keepId)
"""
import json

p = 'index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)

# ─────────────────────────────────────────────────────────────
# 1) CSS
# ─────────────────────────────────────────────────────────────
anchor_css = ".socnote{margin:0 0 6px;font-size:12px;line-height:1.6;color:#4E6E5C;word-break:keep-all}\n"
assert s.count(anchor_css) == 1
comp_css = anchor_css + """
  /* ── 💼 보상 플랜 8장 (2026-12-23) — 보태니컬 그린 2열 카드 · 가로 스크롤 표 ── */
  .comp-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:4px}
  .comp-card{display:flex;flex-direction:column;align-items:flex-start;gap:3px;width:100%;min-width:0;text-align:left;padding:10px 11px;border-radius:12px;background:#EEF6EF;border:1.5px solid #B7D6C2;box-shadow:0 1px 2px rgba(47,93,70,.06);cursor:pointer;font-family:inherit;word-break:keep-all;overflow-wrap:anywhere;-webkit-tap-highlight-color:transparent}
  .comp-card:active{background:#DDEEE2;transform:scale(.98)}
  .comp-card .cc-n{font-size:10px;font-weight:800;color:#3F7A5C;line-height:1.2;letter-spacing:.04em;font-variant-numeric:tabular-nums}
  .comp-card .cc-t{font-size:13.5px;font-weight:800;color:#1B4A32;line-height:1.3}
  .comp-card .cc-s{font-size:10.5px;font-weight:600;color:#51735F;line-height:1.4}
  @media(max-width:330px){.comp-grid{grid-template-columns:1fr}}
  .tblwrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin-top:2px;border:1px solid #CFE1D5;border-radius:10px;background:#fff}
  .tbl{border-collapse:collapse;width:100%;font-size:12px;line-height:1.5;color:#2A4438}
  .tbl th,.tbl td{padding:7px 9px;border-bottom:1px solid #E7EFEA;text-align:left;vertical-align:top;white-space:nowrap;word-break:keep-all}
  .tbl th{background:#EAF4EC;color:#1F4634;font-weight:800;font-size:11.5px}
  .tbl td:first-child{font-weight:800;color:#1F4634}
  .tbl tbody tr:last-child td{border-bottom:0}
  .tbl.stick th.st,.tbl.stick td.st{position:sticky;left:0;z-index:1;background:#fff;box-shadow:1px 0 0 #E1EAE3}
  .tbl.stick th.st{background:#EAF4EC}
  .tblnote{margin:6px 0 0;font-size:11.5px;line-height:1.6;color:#5F7F6C;word-break:keep-all;overflow-wrap:anywhere}
  .defs{margin-top:2px}
  .def{padding:8px 0;border-bottom:1px dashed #EFF4F0}
  .def:last-child{border-bottom:0;padding-bottom:3px}
  .def b{display:block;font-size:13.5px;font-weight:800;color:#1B4A32;line-height:1.45;word-break:keep-all;overflow-wrap:anywhere}
  .def span{display:block;margin-top:2px;font-size:13px;line-height:1.72;color:#394D43;white-space:pre-line;word-break:keep-all;overflow-wrap:anywhere}
"""
s = s.replace(anchor_css, comp_css, 1)

# ─────────────────────────────────────────────────────────────
# 2) 첫 화면 메뉴 타일 12번째
# ─────────────────────────────────────────────────────────────
old_comment = ("  /* 첫 인사말 카드: 짧은 인사 + 홈페이지형 2열 통일 메뉴 타일 11칸\n"
               "     2026-12-23: 6 🧽 생활용품 · 9 🏢 도테라 회사 이야기 · 10 🎁 회원 혜택 · 11 📕 레시피북 추가. 모두 같은 .menu-tile 크기(wide 없음) */")
new_comment = ("  /* 첫 인사말 카드: 짧은 인사 + 홈페이지형 2열 통일 메뉴 타일 12칸(2열 6행)\n"
               "     2026-12-23: 6 🧽 생활용품 · 9 🏢 도테라 회사 이야기 · 10 🎁 회원 혜택 · 11 📕 레시피북 · 12 💼 보상 플랜 추가. 모두 같은 .menu-tile 크기(wide 없음) */")
assert s.count(old_comment) == 1, 'welcome comment anchor'
s = s.replace(old_comment, new_comment, 1)

anchor_tile = """        '<button type="button" class="menu-tile" data-ask="레시피북">' +
          '<span class="mt-i">📕</span>' +
          '<span class="mt-t">레시피북</span>' +
          '<span class="mt-s">304쪽 · 회원 무료</span>' +
        '</button>' +
      '</div>';"""
assert s.count(anchor_tile) == 1, 'recipebook tile anchor'
new_tile = """        '<button type="button" class="menu-tile" data-ask="레시피북">' +
          '<span class="mt-i">📕</span>' +
          '<span class="mt-t">레시피북</span>' +
          '<span class="mt-s">304쪽 · 회원 무료</span>' +
        '</button>' +
        '<button type="button" class="menu-tile" data-ask="보상 플랜">' +
          '<span class="mt-i">💼</span>' +
          '<span class="mt-t">보상 플랜</span>' +
          '<span class="mt-s">4대 보너스 · 직급 · 2026.7 변경</span>' +
        '</button>' +
      '</div>';"""
s = s.replace(anchor_tile, new_tile, 1)

# ─────────────────────────────────────────────────────────────
# 3) blockHTML: compgrid · table · defs
# ─────────────────────────────────────────────────────────────
anchor_block = """    if (b.v === 'pllist') return plListHTML(b.cat);"""
assert s.count(anchor_block) == 1
new_block = """    if (b.v === 'compgrid'){
      var cgl = b.l ? '<div class="lab">' + esc(b.l) + '</div>' : '';
      return '<div class="sec">' + cgl +
        '<div class="comp-grid">' + (b.a || []).map(function(x){
          var cga = x[3] ? ('data-openkey="' + esc(x[3]) + '" data-openlabel="' + esc(x[0]) + '"') : ('data-ask="' + esc(x[0]) + '"');
          return '<button type="button" class="comp-card" ' + cga + '>' +
            (x[2] ? '<span class="cc-n">' + esc(x[2]) + '</span>' : '') +
            '<span class="cc-t">' + esc(x[0]) + '</span>' +
            (x[1] ? '<span class="cc-s">' + esc(x[1]) + '</span>' : '') + '</button>';
        }).join('') + '</div></div>';
    }
    if (b.v === 'table'){
      var tlab = b.l ? '<div class="lab">' + esc(b.l) + '</div>' : '';
      var tcls = 'tbl' + (b.stick ? ' stick' : '');
      var thead = (b.h && b.h.length) ? '<thead><tr>' + b.h.map(function(c, ci){
        return '<th' + (ci === 0 && b.stick ? ' class="st"' : '') + '>' + esc(c) + '</th>';
      }).join('') + '</tr></thead>' : '';
      var tbody = '<tbody>' + (b.a || []).map(function(row){
        return '<tr>' + row.map(function(c, ci){
          return '<td' + (ci === 0 && b.stick ? ' class="st"' : '') + '>' + esc(c) + '</td>';
        }).join('') + '</tr>';
      }).join('') + '</tbody>';
      return '<div class="sec">' + tlab + '<div class="tblwrap"><table class="' + tcls + '">' + thead + tbody + '</table></div>' +
        (b.n ? '<p class="tblnote">' + esc(b.n) + '</p>' : '') + '</div>';
    }
    if (b.v === 'defs'){
      var dlab = b.l ? '<div class="lab">' + esc(b.l) + '</div>' : '';
      return '<div class="sec">' + dlab + '<div class="defs">' + (b.a || []).map(function(x){
        return '<div class="def"><b>' + esc(x[0]) + '</b><span>' + esc(x[1]) + '</span></div>';
      }).join('') + '</div></div>';
    }
""" + anchor_block
s = s.replace(anchor_block, new_block, 1)

# plainText branches
anchor_pt = """      } else if (b.v === 'pllist'){
        var plix = PL_BY_CAT[b.cat] || [];"""
assert s.count(anchor_pt) == 1
new_pt = """      } else if (b.v === 'compgrid'){
        out += '\\n[' + String(b.l || '보상 플랜').replace(/^[^\\w가-힣]+/,'') + ']\\n' + (b.a || []).map(function(x){ return '• ' + x[0] + (x[1] ? ' — ' + x[1] : ''); }).join('\\n') + '\\n';
      } else if (b.v === 'table'){
        out += '\\n[' + String(b.l || '').replace(/^[^\\w가-힣]+/,'') + ']\\n';
        if (b.h && b.h.length) out += b.h.join(' | ') + '\\n';
        (b.a || []).forEach(function(row){ out += row.join(' | ') + '\\n'; });
        if (b.n) out += '(' + b.n + ')\\n';
      } else if (b.v === 'defs'){
        out += '\\n[' + String(b.l || '').replace(/^[^\\w가-힣]+/,'') + ']\\n';
        (b.a || []).forEach(function(x){ out += '• ' + x[0] + ' — ' + x[1] + '\\n'; });
""" + anchor_pt
s = s.replace(anchor_pt, new_pt, 1)

# ─────────────────────────────────────────────────────────────
# 4) answerFor: compMatch 연결 (soc/osm 블록 앞)
# ─────────────────────────────────────────────────────────────
anchor_ans = """    /* 🎼 심포니 오브 셀즈: '심포니…' 접두어 · '대체 오일' · 겹치지 않는 응용법 이름만 전용 카드로 */"""
assert s.count(anchor_ans) == 1
new_ans = """    /* 💼 보상 플랜: '보상 플랜' · 보너스 이름 · 직급 · TGV/PGV 등 전용 검색어 */
    var compId = compMatch(raw);
    if (compId){
      var compE = entryByKey('kb', compId);
      if (compE) return { kind: 'hit', type: 'kb', e: compE, related: [], labels: [] };
    }

""" + anchor_ans
s = s.replace(anchor_ans, new_ans, 1)

# ─────────────────────────────────────────────────────────────
# 5) suggestFor: 보상 플랜 추천 칩
# ─────────────────────────────────────────────────────────────
anchor_sug = """    if (/^(건강레시피|오일스마트|건강상태)/.test(Q.q0)){"""
assert s.count(anchor_sug) == 1
new_sug = """    if (/^(보상플랜|보상|패스트스타트|패스트|파워오브쓰리|파워|부스트|유니레벨|풀보|풀보너스|직급|랭크|tgv|pgv|용어)/i.test(Q.q0)){
      add('💼 보상 플랜', '보상 플랜', 92);
      var compTop = ['comp-fs','comp-po3','comp-unilevel','comp-ranks','comp-pool','comp-terms','comp-202607','comp-overview'];
      var compHit = compMatch(raw);
      if (compHit && compHit !== 'comp-index'){
        var compHE = entryByKey('kb', compHit);
        if (compHE) add(compHE.t, (compHE.q && compHE.q[0]) ? compHE.q[0] : compHE.t, 96);
      }
      for (var ci2 = 0; ci2 < compTop.length; ci2++){
        var compCE = entryByKey('kb', compTop[ci2]);
        if (compCE) add(compCE.t, (compCE.q && compCE.q[0]) ? compCE.q[0] : compCE.t, 80 - ci2);
      }
      cand.sort(function(a, b){ return b.s - a.s; });
      return cand.slice(0, max);
    }
""" + anchor_sug
s = s.replace(anchor_sug, new_sug, 1)

# ─────────────────────────────────────────────────────────────
# 6) reply(): comp-* 하위 카드 열 때 comp-index 유지
# ─────────────────────────────────────────────────────────────
old_keep = """      var isSocProto = (result.type !== 'oil' && e && typeof e.id === 'string' && e.id.indexOf('soc-') === 0 && e.id !== 'soc-index');
      closeOpenCards(isSocProto ? 'soc-index' : null);"""
assert s.count(old_keep) == 1
new_keep = """      var keepCardId = null;
      if (result.type !== 'oil' && e && typeof e.id === 'string'){
        if (e.id.indexOf('soc-') === 0 && e.id !== 'soc-index') keepCardId = 'soc-index';
        if (e.id.indexOf('comp-') === 0 && e.id !== 'comp-index') keepCardId = 'comp-index';
      }
      closeOpenCards(keepCardId);"""
s = s.replace(old_keep, new_keep, 1)

# ─────────────────────────────────────────────────────────────
# 7) COMP_CARDS 데이터 + compMatch + KB push (SOC push 바로 뒤)
# ─────────────────────────────────────────────────────────────
anchor_soc_push = "  (function(){ for (var socI = 0; socI < SOC_CARDS.length; socI++) KB.push(SOC_CARDS[socI]); })();\n"
assert s.count(anchor_soc_push) == 1

def T(v, l, t=None, **kw):
    d = {"v": v, "l": l}
    if t is not None:
        d["t"] = t
    d.update(kw)
    return d

def tbl(l, h, a, n=None, stick=False):
    d = {"v": "table", "l": l, "h": h, "a": a}
    if n:
        d["n"] = n
    if stick:
        d["stick"] = True
    return d

def defs(l, a):
    return {"v": "defs", "l": l, "a": a}

comp_cards = []

comp_cards.append({
    "id": "comp-index", "ico": "💼", "t": "보상 플랜",
    "s": "2026 도테라 코리아 · 4대 보너스 · 직급 · 7월 변경",
    "q": ["보상 플랜", "보상플랜", "보상 플랜 목록", "보상플랜 목록", "보너스 플랜", "보상"],
    "p": 1,
    "b": [
        {"v": "compgrid", "l": "💼 보상 플랜 8장", "a": [
            ["한눈에 보는 4대 보너스", "패스트 스타트 · 파워 오브 쓰리 · 유니레벨 · 풀 보너스", "01", "kb:comp-overview"],
            ["용어 쉽게 보기", "PV · OV · EV · LRP · PGV · TGV", "02", "kb:comp-terms"],
            ["패스트 스타트 보너스", "1대 20% · 2대 10% · 3대 5% · 가입 60일", "03", "kb:comp-fs"],
            ["파워 오브 쓰리 + 부스트", "5만 · 25만 · 125만원 + PGV 부스트", "04", "kb:comp-po3"],
            ["유니레벨 보너스", "2~7대 3% · 5% · 5% · 6% · 6% · 7%", "05", "kb:comp-unilevel"],
            ["직급 달성 조건표", "컨설턴트 ~ 프레지덴셜 다이아몬드", "06", "kb:comp-ranks"],
            ["풀 보너스 6종", "임파워먼트 ~ 프레지덴셜 다이아몬드 풀", "07", "kb:comp-pool"],
            ["2026년 7월 변경 안내", "재가입 회원 FS · 3개월 엘리트 자리이동", "08", "kb:comp-202607"],
        ]},
        T("tx", "📌 기준", "금액과 조건은 2026년 도테라 코리아 공식 보상플랜 기준이에요.\n2026년 7월 1일 시행 변경 내용과 2026년 8월 12일 회원수첩을 반영했어요."),
    ],
    "f": [],
})

comp_cards.append({
    "id": "comp-overview", "ico": "🗂", "t": "한눈에 보는 4대 보너스",
    "s": "패스트 스타트 · 파워 오브 쓰리 · 유니레벨 · 풀 보너스",
    "q": ["한눈에 보는 4대 보너스", "4대 보너스", "보상 플랜 한눈에", "보상플랜 개요", "보너스 종류"],
    "b": [
        T("tx", "🧭 한 줄 요약", "보상 플랜은 내가 추천한 회원과 내 조직이 산 제품 볼륨(PV)을 기준으로 보너스를 주는 구조예요.\n직급은 매달 달성하고, 보너스는 매달 20일에 지급돼요."),
        tbl("📊 4대 보너스 비교", ["보너스", "무엇을 받나", "발생 · 지급"], [
            ["패스트 스타트", "새로 추천한 회원이 가입 60일 안에 산 PV의 1대 20% · 2대 10% · 3대 5%", "주 1회 정산 · 익월 20일 지급"],
            ["파워 오브 쓰리", "1대 합산 500PV 구조를 만들면 5만 · 25만 · 125만원 (+ PGV 부스트)", "매월"],
            ["유니레벨", "달성 직급과 TGV에 따라 후원레그 2~7대 주문의 3~7%", "매월"],
            ["풀 보너스", "특정 직급 달성 시 전 세계 매출 풀을 배당으로 나눠 받음 (1.5% · 2% · 1%)", "매월"],
        ]),
        T("tx", "🗓 지급일", "• 패스트 스타트: 1년을 53주로 나눠 매주 정산하고, 익월 20일에 지급해요.\n• 파워 오브 쓰리 · 유니레벨 · 풀 보너스: 매월 정산해 매달 20일에 지급돼요."),
        T("tx", "💡 먼저 알면 좋은 것", "• 직급은 매달 달성하고 결정돼요.\n• 우수회원(WC)을 추천한 사업자 회원(IPC)도 패스트 스타트 · 파워 오브 쓰리 · 유니레벨을 똑같이 받을 수 있어요.\n• 우수회원은 파워 오브 쓰리 1대 팀원으로 인정돼요."),
    ],
    "f": [["📘 용어 쉽게 보기", "보상 플랜 용어"], ["🏅 직급 달성 조건표", "직급 달성 조건표"], ["🌐 풀 보너스 6종", "풀 보너스"]],
})

comp_cards.append({
    "id": "comp-terms", "ico": "📘", "t": "보상 플랜 용어",
    "s": "PV · CV · OV · EV · LRP · PGV · TGV · 유자격 레그 · 랭크 컴프레션",
    "q": ["보상 플랜 용어", "보상플랜 용어", "용어 쉽게 보기", "TGV", "PGV", "유자격 레그", "랭크 컴프레션"],
    "b": [
        defs("📘 용어 쉽게 보기", [
            ["PV (개인 볼륨)", "내가 한 달 동안 산 제품의 볼륨이에요. 포인트로 산 제품에는 PV가 붙지 않아요."],
            ["CV", "풀 보너스 표에 '% of CV'로 적혀 있는 배당 기준 볼륨이에요. 풀 배당률을 계산할 때 써요."],
            ["OV (조직 볼륨)", "나를 포함한 내 조직 전체가 산 제품의 볼륨 합이에요."],
            ["EV (추천인 볼륨)", "내 추천인 그룹(나와, 내가 직접 추천한 회원 중 엘리트 미만)의 개인 볼륨 합이에요. 직급 유지 조건의 '100PV 또는 500EV'에 쓰여요.\nEGV는 내가 직접 추천한 엘리트 미만 회원의 PV 합이에요."],
            ["LRP", "매월 정해진 날에 자동으로 결제되는 자동구매 프로그램이에요. 사업자 회원(IPC)은 전 제품 5% 할인, 우수회원(WC)은 적립금 혜택이 있어요."],
            ["PGV (개인성장볼륨)", "지난 12개월 동안 내가 직접 추천한 회원들이 이번 달 산 LRP 볼륨의 합이에요. 파워 오브 쓰리 부스트에 쓰여요."],
            ["TGV (그룹성장볼륨)", "달성 직급 기준으로 정해진 세대 안에서, 지난 12개월 안에 새로 가입(재가입 포함)한 회원들의 개인 볼륨 합이에요.\n세대는 엘리트 1~3대 · 프리미어 1~4대 · 실버 1~5대 · 골드 1~6대 · 플래티넘 이상 1~7대예요.\n유니레벨과 풀 보너스의 차등 지급에 쓰여요."],
            ["유자격 레그", "직급 자격을 채우는 데 세는, 따로 떨어진 프론트 라인 조직이에요.\n골드 이하는 내가 직접 추천한 프론트 라인에서 지정 직급을 달성한 회원, 플래티넘 이상은 랭크 컴프레션으로 내 추천 라인 안의 지정 직급 달성자도 인정돼요."],
            ["랭크 컴프레션", "플래티넘 이상 직급을 달성할 때, 내가 직접 추천하지 않았어도 내 추천 조직 안에서 지정 직급을 달성한 회원을 유자격 레그로 인정해 주는 제도예요."],
            ["유자격 주문", "그 달에 산 100PV 또는 500EV 이상의 주문이에요."],
        ]),
    ],
    "f": [["🗂 4대 보너스 한눈에", "한눈에 보는 4대 보너스"], ["🏅 직급 달성 조건표", "직급 달성 조건표"]],
})

comp_cards.append({
    "id": "comp-fs", "ico": "⚡", "t": "패스트 스타트 보너스",
    "s": "1대 20% · 2대 10% · 3대 5% · 가입 후 60일",
    "q": ["패스트 스타트 보너스", "패스트 스타트", "패스트스타트", "fast start"],
    "b": [
        T("tx", "⚡ 어떤 보너스인가요", "새로 추천한 회원이 가입한 날부터 60일 안에 제품을 사면, 그 제품 PV를 1대·2대·3대 추천인이 나눠 받는 보너스예요."),
        tbl("👥 추천인 세대별 지급률", ["구분", "지급률"], [
            ["1대 추천인", "20%"],
            ["2대 추천인", "10%"],
            ["3대 추천인", "5%"],
        ]),
        T("tx", "✅ 받으려면", "• 추천인은 LRP를 100PV 이상으로 설정하고, 그 달에 LRP로 100PV 이상 구매해야 해요.\n• 그 달에 LRP 구매가 없으면, 전월 LRP 100PV 실적을 기준으로 발생해요.\n• 또는 그 주에 500EV(추천인 볼륨) 이상 실적을 채우면 받을 수 있어요. 500EV는 반드시 LRP로 발생해야 해요.\n• 신규 회원은 가입한 달에 LRP 구매가 안 되지만, 100PV LRP가 설정되어 있으면 수당이 발생해요.\n• 추천인 변경·탈퇴 등으로 정산일까지 추천권이 유지되지 않으면 지급되지 않을 수 있어요.\n• 패스트 스타트로 적용된 PV는 유니레벨에 중복 합산되지 않아요. 못 받은 보너스는 다른 추천인에게 넘어가거나 압축되지 않아요."),
        T("tx", "🗓 정산 · 지급", "1년을 53주로 나눠 매주 정산하고, 그 달에 쌓인 보너스는 익월 20일에 지급해요.\n지난주 수당 정산일은 화요일~수요일이에요."),
        T("tx", "🆕 2026년 7월 1일부터 — 비활동 재가입 회원", "1년 이상 비활동한 뒤 재가입한 회원이 재가입 후 60일 안에 산 주문에도 패스트 스타트 보너스가 발생해요(1대 20% · 2대 10% · 3대 5%).\n60일이 지난 뒤의 주문은 유니레벨 보너스가 발생해요.\n6개월 비활동 뒤 재가입한 경우는 기존처럼 유니레벨 보너스가 발생해요."),
    ],
    "f": [["🔱 파워 오브 쓰리", "파워 오브 쓰리"], ["🗓 2026년 7월 변경 안내", "2026년 7월 변경 안내"]],
})

comp_cards.append({
    "id": "comp-po3", "ico": "🔱", "t": "파워 오브 쓰리 + 부스트",
    "s": "5만원 · 25만원 · 125만원 · PGV 부스트",
    "q": ["파워 오브 쓰리", "파워오브쓰리", "파워 오브 쓰리 부스트", "파워오브쓰리부스트", "부스트", "po3"],
    "b": [
        T("tx", "🔱 어떤 보너스인가요", "후원레그를 기준으로 정해진 1대 500PV 구조를 만들면 단계별로 보너스를 받아요. 여기에 PGV를 채우면 부스트가 더해져요."),
        {"v": "steps", "big": True, "l": "🪜 3단계 보너스", "a": [
            ["1", "1단계 · 5만원", "내 100PV LRP 주문(또는 다운라인에서 500EV 이상 LRP 구매) + 1대 합산 500PV 이상.\n500PV 중 최소 300PV는 LRP 주문이고, 나머지 200PV는 등록·일반·LRP 모두 인정돼요. 그중 100PV 이상은 내가 직접 추천한 회원에게서 나와야 해요.", ""],
            ["2", "2단계 · 25만원", "1대 회원 3명이 각각 1단계(500PV 그룹)를 달성하면 받아요.", ""],
            ["3", "3단계 · 125만원", "2단계를 받은 3명이 각각 2단계를 달성하면 받아요. (500PV 그룹 9개)", ""],
        ]},
        T("tx", "🚫 중복 지급 없음", "모든 조건을 채워도 보너스는 중복 지급되지 않고, 가장 큰 금액 한 가지가 지급돼요."),
        {"v": "steps", "big": True, "l": "🚀 파워 오브 쓰리 부스트 (추가 보너스)", "a": [
            ["PGV 400", "5만원", "파워 오브 쓰리 1·2·3단계 달성 회원", ""],
            ["PGV 800", "125,000원", "파워 오브 쓰리 2·3단계 달성 회원", ""],
            ["PGV 1,200", "25만원", "파워 오브 쓰리 3단계 달성 회원", ""],
        ]},
        T("tx", "📌 참고", "• 부스트는 파워 오브 쓰리 구조를 달성한 회원만 받을 수 있어요.\n• 부스트 금액은 변동될 수 있어요.\n• PGV는 지난 12개월 동안 내가 직접 추천한 회원들이 이번 달 산 LRP 볼륨의 합이에요.\n• 우수회원(WC)도 1대 팀원으로 인정되어 파워 오브 쓰리에 포함돼요."),
    ],
    "f": [["📘 PGV·TGV 뜻", "보상 플랜 용어"], ["📶 유니레벨 보너스", "유니레벨 보너스"]],
})

comp_cards.append({
    "id": "comp-unilevel", "ico": "📶", "t": "유니레벨 보너스",
    "s": "달성 직급 · TGV에 따라 2~7대 3~7%",
    "q": ["유니레벨 보너스", "유니레벨", "unilevel"],
    "b": [
        T("tx", "📶 어떤 보너스인가요", "매달 달성한 직급과 그룹성장볼륨(TGV)에 따라 후원레그 주문에 지급률을 적용해 받는 기본 보너스예요.\n1대는 파워 오브 쓰리 부스트로 표시되고, 유니레벨 %는 2대부터 붙어요."),
        tbl("📈 세대별 지급률 (이 직급부터)", ["세대", "지급률", "이 직급부터"], [
            ["2대", "3%", "매니저"],
            ["3대", "5%", "디렉터"],
            ["4대", "5%", "이그제큐티브"],
            ["5대", "6%", "엘리트"],
            ["6대", "6%", "프리미어"],
            ["7대", "7%", "실버"],
        ]),
        tbl("🏅 직급별 TGV 조건 · 받는 세대", ["직급", "TGV", "스폰서 세대", "받는 유니레벨"], [
            ["엘리트", "300", "1~3대", "2~5대"],
            ["프리미어", "400", "1~4대", "2~6대"],
            ["실버", "500", "1~5대", "2~7대"],
            ["골드", "600", "1~6대", "2~7대"],
            ["플래티넘", "4,000", "1~7대", "2~7대"],
            ["다이아몬드", "6,000", "1~7대", "2~7대"],
            ["블루 다이아몬드", "12,000", "1~7대", "2~7대"],
            ["프레지덴셜 다이아몬드", "18,000", "1~7대", "2~7대"],
        ], n="플래티넘 이상은 유니레벨 표에 TGV 조건이 없어요. TGV 4,000 · 6,000 · 12,000 · 18,000은 퍼포먼스 풀 조건이에요.", stick=True),
        T("tx", "📌 꼭 기억할 것", "• 엘리트~골드는 TGV를 못 채우면 마지막 2단계 유니레벨을 받지 못할 수 있어요.\n• 엘리트는 TGV를 채울 때 PGV 100도 함께 있어야 최대 유니레벨을 받아요.\n• 신규 직급자는 12개월 동안 최대 유니레벨을 받을 수 있어요.\n• 스폰서 레벨은 엘리트 1~3대 · 프리미어 1~4대 · 실버 1~5대 · 골드 1~6대 · 플래티넘 이상 1~7대예요."),
    ],
    "f": [["🔱 파워 오브 쓰리", "파워 오브 쓰리"], ["🏅 직급 달성 조건표", "직급 달성 조건표"]],
})

comp_cards.append({
    "id": "comp-ranks", "ico": "🏅", "t": "직급 달성 조건표",
    "s": "컨설턴트 ~ 프레지덴셜 다이아몬드",
    "q": ["직급 달성 조건표", "직급 조건", "직급", "랭크", "컨설턴트", "매니저", "디렉터", "이그제큐티브", "엘리트", "프리미어", "실버", "골드", "플래티넘"],
    "b": [
        tbl("🏅 직급 달성 조건 (매달)", ["직급", "월간 PV", "월간 OV", "충족 TGV", "유자격 레그"], [
            ["컨설턴트", "50PV", "–", "–", "–"],
            ["매니저", "100PV", "500OV", "–", "–"],
            ["디렉터", "100PV", "1,000OV", "–", "–"],
            ["이그제큐티브", "100PV", "2,000OV", "–", "–"],
            ["엘리트", "100PV", "3,000OV", "300", "–"],
            ["프리미어", "100PV", "5,000OV", "400", "2레그 · 이그제큐티브 이상"],
            ["실버", "100PV", "–", "500", "3레그 · 엘리트 이상"],
            ["골드", "100PV", "–", "600", "3레그 · 프리미어 이상"],
            ["플래티넘", "100PV", "–", "–", "3레그 · 실버 이상"],
            ["다이아몬드", "100PV", "–", "–", "4레그 · 실버 이상"],
            ["블루 다이아몬드", "100PV", "–", "–", "5레그 · 골드 이상"],
            ["프레지덴셜 다이아몬드", "100PV", "–", "–", "6레그 · 플래티넘 이상"],
        ], n="컨설턴트를 제외한 모든 직급은 100PV 또는 500EV 이상의 주문이 있어야 해요. ‘–’는 조건 없음.", stick=True),
        T("tx", "🧭 달성 방법", "• 컨설턴트~엘리트: 유자격 레그 없이 OV 조건만 채우면 달성해요.\n• 프리미어~골드: 내가 직접 추천한 유자격 레그의 추천권을 가지고 있어야 해요.\n• 플래티넘 이상: 랭크 컴프레션이 적용돼요. 내 추천 라인 안에 지정 직급을 달성한 회원이 있으면 유자격 레그로 인정돼요."),
        T("tx", "📌 참고", "• 유자격 레그는 서로 떨어진 프론트 라인 조직이어야 해요.\n• 유자격 주문은 그 달에 산 100PV 또는 500EV 이상의 주문이에요.\n• 직급은 매달 달성하고 결정돼요."),
    ],
    "f": [["📶 유니레벨 보너스", "유니레벨 보너스"], ["🌐 풀 보너스 6종", "풀 보너스"]],
})

comp_cards.append({
    "id": "comp-pool", "ico": "🌐", "t": "풀 보너스 6종",
    "s": "임파워먼트 · 리더십 퍼포먼스 · 퍼포먼스 · 다이아몬드 · 블루 · 프레지덴셜",
    "q": ["풀 보너스", "풀보너스", "풀 보너스 6종", "임파워먼트 풀", "리더십 퍼포먼스 풀", "퍼포먼스 풀", "다이아몬드 풀", "블루 다이아몬드 풀", "프레지덴셜 다이아몬드 풀"],
    "b": [
        T("tx", "🌐 풀 보너스란", "특정 직급을 달성하면 전 세계 매출의 일부를 배당으로 나눠 받는 보너스예요.\nTGV 조건을 채우면 '최대 배당', 못 채우면 '기본 배당'을 받아요."),
        tbl("1️⃣ 임파워먼트 풀 · 글로벌 매출 1.5%", ["직급", "배당", "자격 조건 (100PV 이상 신규 추천)"], [
            ["프리미어", "1", "1명"],
            ["실버", "1", "1명"],
            ["골드", "1 / 2", "1명 → 1배당 · 2명 → 최대 2배당"],
        ], n="추가 배당 없음 · 매달 프리미어·실버·골드 직급 달성 + 100PV 이상 신규 추천"),
        tbl("2️⃣ 리더십 퍼포먼스 풀 · 글로벌 매출 2%", ["직급", "배당", "TGV"], [
            ["실버", "1", "없음"],
            ["골드", "5", "없음"],
            ["플래티넘", "10", "없음"],
        ], n="추가 배당: 직접 추천한 신규 엘리트 명수만큼 +1배당 (무제한)"),
        tbl("3️⃣ 퍼포먼스 풀 · 글로벌 매출 1.5%", ["직급", "배당 (기본 / 최대)", "TGV"], [
            ["플래티넘", "1 / 3", "4,000"],
            ["다이아몬드", "3 / 4", "6,000"],
            ["블루 다이아몬드", "3 / 6", "12,000"],
            ["프레지덴셜 다이아몬드", "3 / 8", "18,000"],
        ], n="추가 배당: 직접 추천한 신규 프리미어 명수만큼 +2배당 (무제한)"),
        tbl("4️⃣ 다이아몬드 풀 · 글로벌 매출 1%", ["직급", "배당 (기본 / 최대)", "TGV"], [
            ["다이아몬드", "2 / 4", "6,000"],
        ], n="추가 배당: 직접 추천한 신규 프리미어 명수만큼 +1배당 (무제한)"),
        tbl("5️⃣ 블루 다이아몬드 풀 · 글로벌 매출 1%", ["직급", "배당 (기본 / 최대)", "TGV"], [
            ["블루 다이아몬드", "2 / 4", "12,000"],
        ], n="추가 배당: 직접 추천한 신규 프리미어 명수만큼 +1배당 (무제한)"),
        tbl("6️⃣ 프레지덴셜 다이아몬드 풀 · 글로벌 매출 1%", ["직급", "배당 (기본 / 최대)", "TGV"], [
            ["프레지덴셜 다이아몬드", "2 / 4", "18,000"],
        ], n="추가 배당: 직접 추천한 신규 실버 명수만큼 +1배당 (무제한)"),
        T("tx", "📌 참고", "• TGV 조건을 채워야 오른쪽의 최대 배당을 받고, 못 채우면 왼쪽의 기본 배당을 받아요.\n• 다이아몬드 이상은 TGV를 못 채우면 개인성장볼륨(PGV) 1,200으로 대체할 수 있어요. (2026년 1월부터 적용)\n• 배당금은 그 달의 매출 실적에 따라 달라질 수 있고, 다음 직급으로 쌓이지 않아요."),
    ],
    "f": [["🏅 직급 달성 조건표", "직급 달성 조건표"], ["🗂 4대 보너스 한눈에", "한눈에 보는 4대 보너스"]],
})

comp_cards.append({
    "id": "comp-202607", "ico": "🗓", "t": "2026년 7월 변경 안내",
    "s": "7월 1일 시행 · 재가입 회원 FS · 3개월 엘리트 자리이동",
    "q": ["2026년 7월 보상 플랜 변경", "2026년 7월 변경 안내", "7월 변경", "202607", "재가입 회원 패스트 스타트", "3개월 엘리트 자리이동"],
    "b": [
        T("tx", "🗓 시행일", "2026년 7월 1일부터 시행된 '플레이스먼트 & 보상플랜 변경 안내'예요. 큰 변경은 두 가지예요."),
        T("tx", "1️⃣ 재가입 회원 패스트 스타트 보너스 발생", "• 변경 전: 1년 이상 비활동한 회원이 재가입 후 발생시킨 주문 → 유니레벨 보너스\n• 변경 후: 1년 이상 비활동한 회원이 재가입 후 60일 안에 발생시킨 주문 → 패스트 스타트 보너스 (1대 20% · 2대 10% · 3대 5%)\n• 재가입 후 60일이 지난 주문 → 유니레벨 보너스\n• 6개월 비활동 뒤 재가입한 경우 → 기존 규정대로 유니레벨 보너스"),
        T("tx", "2️⃣ 3개월 엘리트 자리이동", "• 변경 전: 다이아몬드 이상 리더가 직접 추천한 회원이 누군가를 후원한 날짜부터 90일 안에 프리미어 직급을 달성하면 업라인으로 이동 가능\n• 변경 후: 플래티넘 이상 리더가 직접 추천한 회원이 등록월(또는 재가입월) 기준 3개월 안에 엘리트 직급을 달성하면 후원인 이동 가능"),
        T("tx", "✅ 자리이동 조건", "• 추천인은 플래티넘 이상(최근 6개월 안에 1회 이상 플래티넘 이상 달성)이고, 추천인 이동을 한 이력이 없어야 해요.\n• 신규 엘리트 회원은 엘리트 달성 월에 최소 1,500PV가 직접 추천한 최소 5명의 회원에게서 발생해야 해요.\n• 추천인은 신규 엘리트가 첫 달성한 뒤 2주 안에 엘리트 이동 양식을 담당 AM 또는 플레이스먼트 팀에 제출해야 해요.\n• 건전하지 않은 방식으로 직급을 달성한 경우 거절될 수 있어요.\n• 이동하는 엘리트는 추천인이 지정하는 자리 어디든 이동할 수 있어요. (굳이 업라인일 필요는 없어요)"),
    ],
    "f": [["⚡ 패스트 스타트 보너스", "패스트 스타트 보너스"], ["🏅 직급 달성 조건표", "직급 달성 조건표"]],
})

assert len(comp_cards) == 9

comp_js = """
  /* ══════════════════════════════════════════════════════════
     💼 보상 플랜 8장 (2026-12-23 · 도테라 코리아 공식 PDF 전수 대조)
     - comp-index(목록) + comp-overview · comp-terms · comp-fs · comp-po3 ·
       comp-unilevel · comp-ranks · comp-pool · comp-202607 = 9장
     - 근거: 2026-compensation-plan.pdf · 202607_compensation.pdf(2026-07-01 시행) ·
       260812_Distributor-Guide-Book.pdf(제10조 보상플랜)
     - comp-* 하위 카드를 열면 comp-index는 그대로 두고 아래에 카드가 붙는다
     ══════════════════════════════════════════════════════════ */
  var COMP_LABELS = {"comp-index": "보상 플랜", "comp-overview": "한눈에 보는 4대 보너스", "comp-terms": "보상 플랜 용어", "comp-fs": "패스트 스타트 보너스", "comp-po3": "파워 오브 쓰리 + 부스트", "comp-unilevel": "유니레벨 보너스", "comp-ranks": "직급 달성 조건표", "comp-pool": "풀 보너스 6종", "comp-202607": "2026년 7월 변경 안내"};
  function compMatch(raw){
    var s = String(raw || '').replace(/\\s+/g, ' ').trim();
    if (!s) return null;
    var q0 = norm(s).replace(/^[^a-z0-9가-힣ㄱ-ㅎ]+/, '');
    if (!q0) return null;
    var base = q0.replace(/(알려줘|보여줘|열어줘|보기|열기|목록|전체|안내|설명|뭐야|뭐지|조건|방법|이란|뜻|계산)$/g, '');
    if (!base) return null;
    if (base.indexOf('보상플랜') === 0 || base === '보상' || base === '보너스' || base === '수당' || base === '보너스플랜'){
      var rest0 = base.replace(/^보상플랜|^보너스플랜/, '');
      if (!rest0 || /^(목록|전체|목차|8장|안내)$/.test(rest0)) return 'comp-index';
      base = rest0;
    }
    if (/^(2026년?7월|7월변경|202607|7월1일|변경안내|재가입|자리이동|3개월엘리트|엘리트자리이동)/.test(base)) return 'comp-202607';
    if (/패스트스타트|faststart|^fs$/.test(base)) return 'comp-fs';
    if (/파워오브쓰리|파워오브3|파워쓰리|^po3$|부스트/.test(base)) return 'comp-po3';
    if (/유니레벨|unilevel/.test(base)) return 'comp-unilevel';
    if (/풀보너스|임파워먼트|리더십퍼포먼스|퍼포먼스풀|다이아몬드풀|블루다이아몬드풀|프레지덴셜다이아몬드풀/.test(base)) return 'comp-pool';
    if (/^(직급|직급조건|직급달성|직급표|직급조건표|랭크|랭크조건)/.test(base)) return 'comp-ranks';
    if (/^(tgv|pgv|egv|유자격레그|랭크컴프레션|유자격주문|보상플랜용어)$/.test(base) || /^용어/.test(base)) return 'comp-terms';
    if (/^(2026년?7월|7월변경|202607|7월1일|변경안내|재가입|자리이동|3개월엘리트|엘리트자리이동)/.test(base)) return 'comp-202607';
    if (/^(한눈에|4대보너스|보너스종류|보상플랜개요|개요)/.test(base)) return 'comp-overview';
    if (/^보상플랜/.test(q0)) return 'comp-index';
    return null;
  }

  var COMP_CARDS = """ + json.dumps(comp_cards, ensure_ascii=False) + """;
  (function(){ for (var compI = 0; compI < COMP_CARDS.length; compI++) KB.push(COMP_CARDS[compI]); })();
"""
s = s.replace(anchor_soc_push, anchor_soc_push + comp_js, 1)

# expose in window.__bot (both assignments)
assert s.count('socMatch: socMatch,') == 1
s = s.replace('socMatch: socMatch,', 'socMatch: socMatch, compMatch: compMatch, COMP_LABELS: COMP_LABELS, COMP_CARDS: COMP_CARDS,')

open(p, 'w', encoding='utf-8').write(s)
print('OK len', orig_len, '->', len(s), 'delta', len(s) - orig_len)
