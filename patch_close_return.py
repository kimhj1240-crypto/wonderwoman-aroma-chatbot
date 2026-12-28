# -*- coding: utf-8 -*-
"""2026-12-23: 도테라 톡톡 — ✕ / ✕ 닫기 → 바로 앞 부모 목록으로 복귀 통일
- 증상별 레시피(bk-guide → 초성 목록 → 레시피), 오일 도감(oillist → 초성 목록 → 오일)
- 홈 타일 허브 카드(건강기능식품·스킨케어·생활용품·DIY·펫 테라피·도테라 회사 이야기·회원 혜택·레시피북)
- 전 제품 리스트(price-list-index → pl-* 카테고리 → 제품/오일 카드)
- 초성 목록(증상·오일·건강 상태)에 ✕ 목록 닫기 버튼 추가
- 기존 심포니(soc-* · osm-*) · 보상 플랜(comp-*) 규칙은 그대로 유지
"""
import io, sys

PATH = 'index.html'
src = io.open(PATH, encoding='utf-8').read()
orig = src
count = 0

def rep(old, new, n=1):
    global src, count
    c = src.count(old)
    if c != n:
        print('!! replacement count', c, 'expected', n, '::', old[:90].replace('\n', '\\n'))
        sys.exit(1)
    src = src.replace(old, new)
    count += 1
    print('ok', count, '::', old[:70].replace('\n', '\\n'))

# 1) CSS — 초성 목록 머리줄 + ✕
rep("""  .chips.cslist .chip:active,
  .chips.soc .chip:active,
  .tacc-b .chips .chip:active{
    background:#E2F0E6;border-color:#7EB093;transform:scale(.98);
  }
""",
"""  .chips.cslist .chip:active,
  .chips.soc .chip:active,
  .tacc-b .chips .chip:active{
    background:#E2F0E6;border-color:#7EB093;transform:scale(.98);
  }
  /* ── 2026-12-23: 초성 목록 머리줄 + 목록 닫기 ✕ — 닫으면 바로 앞 목록 카드로 복귀 ── */
  .cslist-head{display:flex;align-items:flex-start;gap:8px;margin:0 0 2px}
  .cslist-head p{flex:1 1 auto;min-width:0;margin:0}
  .cslist-head .cslist-x{flex:0 0 auto;margin-top:-1px}
""")

# 2) pendingListRow 상태 변수
rep("""  var calcSeq = 0;
  var busy = false;
  var chatGen = 0;
""",
"""  var calcSeq = 0;
  var busy = false;
  var chatGen = 0;
  /* 2026-12-23: 목록 행(목록 카드 · 초성 목록) 안의 버튼을 눌러 하위 카드를 열면 그 행을 기억해 두었다가,
     새 카드를 열 때 조상 목록까지 남겨 ✕ 닫기로 바로 앞 목록에 돌아오게 한다. 입력창 검색은 새 대화라 비운다. */
  var pendingListRow = null;
""")

# 3) bindChips — 누른 버튼이 목록 행 안이면 기억
rep("""  function bindChips(root){
    var nodes = root.querySelectorAll('[data-ask]');
    for (var i=0;i<nodes.length;i++){
      nodes[i].addEventListener('click', function(){
        ask(this.getAttribute('data-ask'), true);
      });
    }
    var knodes = root.querySelectorAll('[data-openkey]');
    for (var ki=0;ki<knodes.length;ki++){
      knodes[ki].addEventListener('click', function(){
        askByKey(this.getAttribute('data-openlabel') || '', this.getAttribute('data-openkey') || '');
      });
    }
""",
"""  function bindChips(root){
    var nodes = root.querySelectorAll('[data-ask]');
    for (var i=0;i<nodes.length;i++){
      nodes[i].addEventListener('click', function(){
        if (busy) return;
        pendingListRow = listRowOf(this);
        ask(this.getAttribute('data-ask'), true);
      });
    }
    var knodes = root.querySelectorAll('[data-openkey]');
    for (var ki=0;ki<knodes.length;ki++){
      knodes[ki].addEventListener('click', function(){
        if (busy) return;
        pendingListRow = listRowOf(this);
        askByKey(this.getAttribute('data-openlabel') || '', this.getAttribute('data-openkey') || '');
      });
    }
""")

