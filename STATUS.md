# 배포 상태 (2026-12-16 20:00 KST)

- 저장소 `kimhj1240-crypto/wonderwoman-aroma-chatbot` (Public, default branch `main`)
- ✅ GitHub Pages **활성** — https://kimhj1240-crypto.github.io/wonderwoman-aroma-chatbot/ HTTP 200
- ✅ 최신 배포: commit `e92ade6` — "블렌딩 가이드 북 카드 제목·주제 칩 이름 정리"
  - `677fa20`: 블렌딩 가이드 북 전편 반영 (bk2 카드 **394장**)
  - 라이브 바이트 2,271,409 (`bk2-fibromyalgia` 포함 확인)
  - `index.html` = `downloads/wonderwoman_aroma_chatbot.html` 복사본
- 반영 범위 (책 178쪽)
  - 증상별 사전: 가 p.13 ~ 하 p.114 (앞선 21장 + 이번 394장)
    · 이번 작업: 바 후반 p.54~ 하 p.114 전체, 그리고 앞선 작업에서 빠져 있던 **p.33~53 누락분**
  - Part 03 생활 속 오일(p.115~134): 음료·음식·뷰티·발향·반려동물·생활 아로마
  - Part 04~05 오일·블렌드 사전, Part 06 활용표, Part 07 인체 시스템,
    Part 08 건강식품 라인업, Part 09 8단계 터치, Part 10 장 마사지, Part 11 자기 진단표
- ✅ 라이브 확인: "섬유근육통" → 「섬유근육통 · 온몸이 쑤실 때」(책 p.58),
  "음료 레시피" → 「음료 레시피 · 차·라떼·에이드」(책 p.115~118),
  "갱년기 열감" → 「갱년기 열감 · 얼굴이 화끈」(책 p.76),
  "8단계 터치" → 「아로마 8단계 터치」(Part 09)
  - 스크린샷 `browser/ww_book_live_drinks-2026-12-16-195724.png`,
    `browser/ww_book_live_8step-2026-12-16-195922.png`
- 검증 스크립트 전부 통과
  - `work/supplements/verify2.py` — 통과 (KB 532장 · 칩 1,537+ 연결 실패 0)
  - `work/chatbot_mobile/verify_mobile.py` — 통과 (320/360/390/414px 줄바꿈·제목 0건)
  - `work/blending_book/verify_bk2.py` — 통과 (bk2 카드 394장 대표 검색어 라우팅 불일치 0)
- 남은 것: 책 p.13~32(가~나·뇌) 약 100항목은 아직 카드가 없음(앞선 두 작업 범위 밖).
- 작업 기록: `downloads/블렌딩가이드북_확인결과와_챗봇반영_2026-12-16.md`
