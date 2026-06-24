# 이메일 발송 — 검정 프리미엄 디자인 규칙 (팀클코 프로젝트 스코프)

> 비유: 고급 브랜드의 명함은 검정 바탕에 금/은박 한 줄로 격을 만든다. 외부 이메일도 검정 레터헤드 + 절제된 액센트 한 줄로 "QJC답게" 보이게 한다.
>
> 본 규칙은 **팀클코 프로젝트 전용 정본**이다. 이메일의 공통 절차(gws CLI·검색·MIME 인코딩·발송 미리보기·서명)는 글로벌 `~/qjc-office/dotclaude/rules/email.md` §1~§7을 그대로 따르고, **외부 발송 HTML의 디자인만 본 파일의 "검정 프리미엄"을 기본**으로 한다. (사용자 지시 2026-06-24)

## 1. 적용 기준

| 발송 유형 | 본문 형식 | 기본 디자인 |
|----------|---------|-----------|
| B2B 영업 / 제안 / 견적 / 미팅 후속 / 뉴스레터 | HTML (multipart/alternative) | **검정 프리미엄(§5)** |
| 격식 응대 / 관공서 | HTML | 검정 프리미엄 또는 라이트(수신자 보수성 고려) |
| CS 단순 안내 | text/plain 또는 HTML | 라이트 |
| 내부 (`@quantumjumpclub.com` 전원) | text/plain | — (디자인 불요) |

- 수신자가 다크 가독성을 거부하거나 명시 요청 시 라이트 테마(글로벌 email.md §8.3) 폴백.

## 2. 헤더 작성 규칙 (필수 요소)

1. 상단 **검정 밴드**(`#0A0A0A`) + **QJC 화이트 로고** `https://qjc.app/logo-white.png` (width 120~140px, `height:auto`). 로고 미사용 시 워드마크 `QJC`(letter-spacing 2px, 흰색 22px bold) + 부제 `퀀텀점프클럽`.
2. 로고 아래 **액센트 헤어라인**(width 40px · height 2px · `#2563EB`) 1줄 — 브랜드 시그니처.
3. 헤더는 본문 카드와 `border-bottom:1px solid #2A2A2A`로 구분.

## 3. 푸터 작성 규칙 (필수 요소)

1. 본문과 `border-top:1px solid #2A2A2A` 구분 + 검정 밴드(`#0A0A0A`).
2. **서명 4요소**: 대표명·직함 / 회사명 / 전화·이메일 / 웹. 이름은 오프화이트(`#F2F2F2`), 나머지는 그레이(`#9A9A9A`), 링크는 `#5B8DEF`.
3. 마케팅 발송 한정: 푸터 최하단에 회색 소형(11px) 수신거부 링크.
4. **헤더 또는 푸터 누락 금지** — 둘 중 하나라도 없으면 발송 보류.

## 4. 색상 토큰

```
--bg-page:    #0A0A0A   페이지 배경 (딥 블랙)
--bg-card:    #141414   본문 카드 (차콜)
--bg-elev:    #1C1C1C   강조 박스 (elevated)
--text-main:  #F2F2F2   본문 (오프화이트)
--text-sub:   #9A9A9A   보조 텍스트
--accent:     #2563EB   CTA / 버튼 (QJC 브랜드 블루, 단일 액센트만)
--link:       #5B8DEF   다크 배경용 밝은 블루 (본문/푸터 링크)
--hairline:   #2A2A2A   구분선 / 테두리
```