# 4) 입력창 추천 칩 클릭 — 목록 부모 없음
rep("""        btns[j].addEventListener('click', function(){
          var askText = this.getAttribute('data-sug');
          hideSug();
          ask(askText, true);
        });
""",
"""        btns[j].addEventListener('click', function(){
          var askText = this.getAttribute('data-sug');
          hideSug();
          pendingListRow = null;
          ask(askText, true);
        });
""")

# 5) resetChat
rep("""  function resetChat(){
    if (!log) return;
    chatGen++;
    busy = false;
    hideSug();
""",
"""  function resetChat(){
    if (!log) return;
    chatGen++;
    busy = false;
    pendingListRow = null;
    hideSug();
""")

# 6) openFromKey (즐겨찾기·보관함 시트)
rep("""    if (!e) return;
    closeSheet();
    var row = reply({ kind: 'hit', type: p[0], e: e, related: [], labels: [] });
""",
"""    if (!e) return;
    closeSheet();
    pendingListRow = null;
    var row = reply({ kind: 'hit', type: p[0], e: e, related: [], labels: [] });
""")

# 7) 전체 주제 보기 인라인 토글 클릭
rep("""      var openKey = el.getAttribute('data-openkey');
      if (openKey){ closeTopics(); askByKey(el.getAttribute('data-openlabel') || '', openKey); return; }
      var askText = el.getAttribute('data-ask');
      if (askText){ closeTopics(); ask(askText, true); return; }
""",
"""      var openKey = el.getAttribute('data-openkey');
      if (openKey){ closeTopics(); pendingListRow = listRowOf(el); askByKey(el.getAttribute('data-openlabel') || '', openKey); return; }
      var askText = el.getAttribute('data-ask');
      if (askText){ closeTopics(); pendingListRow = listRowOf(el); ask(askText, true); return; }
""")

# 8) 목록 행 판별·체인·유지 토큰 헬퍼 + closeOpenCards 의 data-listid 유지
rep("""  function cardKeepIds(id){
    if (typeof id !== 'string' || !id) return [];
    if (id === 'soc-index' || id === 'comp-index') return [];
    if (id === 'osm-index') return ['soc-index'];
    if (id.indexOf('soc-') === 0 || id.indexOf('osm-') === 0) return ['soc-index', 'osm-index'];
    if (id.indexOf('comp-') === 0) return ['comp-index'];
    return [];
  }
  function closeOpenCards(keep){
    if (!log || !log.children) return;
    var keepIds = {};
    if (typeof keep === 'string' && keep) keepIds[keep] = 1;
    else if (keep && keep.length){ for (var q = 0; q < keep.length; q++) keepIds[keep[q]] = 1; }
    var rows = [];
    for (var i = 0; i < log.children.length; i++){
      var r = log.children[i];
      var rid = (r && r.getAttribute) ? r.getAttribute('data-cardid') : null;
      if (rid && keepIds[rid]) continue;
      if (r && r.getAttribute && r.getAttribute('data-cardrow')) rows.push(r);
    }
""",
"""  /* 2026-12-23: 닫으면 바로 앞 부모 목록으로 복귀 — '목록 성격'의 카드(허브 타일·가격표 카테고리)인지 */
  function isListCard(e){
    var id = (e && typeof e.id === 'string') ? e.id : '';
    if (!id) return false;
    if (id === 'bk-guide' || id === 'oillist' || id === 'supplements' || id === 'skin-index' ||
        id === 'diy-index' || id === 'home-index' || id === 'company-index' || id === 'pet-index' ||
        id === 'price-list-index' || id === 'member-index' || id === 'recipebook-index' ||
        id === 'soc-index' || id === 'comp-index' || id === 'osm-index') return true;
    if (id.indexOf('pl-') === 0) return true;
    return false;
  }
  /* 지금 누른 버튼이 목록 행(목록 카드 행 · 증상/오일 초성 목록 행) 안에 있으면 그 행을 돌려준다.
     건강 상태별 레시피 초성 목록(osmlist)은 기존처럼 레시피를 열 때 목록으로 되돌아가므로 목록 행으로 치지 않는다. */
  function listRowOf(el){
    var r = el;
    while (r && r !== log){
      if (r.getAttribute && r.getAttribute('data-listrow')) return r;
      r = r.parentNode;
    }
    return null;
  }
  /* 누른 목록 행까지의 카드 체인(조상 목록 포함). 새로 열 카드와 같은 id를 만나면 거기서 끊는다
     (예: 가격표 카드의 '← 전체 목록' → 위에 있던 같은 목록은 지우고 새로 한 장만) */
  function chainTokens(row, newId){
    var out = [];
    if (!row || !log || !log.children) return out;
    for (var i = 0; i < log.children.length; i++){
      var r = log.children[i];
      if (r && r.getAttribute && r.getAttribute('data-cardrow')){
        var tok = r.getAttribute('data-cardid') || r.getAttribute('data-listid');
        if (newId && tok === newId) break;
        if (tok) out.push(tok);
      }
      if (r === row) break;
    }
    return out;
  }
  function mergeKeepTokens(keep, newId, pRow){
    var out = [], seen = {};
    function add(t){ if (!t || seen[t]) return; seen[t] = 1; out.push(t); }
    if (typeof keep === 'string' && keep) add(keep);
    else if (keep && keep.length){ for (var i = 0; i < keep.length; i++) add(keep[i]); }
    if (pRow && pRow.getAttribute && pRow.getAttribute('data-listrow')){
      var chain = chainTokens(pRow, newId);
      for (var j = 0; j < chain.length; j++) add(chain[j]);
    }
    return out;
  }
  function cardKeepIds(id){
    if (typeof id !== 'string' || !id) return [];
    if (id === 'soc-index' || id === 'comp-index') return [];
    if (id === 'osm-index') return ['soc-index'];
    if (id.indexOf('soc-') === 0 || id.indexOf('osm-') === 0) return ['soc-index', 'osm-index'];
    if (id.indexOf('comp-') === 0) return ['comp-index'];
    return [];
  }
  function closeOpenCards(keep){
    if (!log || !log.children) return;
    var keepIds = {};
    if (typeof keep === 'string' && keep) keepIds[keep] = 1;
    else if (keep && keep.length){ for (var q = 0; q < keep.length; q++) keepIds[keep[q]] = 1; }
    var rows = [];
    for (var i = 0; i < log.children.length; i++){
      var r = log.children[i];
      var rid = (r && r.getAttribute) ? r.getAttribute('data-cardid') : null;
      var lid = (r && r.getAttribute) ? r.getAttribute('data-listid') : null;
      if ((rid && keepIds[rid]) || (lid && keepIds[lid])) continue;
      if (r && r.getAttribute && r.getAttribute('data-cardrow')) rows.push(r);
    }
""")

