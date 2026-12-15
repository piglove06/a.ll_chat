"""cURL 복사 텍스트에서 쿠키와 대화 ID를 뽑아 config.json 만들기

1. F12 > Network > events?agent_id=... 우클릭 > Copy > Copy as cURL (cmd 또는 bash)
2. 메모장에 붙여넣고 이 폴더에 curl.txt로 저장
3. python extract.py
"""
import json
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def parse(text: str):
    """(쿠키, 대화 ID) 반환"""
    if '^"' in text:  # cmd 형식: ^ 이스케이프를 먼저 풀기
        text = re.sub(r"\^(.)", r"\1", text, flags=re.S)

    cookie = None
    # -b "..." 또는 -H "cookie: ..." (cmd)
    m = re.search(r'(?:\s-b|\s--cookie|\s-H(?=\s+"[Cc]ookie:))\s+"((?:\\.|[^"\\])*)"', text)
    if m:
        cookie = re.sub(r"\\(.)", r"\1", m.group(1))
    else:
        # -b '...' 또는 -H 'cookie: ...' (bash)
        m = re.search(r"(?:\s-b|\s--cookie|\s-H(?=\s+\$?'[Cc]ookie:))\s+(\$?)'((?:\\.|[^'])*)'", text)
        if m:
            cookie = m.group(2)
            if m.group(1):  # $'...' 형식
                cookie = re.sub(r"\\u([0-9a-fA-F]{4})", lambda x: chr(int(x.group(1), 16)), cookie)
                cookie = re.sub(r"\\(.)", r"\1", cookie)
    if cookie:
        cookie = re.sub(r"^cookie:\s*", "", cookie, flags=re.I).strip()

    c = re.search(r'(?:/chat/|conversation_id[\\":\s]+)([0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})', text)
    return cookie, c.group(1) if c else None


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else FOLDER / "curl.txt"
    target = FOLDER / "config.json"
    if not source.exists():
        sys.exit(f"파일이 없습니다: {source}")

    cookie, conversation_id = parse(source.read_text(encoding="utf-8-sig", errors="replace"))
    if not cookie:
        sys.exit("쿠키를 찾지 못했습니다. curl_example.txt와 형식을 비교하세요.")
    if not conversation_id:
        sys.exit("대화 ID를 찾지 못했습니다. curl_example.txt와 형식을 비교하세요.")
    if "EXAMPLE" in cookie or set(conversation_id) <= {"0", "-"}:
        sys.exit("예시 값입니다. 본인 브라우저에서 복사한 내용을 curl.txt에 저장하세요.")
    if "SESSION=" not in cookie:
        sys.exit("쿠키에 SESSION이 없습니다. events 요청을 복사했는지 확인하세요.")

    target.write_text(
        json.dumps({"cookie": cookie, "conversation_id": conversation_id}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("config.json 생성 완료")
    print("대화 ID:", conversation_id)
    print(f"쿠키: {len(cookie)}자")


if __name__ == "__main__":
    main()
