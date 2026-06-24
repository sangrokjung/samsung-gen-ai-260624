# teamclco-harness

> 팀클코(QJC) 작업 공간에서 쓰던 Claude Code 하네스를 한 플러그인으로 묶었습니다. Claude Code 질문에 최신 공식 문서로 답하는 전문가 에이전트 + 회의록을 만들고 검정 프리미엄 메일로 보내는 스킬 2종 + 응답 완료를 이메일로 알리는 훅이 들어 있습니다.

## 담긴 것

| 종류 | 이름 | 하는 일 | 트리거(예) |
|------|------|---------|-----------|
| Agent | `claude-code-expert` | Claude Code / Agent SDK / Claude API 질문에 **docs.claude.com을 직접 fetch·교차검증**해 출처와 함께 답함 (기억 의존 추측 금지) | "클로드코드", "훅", "서브에이전트", "MCP 설정", "Agent SDK", "Claude API" |
| Skill | `meeting-minutes` | 녹음/노트 → 회의록 **마크다운 + PDF(Pretendard) + Google Docs** 3산출물, `meetings/<YYYYMMDD_제목>/`에 저장 | "회의록 만들어", "미팅 정리", "녹음 분석", .m4a/.wav/.mp3 경로 |
| Skill | `meeting-mail` | 회의록을 **검정 프리미엄 HTML 레터헤드**로 포장해 메일 발송 (미리보기 → 명시 승인 게이트 필수) | "회의록 보내", "회의록 발송", "외부 공유" |
| Hook | `notify-on-stop.sh` (Stop) | Claude가 응답을 마칠 때마다 요약을 이메일로 알림 (검정 카드) | 자동 (설치 시 활성) |

`rules/email-design.md`는 검정 프리미엄 메일 디자인 규칙입니다. 플러그인은 **rules를 자동 로드하지 않으므로** 자료로 동봉만 했습니다 — 적용하려면 아래 "이메일 디자인 규칙 적용" 참고.

## 설치

```bash
# 1) 마켓플레이스 추가 (이 레포)
/plugin marketplace add sangrokjung/samsung-gen-ai-260624
#   또는 로컬: /plugin marketplace add /경로/samsung-gen-ai-260624

# 2) 플러그인 설치
/plugin install teamclco-harness@samsung-gen-ai-260624
```

로컬에서 설치 없이 테스트:

```bash
claude --plugin-dir /경로/samsung-gen-ai-260624/plugins/teamclco-harness
```

## 전제조건 (중요)

이 하네스는 외부 도구·인증에 의존합니다. 없으면 해당 기능만 조용히 skip 됩니다.

1. **gws CLI** (Google Workspace) — 회의록 Google Docs 생성, Gmail 발송, Stop 훅 알림에 필요.
   - `gws`가 PATH에 있어야 함 (없으면 `~/.npm-global/bin/gws` 폴백). Gmail/Docs 인증 완료 필요.
2. **MCP 서버 `jina-reader` / `fetch` / `exa`** — `claude-code-expert`가 공식 문서를 fetch하는 데 사용.
   - 이 플러그인은 MCP 서버를 **제공하지 않습니다**. 사용자 환경에 이미 설정돼 있어야 풀 성능. 없으면 에이전트는 `WebSearch`로 폴백합니다.
3. **Pretendard 폰트** — 회의록 PDF 한글 렌더에 권장 (없으면 시스템 한글 폰트로 폴백).
4. **python3 / jq** — 스크립트·훅 동작에 필요(macOS 기본 또는 brew).

## Stop 훅 — 알림 끄기 / 폭주 방지 (꼭 읽기)

`notify-on-stop.sh`는 **매 응답마다** 메일을 보냅니다. 공유 환경에서는 다음 환경변수로 조정하세요.

| 환경변수 | 효과 |
|----------|------|
| `QJC_STOP_NOTIFY_DISABLED=1` | 알림 완전 끔 |
| `STOP_NOTIFY_COOLDOWN=60` | 직전 발송 후 N초 내 재발동 skip (**공유 시 30~300 권장**) |
| `STOP_NOTIFY_TO=you@example.com` | 수신자 변경 (기본 `recipient@example.com`) |

설치 후 `chmod +x hooks/notify-on-stop.sh`가 필요할 수 있습니다(플러그인 캐시에서 실행 권한이 유지되지 않으면).

## 이메일 디자인 규칙 적용 (선택)

검정 프리미엄 메일 디자인(`rules/email-design.md`)을 본인 프로젝트에 적용하려면, 그 파일을 프로젝트 `.claude/rules/`로 복사한 뒤 프로젝트 `CLAUDE.md`에 import 한 줄을 추가하세요.

```markdown
@.claude/rules/email-design.md
```

## 주의

- `meeting-mail`은 외부 주소 발송 전 **반드시 미리보기 → 명시 승인** 게이트를 통과합니다 (자동 발송 안 함).
- 수신자 기본값(`recipient@example.com`)·발신 계정은 QJC 환경 기준입니다. 다른 조직은 위 환경변수/스킬 인자로 바꿔 쓰세요.
