# -*- coding: utf-8 -*-
"""2026-12-23(4차) diffuser-oils 정리 · bk2-diffuser-recipes steps 재구성 · 제품명 교정

- diffuser-oils: 🧭 어떤 라인 tx를 합니다체로(성분 동일·용도 방향용), wn 주의 블록 삭제
- bk2-diffuser-recipes: ①~⑭ 한 문단 → 상황별 big steps 2블록으로 분리
- steps 렌더에 b.big 지원 + CSS (.ssteps.big)
- 제품명: 클래리파이 → 클리어리파이, 퓨어리파이 → 퓨리파이
실행: python3 patch_final_tweaks.py
"""
import json
import re

PATH = 'index.html'
s = open(PATH, encoding='utf-8').read()
orig_len = len(s)

def rep(old, new, cnt=1):
    global s
    assert old in s, 'anchor not found: ' + old[:70]
    s = s.replace(old, new, cnt)

# ── 1) steps 렌더에 big 클래스 지원 + CSS ───────────────────
rep("sh += '<ol class=\"ssteps\">' + (b.a || []).map(function(x){",
    "sh += '<ol class=\"ssteps' + (b.big ? ' big' : '') + '\">' + (b.a || []).map(function(x){")
rep("  .sstep .sb.dil{background:#FBE9E4;color:#9C4A33}",
    "  .sstep .sb.dil{background:#FBE9E4;color:#9C4A33}\n"
    "  .ssteps.big{margin:4px 0 0}\n"
    "  .ssteps.big .sstep{padding:13px 0;font-size:14px;line-height:1.65;border-bottom-color:#E7EFEA}\n"
    "  .ssteps.big .sn{width:24px;height:24px;font-size:13px;background:#CFE6D8;color:#234F3B}\n"
    "  .ssteps.big .so{display:block;font-size:15.5px;font-weight:800;color:#173D2C;margin-bottom:3px;line-height:1.4}\n"
    "  .ssteps.big .sp{display:block;font-size:14px;color:#3E5C4C;line-height:1.65}\n"
    "  .ssteps.big .sp:before{content:''}")

# ── 2) bk2-diffuser-recipes 재구성 ─────────────────────────
start_anchor = '    {\n      "id": "bk2-diffuser-recipes"'
start = s.index(start_anchor)
end = s.index('\n    },\n    {\n      "id": "bk2-pet-recipes"', start)
new_card = '''    {
      "id": "bk2-diffuser-recipes",
      "ico": "🕯",
      "t": "발향 레시피 · 상황별 디퓨저",
      "s": "2~3방울로 분위기 바꾸기",
      "q": ["발향 레시피", "디퓨저 레시피", "방향 조합", "집안 향", "공기 정화"],
      "p": 0,
      "b": [
        {"v": "steps", "l": "📖 상황별 발향 레시피 1~6", "big": 1, "a": [
          ["1", "공기 정화", "클리어리파이 5 + 사이프레스 3 + 레몬 3방울 또는 퓨리파이 3 + 시트러스 블리스 4 + 이지에어 4방울"],
          ["2", "기분 전환", "베르가못·자몽·라임·레몬·오렌지 각 2방울"],
          ["3", "목표 성취", "베르가못·자몽·라임·레몬·오렌지 각 2방울, 또는 얼라인 2 + 오렌지 3 + 인튠 2방울"],
          ["4", "무기력", "샌달우드 3 + 시트러스 블리스 6방울"],
          ["5", "미세먼지", "자몽·클리어리파이·이지에어·그린만다린 각 3방울, 또는 클리어리파이·퓨리파이 각 6방울"],
          ["6", "숲속 피톤치드", "사이프레스·시더우드·주니퍼 베리 각 3방울, 또는 히노키 3 + 사이프레스 3 + 시베리안 퍼 4 + 레몬 2방울"]
        ]},
        {"v": "steps", "l": "📖 기분·상황별 발향 레시피 7~14", "big": 1, "a": [
          ["7", "스트레스 해소", "세레니티 2 + 어댑티브 2 + 오렌지 6방울"],
          ["8", "안티 바이러스", "온가드·클로브·코파이바·티트리·오렌지 각 2방울, 또는 레몬·티트리·온가드 각 3방울"],
          ["9", "침실", "파촐리·일랑일랑·로즈·위스퍼 중 좋은 향 6방울"],
          ["10", "총명한 두뇌", "로즈마리 10 + 레몬 10 + 프랑킨센스 10 + 타임 10 + 페퍼민트 10 + 바질 10방울을 원액으로 블렌딩해 10방울씩"],
          ["11", "피곤할 때", "베르가못 4 + 그린만다린 3 + 로즈마리 3방울"],
          ["12", "화가 날 때", "피스 필·제라늄·라벤더·사이프레스 각 2방울"],
          ["13", "10살 미만 아이", "라벤더 5 + 오렌지 5방울(필수)"],
          ["14", "10살 이상 아이", "클래리 세이지 2 + 오렌지 5 + 레몬 3방울"]
        ]},
        {"v": "wn", "l": "안전", "t": "디퓨저는 물을 채워 계속 발향해요. 아이·반려동물·임신부가 있는 방에서는 강한 오일(오레가노·타임)을 1방울부터 쓰세요."}
      ],
      "f": [["📞 제품 문의", "제품 문의"]]
    }'''
s = s[:start] + new_card + s[end:]

# ── 3) diffuser-oils 카드: 어떤 라인 합니다체 · wn 삭제 ─────
k = s.index('var CARDS = [{"id":"diffuser-oils"')
k2 = s.index('\n', k)
prefix = 'var CARDS = '
line = s[k:k2]
assert line.startswith(prefix) and line.endswith(';')
cards = json.loads(line[len(prefix):-1])
for c in cards:
    if c['id'] == 'diffuser-oils':
        new_b = []
        for b in c['b']:
            if b.get('v') == 'tx' and b.get('l', '').startswith('🧭 어떤 라인'):
                b['t'] = "방향 오일은 도테라 코리아가 디퓨저용으로 따로 만든 공간 향 라인입니다. 성분은 도테라 에센셜 오일과 똑같이 순수 천연 오일이고, 용도가 방향용으로 등록된 제품입니다(페퍼민트 ↔ 페퍼민트 쿨링처럼). 15mL 스프레이형이라 물 없이 화이트 에어 디퓨저에 그대로 끼워 쓰고, 피부 도포·섭취용은 아닙니다."
            if b.get('v') == 'wn':
                continue  # wn 주의 블록 삭제
            new_b.append(b)
        c['b'] = new_b
s = s[:k] + prefix + json.dumps(cards, ensure_ascii=False, separators=(',', ':')) + ';' + s[k2:]

# ── 4) 제품명 교정 ─────────────────────────────────────────
n1 = s.count('클래리파이')
s = s.replace('클래리파이', '클리어리파이')
n2 = s.count('퓨어리파이')
s = s.replace('퓨어리파이', '퓨리파이')

open(PATH, 'w', encoding='utf-8').write(s)
print('patched3:', orig_len, '->', len(s), '| 클래리파이→클리어리파이', n1, '| 퓨어리파이→퓨리파이', n2)