- **단일 액센트 원칙**: 본문은 무채(오프화이트/그레이), 색은 CTA·링크·헤어라인 1곳에만. **purple/indigo 그라디언트 금지**. 골드(#C9A227) 톤을 원하면 `--accent`/`--link`만 교체.
- **다크모드 강제변환 방어**: 모든 배경/텍스트를 hex로 명시한다. 일부 클라이언트(Outlook·구버전)는 `color-scheme`/`prefers-color-scheme`를 무시하므로, 색 명시로 대비를 확보하는 것이 1차 방어. 흰 글씨가 흰 배경에 사라지는 색 역전이 0이어야 한다.

## 5. 완성형 HTML 골격 (SSOT — `{ }` 자리만 교체해 사용)

```html
<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark light">
</head>
<body style="margin:0;padding:0;background:#0A0A0A;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0A0A0A;">
 <tr><td align="center" style="padding:24px 12px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#141414;border-radius:12px;overflow:hidden;border:1px solid #2A2A2A;">

   <!-- ① 헤더 -->
   <tr><td style="padding:28px 32px 20px;background:#0A0A0A;border-bottom:1px solid #2A2A2A;">
     <img src="https://qjc.app/logo-white.png" width="132" alt="QJC 퀀텀점프클럽" style="display:block;border:0;height:auto;">
     <div style="margin-top:8px;height:2px;width:40px;background:#2563EB;font-size:0;line-height:0;">&nbsp;</div>
   </td></tr>

   <!-- ② 본문 -->
   <tr><td style="padding:32px;font-family:-apple-system,'Apple SD Gothic Neo','Noto Sans KR','맑은 고딕',sans-serif;color:#F2F2F2;font-size:16px;line-height:1.7;">
     <p style="margin:0 0 16px;">안녕하세요,</p>
     <p style="margin:0 0 16px;">{결론 먼저 — 핵심 메시지}</p>

     <!-- 강조 박스 (다음 단계 / 핵심 안내) -->
     <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:24px 0;background:#1C1C1C;border-left:3px solid #2563EB;border-radius:6px;">
       <tr><td style="padding:16px 20px;color:#E0E0E0;font-size:15px;line-height:1.6;">{핵심 안내 / 일정 / 다음 단계}</td></tr>
     </table>

     <!-- CTA 1개 (있을 시) -->
     <table role="presentation" cellpadding="0" cellspacing="0" style="margin:8px 0 4px;">
       <tr><td style="background:#2563EB;border-radius:6px;">
         <a href="{URL}" style="display:inline-block;padding:13px 28px;color:#FFFFFF;font-family:-apple-system,'Apple SD Gothic Neo',sans-serif;font-size:15px;font-weight:600;text-decoration:none;">{CTA 텍스트}</a>
       </td></tr>
     </table>
   </td></tr>

   <!-- ③ 푸터 (서명) -->
   <tr><td style="padding:24px 32px 28px;background:#0A0A0A;border-top:1px solid #2A2A2A;font-family:-apple-system,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;">
     <p style="margin:0 0 4px;color:#F2F2F2;font-size:14px;font-weight:600;">정상록 <span style="color:#9A9A9A;font-weight:400;">| 대표</span></p>
     <p style="margin:0 0 10px;color:#9A9A9A;font-size:13px;line-height:1.6;">퀀텀점프클럽 (QJC)</p>
     <p style="margin:0;color:#9A9A9A;font-size:13px;line-height:1.7;">
       010-0000-0000 &middot;
       <a href="mailto:you@example.com" style="color:#5B8DEF;text-decoration:none;">you@example.com</a><br>
       <a href="https://qjc.app" style="color:#5B8DEF;text-decoration:none;">https://qjc.app</a>
     </p>
   </td></tr>

  </table>
 </td></tr>
</table>
</body></html>
```

## 6. 발송 전 체크리스트

발송 직전 (하나라도 ✗이면 보류, 보강 후 재미리보기):

1. ☐ multipart/alternative로 **plain text part 동봉**했는가? (다크 HTML 미열림 시 서명 포함 ASCII 폴백)
2. ☐ 모든 스타일이 **인라인**인가? (`<style>` 블록 0개 — Gmail/Outlook이 strip)
3. ☐ **헤더(로고 밴드)와 푸터(서명/연락처)를 둘 다** 포함했는가?
4. ☐ 다크 배경에 **모든 텍스트 hex 명시 + 대비 충분**한가? (색 역전 0)
5. ☐ 컨테이너가 **fluid**(`width:100%` + `max-width:600px`)인가? `width="600"` 하드픽스 금지.
6. ☐ CTA 버튼은 **1개**인가? (2개 이상 = 클릭 분산)
7. ☐ 본인 테스트 발송 1회로 Gmail/Apple Mail 다크 렌더링을 확인했는가?

> 발송 절차(미리보기 승인·`email.mime` 빌드·`gws gmail send` 명령·Rate Limit)는 글로벌 `email.md` §3 + §8.5를 그대로 따른다. 본 파일은 디자인(검정 프리미엄)만 정의한다.
