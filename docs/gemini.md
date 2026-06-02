# Gemini Generate Content API - Python 레퍼런스

> 기준 문서: https://ai.google.dev/api/generate-content?hl=ko  
> 업데이트 기준일: 2026-06-01  
> 범위: Python SDK(`google-genai`) 기준. Completion과 Chat을 중심으로, 구조화 출력과 도구 호출에 필요한 파라미터를 포함한다.

---

## 1. 설치와 클라이언트

패키지는 `pip install google-genai`로 설치하고, API 키는 `GEMINI_API_KEY` 환경 변수로 설정한다.

```python
from google import genai
from google.genai import types

client = genai.Client()
MODEL = "gemini-3.5-flash"
```

주요 Python 엔트리포인트:

| 용도 | 메서드 |
|---|---|
| 단일 completion | `client.models.generate_content(...)` |
| 스트리밍 completion | `client.models.generate_content_stream(...)` |
| 멀티턴 chat | `client.chats.create(...)`, `chat.send_message(...)` |
| 스트리밍 chat | `chat.send_message_stream(...)` |
| 큰 파일/미디어 업로드 | `client.files.upload(...)` |

이 문서는 Python SDK 호출만 다룬다.

---

## 2. GenerateContentRequest 구조

Python SDK에서는 `model`, `contents`, `config=types.GenerateContentConfig(...)`로 대부분의 요청을 표현한다.

| API 필드 | Python 위치 | 설명 |
|---|---|---|
| `model` | `model="gemini-3.5-flash"` | 필수. `models/{model}`에 해당하는 모델 ID |
| `contents[]` | `contents=...` | 필수. 단일 요청은 문자열/파트 목록, 멀티턴은 `Content` 목록 |
| `tools[]` | `config.tools` | 함수 호출 또는 코드 실행 도구 |
| `toolConfig` | `config.tool_config` | 함수 호출 모드, 허용 함수 등 도구 설정 |
| `safetySettings[]` | `config.safety_settings` | 안전 필터 설정. 카테고리별 중복 설정 금지 |
| `systemInstruction` | `config.system_instruction` | 시스템 지시. 공식 레퍼런스 기준 현재 텍스트만 지원 |
| `generationConfig` | `config` | 출력 형식, 토큰, 샘플링, thinking 등 생성 설정 |
| `cachedContent` | `config.cached_content` | `cachedContents/{cachedContent}` 형식의 캐시 컨텍스트 |
| `serviceTier` | `config.service_tier` | 요청 서비스 등급 |
| `store` | `config.store` | 요청 로깅 동작. 프로젝트 수준 설정보다 우선 |

`contents`의 기본 단위는 `types.Content(role=..., parts=[...])`이다. Chat 기록에는 보통 `role="user"`와 `role="model"`을 넣는다.

```python
history = [
    types.Content(role="user", parts=[types.Part(text="Hello")]),
    types.Content(role="model", parts=[types.Part(text="Great to meet you.")]),
]
```

---

## 3. Completion

### 기본 텍스트 생성

```python
response = client.models.generate_content(
    model=MODEL,
    contents="Write a concise release note for this change.",
)

print(response.text)
```

### 시스템 지시와 생성 설정

```python
response = client.models.generate_content(
    model=MODEL,
    contents="Summarize this incident report in 5 bullets.",
    config=types.GenerateContentConfig(
        system_instruction="You are a terse SRE assistant.",
        max_output_tokens=600,
        temperature=0.4,
        top_p=0.95,
        stop_sequences=["\n\nEND"],
    ),
)
```

### 스트리밍

```python
stream = client.models.generate_content_stream(
    model=MODEL,
    contents="Write a story about a magic backpack.",
)

for chunk in stream:
    print(chunk.text, end="")
```

### 이미지, 오디오, 비디오, PDF 입력

작은 이미지는 `PIL.Image` 객체를 바로 넣을 수 있고, 오디오/비디오/PDF처럼 큰 파일은 File API로 업로드한 뒤 `contents`에 함께 넣는다.

```python
import PIL.Image

image = PIL.Image.open("organ.jpg")

response = client.models.generate_content(
    model=MODEL,
    contents=["Tell me about this instrument.", image],
)
print(response.text)
```

