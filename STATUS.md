# 배포 상태 (2026-12-17 15:35 KST)

- 저장소 `kimhj1240-crypto/wonderwoman-aroma-chatbot` (Public, default branch `main`)
- ✅ GitHub Pages **활성** — https://kimhj1240-crypto.github.io/wonderwoman-aroma-chatbot/ HTTP 200
- ✅ 최신: 📚 주제 보기 **아코디언** (대주제 28개 접힘 → 누르면 소주제 펼침)
  - `c5fb20d`: 셰브론 크기·색 조정 / `dd70af3`: ☀️ 이모지가 제목에 남던 문제 수정 / `d47bb75`: 아코디언 개편
  - 390×844 기준 주제 목록 높이 **14,548px(22.6화면) → 1,216px(1.9화면)**
  - 소주제 734칩은 그룹 데이터 그대로, 칩 누르면 예전과 같은 카드 답변
  - 검증 `python3 work/chatbot_mobile/verify_topics.py`
- ✅ 최신 배포(그 이전): `bk3` 카드 117장 = **책 p.13~32 (가~나) 전 구간**
  - `93af5b6`: 블렌딩 가이드 북 가~나(책 p.13~32) 반영 — bk3 카드 117장 + 주제 그룹 `📖 블렌딩 가이드 북 · 가`(96) · `· 나`(21)
  - `4490855`: 주제 칩 이름 정리 (감정 카드 20여 장이 모두 "감정"으로 보이던 것 → "걱정이 많을 때" 등으로 구분)
  - `index.html` = `downloads/wonderwoman_aroma_chatbot.html` 복사본
- 반영 범위 (책 178쪽 전체 완료)
  - 증상별 사전: **가 p.13 ~ 하 p.114** — 기존 415장(앞선 21장 + bk2 394장) + 이번 **bk3 117장**
    · 이번 작업: 가(가려운 피부)~긴장 p.13~29 (96장) + 나(난소)~늑막염 p.30~32 (21장)
    · 책의 표 행 117개 = 카드 117장 (1:1 대응, 누락 없음)
  - Part 03 생활 속 오일(p.115~134), Part 04~11(오일·블렌드 사전, 활용표, 8단계 터치, 장 마사지, 자기 진단표)
- 위험 증상 카드(뇌졸중·뇌종양·간경변·각막염·결핵·골수염·궤저·늑막염 등)에는 **⚠️ 진료가 먼저** 블록
- 검증 스크립트 전부 통과
  - `work/blending_book/verify_bk3.py` — bk3 117장 대표 검색어 불일치 0 · 기존 532장 회귀 0
  - `work/blending_book/verify_bk2.py` — bk2 394장 불일치 0
  - `work/supplements/verify2.py` — KB 649장 · 칩 2,143개 연결 실패 0
  - `work/chatbot_mobile/verify_mobile.py` — 320/360/390/414px 줄바꿈·제목 0건
- ✅ 라이브 확인
  - "각막염" → 「각막염 · 눈가 순한 케어」(책 p.13) + ⚠️ 진료가 먼저
    스크린샷 `browser/ww_bk3_keratitis_live-2026-12-17-102924.png`
  - 주제 보기 → `블렌딩 가이드 북 · 나` → "뇌졸중(중풍)" → 「뇌졸중(중풍) · 회복기 돌봄」
    스크린샷 `browser/ww_bk3_stroke_live-2026-12-17-103551.png`
  - 회귀 확인: "가려운 피부" → 기존 「가려운 피부 · 진정 스프레이」 그대로
- 남은 구간: **없음** (책 p.1~12는 목차·사용 가이드, p.13~177 증상·활용 전 구간 반영)
- 작업 도구: `work/blending_book/bk3cards/`, `build_bk3.py`, `fix_chips_bk3.py`, `verify_bk3.py`
