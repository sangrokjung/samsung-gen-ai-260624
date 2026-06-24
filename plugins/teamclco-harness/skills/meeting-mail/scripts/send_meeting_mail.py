#!/usr/bin/env python3
"""회의록 이메일 발송 — PDF 첨부 + 검정 프리미엄 HTML/plain multipart 빌드.

비유: 완성된 회의록을 고급 레터헤드 봉투에 담아 보내는 비서. 단, 봉투를 봉하기 전엔
반드시 '미리보기'만 만들고(기본 dry-run), 사람이 "보내"라고 해야 우체통에 넣는다(--send).

안전장치:
  - **기본은 dry-run**. --send 플래그가 있을 때만 실제 발송한다. 실수로 호출해도 발송 안 됨.
  - 발송 경로는 `gws gmail users messages send`. `drafts send`는 bash-pre-guard hook이 차단하므로 쓰지 않는다.
  - 제목은 RFC 2047(=?utf-8?b?...?=)로 인코딩해 한글 깨짐을 막는다.
  - 외부 발송 무인 금지(work-agreements §3 + signature-stamping.md)는 SKILL.md의 승인 게이트가 책임진다.
    이 스크립트는 그 게이트를 통과한 뒤 호출되는 도구다.

사용:
  # 1) 미리보기/검증 (기본 — 발송 안 함)
  python3 send_meeting_mail.py --to recipient@example.com --subject "[회의록] 2026-06-24 ..." \
      --html /tmp/email.html --txt /tmp/email.txt --pdf "$OUTDIR/minutes-final.pdf"
  # 2) 실제 발송 (사용자 승인 후에만)
  python3 send_meeting_mail.py ... --send
"""
import argparse
import base64
import json
import os
import subprocess
import sys
from email.header import Header
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

FROM_ADDR = "you@example.com"
MAX_ATTACH = 25 * 1024 * 1024  # 25MB


def build_payload(to: str, subject: str, html_path: str, txt_path: str, pdf_path: str, pdf_name: str) -> str:
    mixed = MIMEMultipart("mixed")
    mixed["To"] = to
    mixed["From"] = FROM_ADDR
    mixed["Subject"] = str(Header(subject, "utf-8"))  # RFC 2047 한글 인코딩

    alt = MIMEMultipart("alternative")
    with open(txt_path, encoding="utf-8") as f:
        alt.attach(MIMEText(f.read(), "plain", "utf-8"))
    with open(html_path, encoding="utf-8") as f:
        alt.attach(MIMEText(f.read(), "html", "utf-8"))
    mixed.attach(alt)

    with open(pdf_path, "rb") as f:
        att = MIMEApplication(f.read(), "pdf")
        att["Content-Disposition"] = f'attachment; filename="{pdf_name}"'
        mixed.attach(att)

    return json.dumps({"raw": base64.urlsafe_b64encode(mixed.as_bytes()).decode("ascii")})


def main() -> None:
    ap = argparse.ArgumentParser(description="회의록 이메일 발송(기본 dry-run)")
    ap.add_argument("--to", default="recipient@example.com", help="수신자(기본 recipient@example.com)")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--html", required=True, help="검정 프리미엄 HTML 본문 파일")
    ap.add_argument("--txt", required=True, help="plain 폴백 본문 파일")
    ap.add_argument("--pdf", required=True, help="첨부 PDF 경로")
    ap.add_argument("--pdf-name", default=None, help="첨부 파일명(기본: PDF basename)")
    ap.add_argument("--send", action="store_true", help="실제 발송(없으면 dry-run)")
    args = ap.parse_args()

    # 첨부 유효성
    if not os.path.isfile(args.pdf):
        raise SystemExit(f"중단: PDF 없음 — {args.pdf}")
    size = os.path.getsize(args.pdf)
    if size == 0:
        raise SystemExit("중단: PDF 0바이트")
    if size > MAX_ATTACH:
        print(f"경고: {size // 1024} KB — 25MB 초과, Drive 링크 권장", file=sys.stderr)

    pdf_name = args.pdf_name or os.path.basename(args.pdf)
    payload = build_payload(args.to, args.subject, args.html, args.txt, args.pdf, pdf_name)

    base = ["gws", "gmail", "users", "messages", "send", "--params", '{"userId":"me"}', "--json", payload]

    if not args.send:
        # dry-run: 발송하지 않고 검증만
        proc = subprocess.run(base + ["--dry-run"], capture_output=True, text=True)
        print(f"[dry-run] 수신자={args.to} 제목={args.subject!r} 첨부={pdf_name}({size // 1024}KB)")
        print(proc.stdout or proc.stderr)
        print("실제 발송하려면 사용자 승인 후 --send 를 붙여 다시 실행하세요.")
        return

    # 실제 발송 (승인 후)
    proc = subprocess.run(base, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        raise SystemExit(f"발송 실패(rc={proc.returncode})")
    out = proc.stdout
    print(out)
    # messageId 추출 시도(Sent 재검증용)
    try:
        brace = out.find("{")
        mid = json.loads(out[brace:], strict=False).get("id", "")
        if mid:
            print(f"messageId: {mid}")
    except Exception:
        pass


if __name__ == "__main__":
    main()
