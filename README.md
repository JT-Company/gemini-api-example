# Gemini API Practice

Gemini Python SDK(`google-genai`) 사용법을 작은 예제로 정리한 저장소입니다. 기본 텍스트 생성부터 채팅, JSON 출력, 구조화 출력, 도구 호출, ReAct 스타일 에이전트 루프까지 단계별로 확인할 수 있습니다.

## 빠른 시작

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

`.env`에 Gemini API 키를 설정합니다.

```env
GEMINI_API_KEY=your_api_key_here
```

예제를 실행합니다.

```bash
python examples/01_completion.py
```

## 환경 변수

| 이름 | 필수 | 설명 |
|---|---:|---|
| `GEMINI_API_KEY` | 예 | Gemini API 호출에 사용할 API 키 |
| `GEMINI_MODEL` | 아니오 | 사용할 모델 ID. 기본값은 `gemini-3.5-flash` |

모델을 바꿔 실행하려면 다음처럼 지정합니다.

```bash
GEMINI_MODEL=gemini-3.5-flash python examples/01_completion.py
```

## 예제

| 파일 | 내용 |
|---|---|
| `examples/01_completion.py` | 단일 프롬프트 기반 텍스트 생성 |
| `examples/02_chat.py` | 멀티턴 채팅 |
| `examples/03_json_completion.py` | JSON 문자열 생성 및 파싱 |
| `examples/04_structured_output.py` | `TypedDict` 스키마 기반 구조화 출력 |
| `examples/05_tool_call.py` | Gemini Function Calling |
| `examples/06_react_agent.py` | ReAct 형식의 수동 도구 실행 루프 |

전체 예제 실행 방법은 `examples/README.md`에서도 확인할 수 있습니다.

## 구조

```text
.
├── docs/
│   └── gemini.md
├── examples/
│   ├── common.py
│   └── 01_completion.py ... 06_react_agent.py
├── .env.example
└── requirements.txt
```

`docs/gemini.md`에는 Gemini Generate Content API와 Python SDK 사용법을 더 자세히 정리해두었습니다.