# 9) reply() 시작 — 누른 목록 행 캡처
rep("""  function reply(result){
    var html = '', plain = '';
""",
"""  function reply(result){
    var pRow = pendingListRow;
    pendingListRow = null;
    var html = '', plain = '';
""")

# 10) cslist / osmlist 렌더링 + 유지 규칙
rep("""    } else if (result.kind === 'cslist'){
      var csItems = csListData(result.type, result.letter);
      var csWho = (result.type === 'symptom') ? '증상' : '오일';
      if (!csItems.length){
        html = '<p><strong>' + esc(result.letter) + '</strong>으로 시작하는 ' + csWho + '이 아직 없어요.</p>';
      } else {
        html = '<p><strong>' + esc(result.letter) + '</strong>으로 시작하는 ' + csWho + ' <b>' + csItems.length + '개</b>예요.' +
          '<br><span class="tiny">' + csWho + ' 이름을 누르면 바로 카드가 열려요.</span></p>' +
          chipsHTML(csItems, 'cslist');
      }
      closeOpenCards();
      var csrow = addRow('bot', html);
      if (csrow && csrow.setAttribute) csrow.setAttribute('data-cardrow', '1');
    } else if (result.kind === 'osmlist'){
      var olItems = osmListData(result.letter);
      if (!olItems.length){
        html = '<p><strong>' + esc(result.letter) + '</strong>으로 시작하는 건강 상태가 아직 없어요.</p>';
      } else {
        html = '<p><strong>' + esc(result.letter) + '</strong>으로 시작하는 건강 상태 <b>' + olItems.length + '개</b>예요.' +
          '<br><span class="tiny">이름을 누르면 바로 레시피 카드가 열려요.</span></p>' + chipsHTML(olItems, 'cslist');
      }
      closeOpenCards(['soc-index', 'osm-index']);
      var olrow = addRow('bot', html);
      if (olrow && olrow.setAttribute) olrow.setAttribute('data-cardrow', '1');
    } else if (result.kind === 'fallback'){
""",
"""    } else if (result.kind === 'cslist'){
      var csItems = csListData(result.type, result.letter);
      var csWho = (result.type === 'symptom') ? '증상' : '오일';
      var csClose = '<button type="button" class="cclose cslist-x" data-card-close="1" aria-label="목록 닫기" title="목록 닫기">✕</button>';
      if (!csItems.length){
        html = '<div class="cslist-head"><p><strong>' + esc(result.letter) + '</strong>으로 시작하는 ' + csWho + '이 아직 없어요.</p>' + csClose + '</div>';
      } else {
        html = '<div class="cslist-head"><p><strong>' + esc(result.letter) + '</strong>으로 시작하는 ' + csWho + ' <b>' + csItems.length + '개</b>예요.' +
          '<br><span class="tiny">' + csWho + ' 이름을 누르면 바로 카드가 열려요.</span></p>' + csClose + '</div>' +
          chipsHTML(csItems, 'cslist');
      }
      /* 2026-12-23: 증상별 레시피(bk-guide) · 오일 도감(oillist)에서 들어온 초성 목록은 부모 목록을 남긴다 */
      closeOpenCards(mergeKeepTokens([], null, pRow));
      var csrow = addRow('bot', html);
      if (csrow && csrow.setAttribute){
        csrow.setAttribute('data-cardrow', '1');
        csrow.setAttribute('data-listrow', '1');
        csrow.setAttribute('data-listid', (result.type === 'oil') ? 'cs-oil' : 'cs-symptom');
      }
    } else if (result.kind === 'osmlist'){
      var olItems = osmListData(result.letter);
      var olClose = '<button type="button" class="cclose cslist-x" data-card-close="1" aria-label="목록 닫기" title="목록 닫기">✕</button>';
      if (!olItems.length){
        html = '<div class="cslist-head"><p><strong>' + esc(result.letter) + '</strong>으로 시작하는 건강 상태가 아직 없어요.</p>' + olClose + '</div>';
      } else {
        html = '<div class="cslist-head"><p><strong>' + esc(result.letter) + '</strong>으로 시작하는 건강 상태 <b>' + olItems.length + '개</b>예요.' +
          '<br><span class="tiny">이름을 누르면 바로 레시피 카드가 열려요.</span></p>' + olClose + '</div>' + chipsHTML(olItems, 'cslist');
      }
      closeOpenCards(mergeKeepTokens(['soc-index', 'osm-index'], null, pRow));
      var olrow = addRow('bot', html);
      if (olrow && olrow.setAttribute) olrow.setAttribute('data-cardrow', '1');
    } else if (result.kind === 'fallback'){
""")

