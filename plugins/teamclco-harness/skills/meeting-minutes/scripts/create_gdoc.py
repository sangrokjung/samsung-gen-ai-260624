#!/usr/bin/env python3
"""Google Docs 회의록 생성 — gws docs 출력의 오염을 방어하는 안전 파서 내장.

비유: 택배 송장을 받아 적을 때, 송장 앞에 붙은 광고 전단(keyring 헤더)과
번진 잉크(제어문자)를 먼저 걷어내야 운송장 번호(documentId)를 정확히 읽는다.

배경(에이전트 학습 교훈 결정론화):
  `gws docs documents create --json '{"title":"..."}'`의 stdout은 그대로
  json.loads 하면 깨진다. 두 오염원이 있다.
    1) 맨 앞에 'Using keyring backend: keyring' 같은 비-JSON 헤더가 stdout에 섞임
       → 첫 '{' offset부터 잘라 파싱.
    2) 생성된 문서 body content에 raw 제어문자 포함 → json.loads(strict=False).
  한 줄 inline 파이프는 이 둘 때문에 조용히 빈 출력/예외로 실패하고,
  DOC_ID가 빈 값이 되어 같은 제목의 빈 문서가 중복 생성될 수 있다
  (실패한 create 호출도 서버에는 문서를 만든다).

사용:
  python3 create_gdoc.py --title "[회의록] 2026-06-24 QJC주간운영회의" \
      --markdown-file /path/to/minutes.md
  → stdout(JSON): {"documentId": "...", "url": "https://docs.google.com/document/d/.../edit"}
"""
import argparse
import json
import subprocess
import sys


def safe_parse_gws_json(raw: str) -> dict:
    """gws stdout 오염(헤더 줄 + 제어문자)을 방어해 JSON 추출."""
    brace = raw.find("{")
    if brace == -1:
        raise ValueError(f"응답에 JSON 시작 '{{'가 없음. raw 앞부분: {raw[:200]!r}")
    return json.loads(raw[brace:], strict=False)


def run(cmd: list[str]) -> str:
    """gws 호출. stderr는 분리(헤더 오염이 stdout으로 새도 본 함수는 stdout만 반환)."""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        raise SystemExit(f"명령 실패(rc={proc.returncode}): {' '.join(cmd)}")
    return proc.stdout


def main() -> None:
    ap = argparse.ArgumentParser(description="Google Docs 회의록 생성(안전 파싱)")
    ap.add_argument("--title", required=True, help="문서 제목")
    ap.add_argument("--markdown-file", required=True, help="본문으로 쓸 마크다운 파일 경로")
    args = ap.parse_args()

    with open(args.markdown_file, encoding="utf-8") as f:
        body = f.read()

    # 1) 문서 생성 → 안전 파싱으로 documentId 추출
    raw = run(["gws", "docs", "documents", "create", "--json", json.dumps({"title": args.title})])
    data = safe_parse_gws_json(raw)
    doc_id = data.get("documentId", "")
    if not doc_id:
        # 빈 값이면 본문 쓰기 전 중단 — 중복 빈 문서 양산 방지
        raise SystemExit(f"중단: documentId 빈 값. 중복 빈 문서 생성 여부 점검 필요. raw: {raw[:200]!r}")

    # 2) 본문 주입
    run(["gws", "docs", "+write", "--document", doc_id, "--text", body])

    url = f"https://docs.google.com/document/d/{doc_id}/edit"
    print(json.dumps({"documentId": doc_id, "url": url}, ensure_ascii=False))


if __name__ == "__main__":
    main()
