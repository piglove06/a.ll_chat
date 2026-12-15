"""에이닷에 질문하고 답변 받기 (파일 하나)

직접 실행:   python adot.py
            python adot.py "안녕?"
다른 코드:   from adot import ask
            answer = ask("안녕?")
"""
import json
import sys
import time
import uuid
from pathlib import Path

import requests

CONFIG_FILE = Path(__file__).resolve().parent / "config.json"


def _load_config() -> dict:
    """extract.py가 만든 config.json 읽기"""
    try:
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8-sig"))
        return {"cookie": config["cookie"], "conversation_id": config["conversation_id"]}
    except FileNotFoundError:
        raise RuntimeError("config.json이 없습니다. curl.txt를 만든 뒤 python extract.py를 실행하세요.")
    except (ValueError, KeyError):
        raise RuntimeError("config.json 형식이 잘못됐습니다. python extract.py를 다시 실행하세요.")

URL = "https://all.adot.ai/api/v1/events"
AGENT_ID = "b2c_core_agent"


def ask(question: str) -> str:
    """질문을 보내고 답변 문자열을 돌려줌. 실패하면 RuntimeError."""
    config = _load_config()
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
        "Origin": "https://all.adot.ai",
        "Referer": f"https://all.adot.ai/modu/chat/{config['conversation_id']}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36",
        "Cookie": config["cookie"],
    }
    payload = {
        # 요청마다 새 ID (시간 + 난수, 32자리)
        "dialog_id": format(int(time.time() * 1000), "012x") + "7" + uuid.uuid4().hex[13:],
        "metadata": {"conversation_id": config["conversation_id"], "agent_id": AGENT_ID},
        "context": {"client": {"channel": "web"}, "member": {"is_guest": True}},
        "message": {"role": "user", "content": [{"type": "text", "text": question}]},
    }

    with requests.post(URL, params={"agent_id": AGENT_ID}, headers=headers,
                       json=payload, stream=True, timeout=120) as response:
        if response.status_code != 200:
            raise RuntimeError(f"응답 오류 {response.status_code} (쿠키 만료 여부 확인)")

        response.encoding = "utf-8"
        for line in response.iter_lines(decode_unicode=True):
            if not line or not line.startswith("data:"):
                continue
            try:
                data = json.loads(line[5:].strip())
            except json.JSONDecodeError:
                continue
            answer = _extract(data)
            if answer:
                return answer

    raise RuntimeError("답변을 찾지 못했습니다.")


def _extract(data: dict) -> str:
    """마지막 질문 뒤에 나온 답변만 추출"""
    messages = data.get("history", {}).get("messages", [])
    users = [i for i, m in enumerate(messages) if m.get("role") == "user"]
    if users:
        messages = messages[users[-1] + 1:]

    answer = ""
    for message in messages:
        if message.get("role") != "assistant":
            continue
        for content in message.get("content", []):
            if content.get("type") != "json":
                continue
            body = content.get("json", {})
            if body.get("action") == "core.llm_message.v1":
                answer = body.get("payload", {}).get("message", {}).get("content", "")
    return answer


def _print_answer(question: str) -> None:
    try:
        print("\n답변:", ask(question))
    except (RuntimeError, requests.RequestException) as e:
        print("오류:", e)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        _print_answer(" ".join(sys.argv[1:]))
    else:
        while True:
            q = input("\n질문 (종료: 엔터): ").strip()
            if not q:
                break
            _print_answer(q)