# 11) hit — 유지 토큰 + 목록 카드 표시
rep("""      var keepCardIds = [];
      if (result.type !== 'oil' && e && typeof e.id === 'string') keepCardIds = cardKeepIds(e.id);
      closeOpenCards(keepCardIds);
      var row = addRow('bot', html);
      if (row && row.setAttribute){
        row.setAttribute('data-cardrow', '1');
        if (result.type !== 'oil' && e && e.id) row.setAttribute('data-cardid', e.id);
      }
""",
"""      var newCardId = (result.type !== 'oil' && e && typeof e.id === 'string') ? e.id : null;
      var keepCardIds = newCardId ? cardKeepIds(newCardId) : [];
      /* 2026-12-23: 목록 행 안에서 눌러 연 카드면 조상 목록을 남겨 ✕ 닫기로 바로 앞 목록에 돌아오게 한다 */
      keepCardIds = mergeKeepTokens(keepCardIds, newCardId, pRow);
      closeOpenCards(keepCardIds);
      var row = addRow('bot', html);
      if (row && row.setAttribute){
        row.setAttribute('data-cardrow', '1');
        if (newCardId){
          row.setAttribute('data-cardid', e.id);
          if (isListCard(e)) row.setAttribute('data-listrow', '1');
        }
      }
""")

# 12) ask() — 입력창 검색(quiet 아님)은 새 대화라 pendingListRow 비움
rep("""  function ask(text, quiet){
    if (busy) return;
    var t = String(text || '').trim();
    if (!t) return;
    busy = true;
    if (!quiet) addRow('me', t);
""",
"""  function ask(text, quiet){
    if (busy) return;
    var t = String(text || '').trim();
    if (!t) return;
    busy = true;
    if (!quiet) pendingListRow = null;
    if (!quiet) addRow('me', t);
""")

io.open(PATH, 'w', encoding='utf-8').write(src)
print('WROTE', PATH, 'replaced blocks:', count, 'delta bytes:', len(src) - len(orig))
