#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# Stop hook — Claude Code가 한 응답(메인 에이전트 턴)을 마칠 때마다
#             recipient@example.com 으로 이메일 알림을 발송한다.
#
# 등록: 이 플러그인의 hooks/hooks.json (플러그인 설치 시 자동 활성)
# 입력: stdin 으로 Stop 이벤트 JSON (last_assistant_message / session_id / cwd ...)
# 출력: 항상 exit 0 (절대 Claude 를 재실행시키지 않음 — block/ exit 2 금지)
#
# 스위치:
#   QJC_STOP_NOTIFY_DISABLED=1   → 알림 끔 (조용히 종료)
#   STOP_NOTIFY_COOLDOWN=<초>     → 직전 발송 후 N초 이내 재발동이면 skip (기본 0 = 매번)
#                                   ⚠ 공유 배포 시 폭주 방지로 30~300 권장
#   STOP_NOTIFY_TO=<이메일>       → 수신자 override (기본 recipient@example.com)
# ─────────────────────────────────────────────────────────────────────────────
set -uo pipefail

# ── 0) 비활성화 스위치 ────────────────────────────────────────────────────────
[ "${QJC_STOP_NOTIFY_DISABLED:-0}" = "1" ] && exit 0

# ── 설정값 ────────────────────────────────────────────────────────────────────
RECIPIENT="${STOP_NOTIFY_TO:-recipient@example.com}"
# gws 바이너리: PATH 우선, 폴백으로 npm-global 기본 경로 (공유 이식성)
GWS="$(command -v gws 2>/dev/null || true)"
[ -z "$GWS" ] && GWS="$HOME/.npm-global/bin/gws"
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"
# 로그: 프로젝트 .claude/hooks 가 있으면 거기, 없으면 임시 디렉토리
LOG_DIR="${PROJECT_DIR}/.claude/hooks"
[ -d "$LOG_DIR" ] || LOG_DIR="${TMPDIR:-/tmp}"
LOG="$LOG_DIR/teamclco-notify-on-stop.log"

# gws / jq / python3 가 PATH 에 없을 수 있으니 보강
export PATH="/opt/homebrew/bin:$HOME/.npm-global/bin:$PATH"
command -v jq      >/dev/null 2>&1 || { echo "$(date '+%F %T') jq 없음 — skip"      >>"$LOG"; exit 0; }
command -v python3 >/dev/null 2>&1 || { echo "$(date '+%F %T') python3 없음 — skip" >>"$LOG"; exit 0; }
[ -x "$GWS" ]                       || { echo "$(date '+%F %T') gws 실행 불가 — skip" >>"$LOG"; exit 0; }

# ── 1) stdin JSON 파싱 ────────────────────────────────────────────────────────
INPUT="$(cat)"
LAST_MSG="$(printf '%s' "$INPUT"  | jq -r '.last_assistant_message // empty')"
SESSION_ID="$(printf '%s' "$INPUT" | jq -r '.session_id // "unknown"')"
CWD="$(printf '%s' "$INPUT"        | jq -r '.cwd // empty')"

PROJECT_NAME="$(basename "${CWD:-$PROJECT_DIR}")"
NOW="$(date '+%Y-%m-%d %H:%M:%S')"
SESSION_SHORT="${SESSION_ID:0:8}"

# ── 2) 쿨다운 (기본 0 = 매 턴 발송) ───────────────────────────────────────────
COOLDOWN="${STOP_NOTIFY_COOLDOWN:-0}"
STAMP="${TMPDIR:-/tmp}/qjc-stop-notify-${SESSION_ID}.last"
if [ "$COOLDOWN" -gt 0 ] 2>/dev/null && [ -f "$STAMP" ]; then
  LAST_TS="$(cat "$STAMP" 2>/dev/null || echo 0)"
  if [ $(( $(date +%s) - LAST_TS )) -lt "$COOLDOWN" ]; then exit 0; fi
fi
date +%s >"$STAMP" 2>/dev/null || true

# ── 3) 제목·본문 구성 ─────────────────────────────────────────────────────────
# 제목용: 첫 줄 앞 50자 (개행 제거)
SUBJECT_SNIPPET="$(printf '%s' "${LAST_MSG:-응답 완료}" \
  | tr '\n' ' ' | sed 's/  */ /g' | cut -c1-50)"
SUBJECT="[팀클코] Claude 응답 완료 — ${SUBJECT_SNIPPET}"

# 본문용: 앞 1000자 HTML escape (개행 보존 → <br>)
SUMMARY_HTML="$(printf '%s' "${LAST_MSG:-(응답 텍스트가 비어 있습니다)}" \
  | head -c 1000 \
  | python3 -c 'import sys,html; print(html.escape(sys.stdin.read()).replace("\n","<br>"))')"

# 검정 프리미엄 미니 카드 (email-design.md 색 토큰 — fragment 만, html/body wrapper 불필요)
BODY="$(cat <<HTML
<div style="background:#0A0A0A;padding:24px 12px;font-family:-apple-system,'Apple SD Gothic Neo','Noto Sans KR','맑은 고딕',sans-serif;">
  <div style="max-width:560px;margin:0 auto;background:#141414;border:1px solid #2A2A2A;border-radius:12px;overflow:hidden;">
    <div style="padding:20px 28px;background:#0A0A0A;border-bottom:1px solid #2A2A2A;">
      <span style="color:#F2F2F2;font-size:20px;font-weight:700;letter-spacing:2px;">QJC</span>
      <span style="color:#9A9A9A;font-size:12px;margin-left:10px;">팀클코 · Claude Code</span>
      <div style="margin-top:9px;height:2px;width:38px;background:#2563EB;font-size:0;line-height:0;">&nbsp;</div>
    </div>
    <div style="padding:24px 28px;color:#F2F2F2;font-size:15px;line-height:1.7;">
      <p style="margin:0 0 16px;color:#9A9A9A;font-size:13px;">✅ Claude가 응답을 마쳤습니다 · ${NOW}</p>
      <div style="background:#1C1C1C;border-left:3px solid #2563EB;border-radius:6px;padding:16px 20px;color:#E0E0E0;font-size:14px;line-height:1.65;">${SUMMARY_HTML}</div>
    </div>
    <div style="padding:16px 28px 22px;background:#0A0A0A;border-top:1px solid #2A2A2A;color:#6A6A6A;font-size:11px;line-height:1.6;">
      프로젝트 <span style="color:#9A9A9A;">${PROJECT_NAME}</span> · 세션 <span style="color:#9A9A9A;">${SESSION_SHORT}</span><br>
      이 알림은 Claude Code의 Stop 훅에서 자동 발송되었습니다.
    </div>
  </div>
</div>
HTML
)"

# ── 4) 백그라운드 detach 발송 (응답 종료 지연 0 · 항상 exit 0) ─────────────────
nohup "$GWS" gmail +send \
  --to "$RECIPIENT" \
  --subject "$SUBJECT" \
  --body "$BODY" \
  --html \
  >>"$LOG" 2>&1 &

echo "$(date '+%F %T') sent→${RECIPIENT} session=${SESSION_SHORT}" >>"$LOG"
exit 0
