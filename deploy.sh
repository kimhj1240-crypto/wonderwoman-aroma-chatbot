#!/usr/bin/env bash
# 원더우먼 아로마 도우미 챗봇 → GitHub Pages 배포
# 전제: 저장소 kimhj1240-crypto/wonderwoman-aroma-chatbot 이 존재하고,
#       Pickle 앱이 그 저장소 접근 권한을 가지고 있어야 한다.
# (없으면: https://github.com/new 에서 Public 저장소 생성 →
#         https://github.com/apps/pickle/installations/new 에서 그 저장소 선택)
set -u
OWNER=kimhj1240-crypto
REPO=wonderwoman-aroma-chatbot
URL="https://${OWNER}.github.io/${REPO}/"
cd "$(dirname "$0")" || exit 1

echo "== 1) 저장소 확인 =="
if ! gh api "/repos/${OWNER}/${REPO}" --jq '.full_name,.default_branch,.permissions' 2>/dev/null; then
  echo "!! 저장소가 없거나 접근 권한이 없습니다. 위 안내대로 저장소를 만들고 앱에 권한을 주세요."
  exit 2
fi

echo "== 2) 원격 설정 =="
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/${OWNER}/${REPO}.git"
git branch -M main

echo "== 3) main 푸시 =="
if ! git push -u origin main 2>&1; then
  echo "!! push 실패 (권한/설치 범위 확인 필요)"
  exit 3
fi

echo "== 4) GitHub Pages 활성화 (main / root) =="
if gh api -X POST "/repos/${OWNER}/${REPO}/pages" \
      -f "source[branch]=main" -f "source[path]=/" 2>&1 | head -5; then
  echo "   POST pages 요청 완료"
else
  echo "   POST 실패 → PUT 시도"
  gh api -X PUT "/repos/${OWNER}/${REPO}/pages" \
      -f "source[branch]=main" -f "source[path]=/" 2>&1 | head -5
fi
echo "   (권한 때문에 실패하면 저장소 Settings → Pages → Branch: main / root 로 한 번 설정)"
gh api "/repos/${OWNER}/${REPO}/pages" --jq '.status,.html_url,.source.branch,.source.path' 2>&1 | head -5

echo "== 5) 라이브 확인 =="
for i in $(seq 1 20); do
  code=$(curl -s -o /tmp/ww_live.html -w '%{http_code}' -m 30 "$URL")
  echo "   [$i] HTTP ${code}"
  if [ "$code" = "200" ] && grep -q "원더우먼 그룹 아로마 도우미" /tmp/ww_live.html \
       && grep -q "1FAIpQLSeRf4TJH8bRSXGx4xrO9480QM_QkpICf3dyEzHq3IheHVsUnA" /tmp/ww_live.html; then
    echo "OK 라이브 URL: ${URL}"
    echo "   바이트: $(wc -c < /tmp/ww_live.html)"
    exit 0
  fi
  sleep 20
done
echo "!! 아직 200/내용 확인 안 됨. 빌드 지연이거나 Pages 설정 대기 상태."
exit 1
