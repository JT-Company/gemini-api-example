import json
import os

from google.genai import types

from common import get_client, get_model


def main() -> None:
    os.system("clear")

    client = get_client()

    system_prompt = "고객 문의를 읽고, 분류 결과를 JSON으로 작성한다."
    instruction = """
아래 고객 문의를 분석해서 JSON만 출력해.
마크다운 코드 블록은 쓰지 마.
반드시 다음 JSON 포맷을 사용해:
{
  "inquiry_type": "결제 | 기술지원 | 계정 | 배송 | 환불 | 기타",
  "priority": "낮음 | 보통 | 높음 | 긴급",
  "owner_team": "지원팀 | 결제팀 | 엔지니어링팀 | 물류팀 | 계정팀",
  "needs_additional_search": true,
  "reason": "분류 이유를 한 문장으로 작성"
}
""".strip()
    customer_message = (
        "어제 결제했는데 영수증은 발급됐지만 서비스가 아직 활성화되지 않았어요. "
        "오늘 오후 데모에서 써야 해서 최대한 빨리 확인 부탁드립니다."
    )

    print("--- System Prompt ---")
    print(system_prompt)
    print("\n--- Instruction ---")
    print(instruction)
    print("\n--- Customer Message ---")
    print(customer_message)
    print("\n--- Raw JSON Text ---")

    response = client.models.generate_content(
        model=get_model(),
        contents=f"{instruction}\n\n고객 문의:\n{customer_message}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            thinking_config=types.ThinkingConfig(
                include_thoughts=False,
                thinking_level="MINIMAL",
            ),
            max_output_tokens=5000,
            temperature=0.0,
        ),
    )

    print(response.text)

    parsed = json.loads(response.text)
    print("\n--- Parsed Python Object ---")
    print(json.dumps(parsed, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
