# 배포 상태 (2026-12-16 19:12 KST)

- 저장소 `kimhj1240-crypto/wonderwoman-aroma-chatbot` (Public, default branch `main`)
- ✅ GitHub Pages **활성** — https://kimhj1240-crypto.github.io/wonderwoman-aroma-chatbot/ HTTP 200
- ✅ 최신 배포: commit `013ba31` — "블렌딩 가이드 북 카드 검색 라우팅 보정"
  - 직전 `5fb0948`: 블렌딩 가이드 북 스캔본(178p)에서 다~하 레시피 **21장 추가** (책 p.33~53)
  - 라이브 바이트 1,702,491 (`bk-guide` 문자열 포함 확인)
  - `index.html` = `downloads/wonderwoman_aroma_chatbot.html` 복사본
- ✅ 라이브 확인: "다래끼" → 「다래끼 · 눈가 순한 케어」(책 p.33), "부은 눈" → 「부은 눈 · 아침에 눈이 무거울 때」(책 p.53) 카드 표시
  - 스크린샷 `browser/ww_book_cards_live-2026-12-16-191038.png`
- 검증 스크립트 전부 통과:
  - `work/supplements/verify2.py` — 통과 (KB 103장 · 오일 95장 · 칩 618개 연결 실패 0)
  - `work/chatbot_mobile/verify_mobile.py` — 통과 (320/360/390/414px 줄바꿈·제목 0건)
- 작업 기록: `downloads/블렌딩가이드북_확인결과와_챗봇반영_2026-12-16.md`