```python
pdf = client.files.upload(file="report.pdf")

response = client.models.generate_content(
    model=MODEL,
    contents=["Summarize this document.", pdf],
)
print(response.text)
```

---

## 4. Chat

### 기본 멀티턴 대화

```python
chat = client.chats.create(
    model=MODEL,
    history=[
        types.Content(role="user", parts=[types.Part(text="Hello")]),
        types.Content(
            role="model",
            parts=[types.Part(text="Great to meet you. What would you like to know?")],
        ),
    ],
)

response = chat.send_message(message="I have 2 dogs in my house.")
print(response.text)

response = chat.send_message(message="How many paws are in my house?")
print(response.text)

history = chat.get_history()
```

### Chat 스트리밍

```python
stream = chat.send_message_stream(message="Explain the answer step by step.")

for chunk in stream:
    print(chunk.text, end="")
```

### Chat에도 같은 config 사용

`chats.create(..., config=types.GenerateContentConfig(...))`에 completion과 같은 설정을 넣을 수 있다. 도구 호출을 chat 세션 전체에 붙일 때도 이 위치를 사용한다.

```python
chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        system_instruction="Answer as a concise support engineer.",
        max_output_tokens=500,
    ),
)
```

---

## 5. GenerateContentConfig 파라미터

| Python 필드 | 설명 |
|---|---|
| `stop_sequences` | 지정 문자열을 만나면 생성 중지 |
| `response_mime_type` | 출력 MIME. JSON 모드는 `"application/json"` |
| `response_schema` | SDK 타입/스키마 기반 구조화 출력 |
| `response_json_schema` | JSON Schema 직접 지정 |
| `response_modalities` | 출력 모달리티. 예: 텍스트, 이미지, 오디오 |
| `candidate_count` | 후보 응답 수 |
| `max_output_tokens` | 최대 출력 토큰 |
| `temperature` | 샘플링 온도 |
| `top_p` | nucleus sampling |
| `top_k` | top-k sampling |
| `seed` | 재현성을 위한 seed. 완전 결정성 보장은 아님 |
| `presence_penalty` | 이미 나온 토픽/토큰의 재등장 억제 |
| `frequency_penalty` | 빈번한 토큰 반복 억제 |
| `response_logprobs` | 응답 토큰 로그 확률 반환 여부 |
| `logprobs` | 각 단계에서 반환할 상위 후보 로그 확률 수 |
| `enable_enhanced_civic_answers` | 시민 관련 답변 개선 옵션 |
| `speech_config` | 음성 출력/전사 설정 |
| `thinking_config` | thinking 출력/예산/수준 설정 |
| `image_config` | 이미지 출력 비율/크기 설정 |
| `media_resolution` | 입력 미디어 해상도 설정 |
| `response_format` | 모달리티별 출력 형식 설정 |
| `tools` | 함수 호출, 코드 실행 등 도구 |
| `tool_config` | 도구 사용 정책 |
| `safety_settings` | 안전 필터 |
| `system_instruction` | 시스템 지시 |
| `cached_content` | 캐시된 컨텍스트 |
| `service_tier` | 서비스 등급 |
| `store` | 요청 저장/로깅 동작 |

### ThinkingConfig

```python
response = client.models.generate_content(
    model=MODEL,
    contents="Solve this carefully: ...",
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            include_thoughts=False,
            thinking_budget=1024,
            thinking_level="LOW",  # MINIMAL, LOW, MEDIUM, HIGH
        )
    ),
)
```

`thinking_level`은 Gemini 3 이상 모델에 권장되는 열거형 설정이다. 이전 모델과 함께 사용하면 오류가 날 수 있다.

### ImageConfig

```python
config = types.GenerateContentConfig(
    response_modalities=["IMAGE"],
    image_config=types.ImageConfig(
        aspect_ratio="16:9",
        image_size="1K",
    ),
)
```

지원 비율은 `1:1`, `1:4`, `4:1`, `1:8`, `8:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`이다. 지원 크기는 `512`, `1K`, `2K`, `4K`이다.

### MediaResolution

```python
config = types.GenerateContentConfig(
    media_resolution="MEDIA_RESOLUTION_HIGH",
)
```

