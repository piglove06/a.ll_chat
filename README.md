# a.ll_chat(모두의AI - 에이닷)

A.ll(a.ll_chat) 웹 채팅 요청을 터미널에서 호출해 질문하고 답변을 받는 **비공식 개인 실험**입니다. 공식 도구가 아니며 약관에 어긋날 수 있으니 개인 실험용으로만 사용하세요.

## 자세한 사용방법은 manual_short.docx에 작성하였습니다.

## 준비
- Python 3, `pip install requests`

## 사용 방법
1. 크롬에서 all.adot.ai 접속 → `F12` → Network 탭 → 아무 질문 입력
2. `events?agent_id=b2c_core_agent` 우클릭 → Copy → **Copy as cURL (cmd)**
3. 붙여넣은 내용을 `curl.txt`로 저장 (형식은 `curl_example.txt` 참고)
4. 실행

```powershell
python extract.py            # curl.txt에서 config.json 생성
python adot.py "안녕?"        # 질문하고 답변 받기
```

파이썬 코드에서는 `from adot import ask`로 `ask("질문")`을 호출할 수 있습니다.

## 오류가 날 때
- `config.json이 없습니다` → `python extract.py` 먼저 실행
- `응답 오류` → 2~4번을 다시 해서 쿠키 갱신

## 주의
`curl.txt`, `config.json`에는 로그인 쿠키가 들어 있으니 **공유하거나 올리지 마세요.** 자세한 화면은 `manual_short.docx`를 참고하세요.
