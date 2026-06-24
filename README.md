# samsung-gen-ai-260624

> Claude Code **플러그인 마켓플레이스**입니다. 팀클코(QJC) 하네스를 다른 사람·다른 PC와 공유하기 위해 만들었습니다. 이 레포 하나가 곧 마켓플레이스이고, 안에 플러그인 1개(`teamclco-harness`)를 담고 있습니다.

## 구조

```
samsung-gen-ai-260624/                  ← 이 레포 = 마켓플레이스 루트
├── .claude-plugin/
│   └── marketplace.json                ← 마켓플레이스 카탈로그
├── plugins/
│   └── teamclco-harness/               ← 플러그인 1개
│       ├── .claude-plugin/plugin.json  ← 플러그인 매니페스트
│       ├── agents/claude-code-expert.md
│       ├── skills/
│       │   ├── meeting-minutes/        (SKILL.md + references + scripts)
│       │   └── meeting-mail/           (SKILL.md + scripts)
│       ├── hooks/
│       │   ├── hooks.json              ← Stop 훅 선언
│       │   └── notify-on-stop.sh
│       ├── rules/email-design.md       ← 자료 동봉 (자동 로드 X)
│       └── README.md                   ← 플러그인 상세 설명
└── README.md                           ← (이 파일)
```

## 사용법

```bash
# 1) 마켓플레이스 등록
/plugin marketplace add sangrokjung/samsung-gen-ai-260624     # GitHub에 올린 경우
/plugin marketplace add ./samsung-gen-ai-260624                  # 로컬 경로

# 2) 플러그인 설치
/plugin install teamclco-harness@samsung-gen-ai-260624

# 관리
/plugin marketplace list
/plugin marketplace update
```

설치 없이 바로 테스트:

```bash
claude --plugin-dir ./samsung-gen-ai-260624/plugins/teamclco-harness
```

## 담긴 플러그인

| 플러그인 | 내용 | 전제조건 |
|----------|------|----------|
| `teamclco-harness` | Claude Code 전문가 에이전트 + 회의록 생성/발송 스킬 + Stop 이메일 알림 훅 | gws CLI 인증 · MCP(jina-reader/fetch/exa) · python3/jq · Pretendard(권장) |

자세한 컴포넌트·전제조건·환경변수는 [`plugins/teamclco-harness/README.md`](plugins/teamclco-harness/README.md)를 보세요.

## GitHub로 공유하기

```bash
cd samsung-gen-ai-260624
git init && git add -A && git commit -m "feat: 팀클코 하네스 플러그인 마켓플레이스 초기화"
# qjc-office 등 org에 레포 생성 후 push → 팀원은 /plugin marketplace add sangrokjung/samsung-gen-ai-260624
```