값은 `MEDIA_RESOLUTION_LOW`, `MEDIA_RESOLUTION_MEDIUM`, `MEDIA_RESOLUTION_HIGH`를 사용한다.

---

## 6. 구조화 출력

### TypedDict 기반 JSON 모드

```python
from typing_extensions import TypedDict
import json

class Recipe(TypedDict):
    recipe_name: str
    ingredients: list[str]

response = client.models.generate_content(
    model=MODEL,
    contents="List a few popular cookie recipes.",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=list[Recipe],
    ),
)

recipes = json.loads(response.text)
```

### Pydantic 스키마

```python
from pydantic import BaseModel, Field

class TicketSummary(BaseModel):
    severity: str = Field(description="One of low, medium, high, critical.")
    customer_impact: str
    action_items: list[str]

response = client.models.generate_content(
    model=MODEL,
    contents="Summarize this support ticket: ...",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=TicketSummary.model_json_schema(),
    ),
)

summary = TicketSummary.model_validate_json(response.text)
```

### 구조화 출력과 도구 조합

구조화 출력은 도구 호출과 함께 사용할 수 있다. 모델이 도구를 사용한 뒤 최종 답변을 지정한 JSON 스키마에 맞추도록 `response_mime_type`과 `response_schema`를 같이 둔다.

```python
def get_order_status(order_id: str) -> dict:
    """Return shipping status for an order id."""
    return {"order_id": order_id, "status": "in_transit", "eta": "2026-06-03"}

class OrderAnswer(TypedDict):
    order_id: str
    status: str
    eta: str
    customer_message: str

chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        tools=[get_order_status],
        response_mime_type="application/json",
        response_schema=OrderAnswer,
    ),
)

response = chat.send_message("Where is order A123?")
answer = json.loads(response.text)
```

---

## 7. Tool Call

공식 Generate Content 레퍼런스의 요청 필드 설명에서 도구는 모델이 외부 시스템과 상호작용하도록 하는 기능이며, `Function`과 `codeExecution`을 지원한다.

### Python 함수 자동 호출

Python SDK에서는 타입 힌트와 docstring이 있는 함수를 `tools`에 넣으면 함수 선언으로 사용된다.

```python
def add(a: float, b: float) -> float:
    """Return a + b."""
    return a + b

def multiply(a: float, b: float) -> float:
    """Return a * b."""
    return a * b

chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        tools=[add, multiply],
    ),
)

response = chat.send_message(
    message="I have 57 boxes, each has 44 items. How many items is that?"
)
print(response.text)
```

### FunctionCallingConfig

도구 사용 정책은 `tool_config.function_calling_config`로 제어한다.

| 필드 | 값 |
|---|---|
| `mode` | `"AUTO"`: 모델이 필요하면 호출, `"ANY"`: 함수 호출 강제, `"NONE"`: 함수 호출 금지 |
| `allowed_function_names` | 호출 가능한 함수 이름 제한 |

```python
chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        tools=[add, multiply],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode="ANY",
                allowed_function_names=["multiply"],
            )
        ),
    ),
)
```

### 수동 함수 선언

명시적 JSON Schema가 필요하면 `FunctionDeclaration`을 직접 만든다.

```python
get_weather = types.FunctionDeclaration(
    name="get_weather",
    description="Get current weather for a city.",
    parameters={
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "City name, e.g. Seoul",
            }
        },
        "required": ["city"],
    },
)

tool = types.Tool(function_declarations=[get_weather])

response = client.models.generate_content(
    model=MODEL,
    contents="What is the weather in Seoul?",
    config=types.GenerateContentConfig(
        tools=[tool],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(mode="ANY")
        ),
    ),
)

for call in response.function_calls or []:
    print(call.name, call.args)
```

자동 호출을 쓰지 않는 경우에는 `response.function_calls`에서 함수명과 인자를 읽고, 애플리케이션이 실제 함수를 실행한 뒤 다음 턴에 함수 결과를 다시 전달한다.

---

## 8. Code Execution

코드 실행은 응답 파트에 텍스트, 실행 코드, 실행 결과가 섞여 나올 수 있으므로 `response.text`뿐 아니라 `content.parts`도 확인한다.

