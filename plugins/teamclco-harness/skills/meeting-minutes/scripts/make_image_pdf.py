#!/usr/bin/env python3
"""텍스트 PDF → 이미지 PDF 변환 (폰트 임베드 0 → 모든 뷰어에서 동일 표시).

비유: 글자(폰트)를 그대로 보내면 받는 컴퓨터에 그 폰트가 없을 때 다른 글씨로
바뀐다. 아예 '사진'으로 찍어 보내면(래스터화) 어느 뷰어에서 열어도 똑같이 보인다.

배경: weasyprint/LibreOffice가 한글 폰트를 CFF CID 서브셋으로 임베드하면
일부 뷰어(Apple PDFKit/Preview)가 %·$·→ 같은 라틴 기호 글리프를 렌더 못 하는
사례가 있다(html-to-pdf-fonts 교훈). 이미지 PDF는 폰트가 0개라 그 위험이 원천 차단된다.
정확한 한글 타이포가 모든 수신 환경에서 동일해야 할 때(외부 발송 등) 사용한다.

사용:
  python3 make_image_pdf.py --pdf /path/to/minutes.pdf
  → 같은 폴더에 minutes-final.pdf 생성 (200dpi 래스터)
  실패 시(pdftoppm/PIL 부재 등) rc=0으로 종료하고 텍스트 PDF를 유지하라는 메시지 출력.
"""
import argparse
import glob
import os
import subprocess
import sys


def main() -> None:
    ap = argparse.ArgumentParser(description="텍스트 PDF를 이미지 PDF로 (폰트 0)")
    ap.add_argument("--pdf", required=True, help="원본 텍스트 PDF 경로")
    ap.add_argument("--dpi", type=int, default=200, help="래스터 해상도(기본 200)")
    ap.add_argument("--out", default=None, help="출력 경로(기본: <원본>-final.pdf)")
    args = ap.parse_args()

    src = args.pdf
    if not os.path.isfile(src):
        print(f"중단: PDF 없음 — {src}", file=sys.stderr)
        raise SystemExit(1)

    base, _ = os.path.splitext(src)
    out_pdf = args.out or f"{base}-final.pdf"
    out_dir = os.path.dirname(os.path.abspath(src)) or "."
    prefix = os.path.join(out_dir, "._imgpdf_page")

    # 1) 페이지별 PNG 래스터
    try:
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(args.dpi), src, prefix],
            check=True, capture_output=True, text=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"pdftoppm 실패 — 텍스트 PDF 유지: {e}")
        raise SystemExit(0)

    pages = sorted(glob.glob(prefix + "*.png"))
    if not pages:
        print("래스터된 페이지 없음 — 텍스트 PDF 유지")
        raise SystemExit(0)

    # 2) PIL로 합본
    try:
        from PIL import Image
    except ImportError:
        for p in pages:
            os.remove(p)
        print("PIL 미설치 — 텍스트 PDF 유지 (pip install Pillow)")
        raise SystemExit(0)

    imgs = [Image.open(p).convert("RGB") for p in pages]
    imgs[0].save(out_pdf, save_all=True, append_images=imgs[1:], resolution=float(args.dpi))

    # 3) 임시 PNG 정리
    for p in pages:
        os.remove(p)

    print(f"이미지 PDF 생성: {out_pdf} (폰트 0 — 모든 뷰어 동일)")


if __name__ == "__main__":
    main()