```python
response = client.models.generate_content(
    model=MODEL,
    contents=(
        "Write and execute code that calculates the sum of the first 50 prime "
        "numbers. Ensure that only the executable code and its resulting output "
        "are generated."
    ),
)

for part in response.candidates[0].content.parts:
    print(part, "\n")

print(response.text)
```

---

## 9. 안전 설정

`safety_settings`는 요청 입력과 후보 응답에 모두 적용된다. 같은 `SafetyCategory`를 두 번 설정하면 안 된다.

공식 레퍼런스가 언급하는 Gemini 유해 카테고리:

- `HARM_CATEGORY_HATE_SPEECH`
- `HARM_CATEGORY_SEXUALLY_EXPLICIT`
- `HARM_CATEGORY_DANGEROUS_CONTENT`
- `HARM_CATEGORY_HARASSMENT`
- `HARM_CATEGORY_CIVIC_INTEGRITY`

```python
config = types.GenerateContentConfig(
    safety_settings=[
        types.SafetySetting(
            category="HARM_CATEGORY_HATE_SPEECH",
            threshold="BLOCK_MEDIUM_AND_ABOVE",
        )
    ]
)
```

---

## 10. 응답 처리

```python
response = client.models.generate_content(
    model=MODEL,
    contents="Explain cache invalidation in one paragraph.",
)

print(response.text)
print(response.usage_metadata)
print(response.model_version)
print(response.response_id)
```

주요 응답 필드:

| 필드 | 설명 |
|---|---|
| `response.text` | 후보 파트의 텍스트를 합친 편의 accessor |
| `candidates[]` | 후보 응답 목록 |
| `candidates[].content.parts[]` | 텍스트, 함수 호출, 실행 코드/결과 등 실제 파트 |
| `candidates[].finish_reason` | 생성 중지 사유 |
| `candidates[].finish_message` | 중지 사유 상세 메시지 |
| `candidates[].safety_ratings` | 후보별 안전 평가 |
| `candidates[].citation_metadata` | 인용 메타데이터 |
| `candidates[].grounding_metadata` | 그라운딩 메타데이터 |
| `candidates[].url_context_metadata` | URL 컨텍스트 도구 관련 메타데이터 |
| `candidates[].token_count` | 후보 토큰 수 |
| `candidates[].avg_logprobs` | 평균 로그 확률 |
| `candidates[].logprobs_result` | 토큰별 로그 확률 결과 |
| `prompt_feedback` | 프롬프트 차단/안전 피드백. 프롬프트 문제 시 후보가 없을 수 있음 |
| `usage_metadata` | 프롬프트/후보/thinking/tool-use 토큰 사용량 |
| `model_version` | 실제 응답 생성 모델 버전 |
| `response_id` | 응답 식별자 |
| `model_status` | 모델 단계와 지원 중단 정보 |

`usage_metadata`에서 자주 보는 값:

- `prompt_token_count`
- `cached_content_token_count`
- `candidates_token_count`
- `tool_use_prompt_token_count`
- `thoughts_token_count`
- `total_token_count`
- `prompt_tokens_details`
- `cache_tokens_details`
- `candidates_tokens_details`
- `tool_use_prompt_tokens_details`
- `service_tier`

프롬프트가 차단되면 후보가 없고 `prompt_feedback.block_reason`을 확인해야 한다. 후보가 반환되었더라도 각 후보의 `finish_reason`과 `safety_ratings`를 확인한다.

---

## 11. 실무 기본 템플릿

```python
from google import genai
from google.genai import types
from typing_extensions import TypedDict
import json

client = genai.Client()

class Answer(TypedDict):
    answer: str
    citations_needed: bool
    next_actions: list[str]

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Given this customer issue, propose the next action: ...",
    config=types.GenerateContentConfig(
        system_instruction="You are a senior support engineer.",
        response_mime_type="application/json",
        response_schema=Answer,
        max_output_tokens=800,
        temperature=0.3,
    ),
)

if response.prompt_feedback and response.prompt_feedback.block_reason:
    raise RuntimeError(f"Prompt blocked: {response.prompt_feedback.block_reason}")

data = json.loads(response.text)
print(data)
print(response.usage_metadata.total_token_count)
```
