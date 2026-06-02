import json
import os
from typing import Literal, TypedDict

from google.genai import types

from common import get_client, get_model


class CustomerInquiryClassification(TypedDict):
    inquiry_type: Literal["결제", "기술지원", "계정", "배송", "환불", "기타"]
    priority: Literal["낮음", "보통", "높음", "긴급"]
    owner_team: Literal["지원팀", "결제팀", "엔지니어링팀", "물류팀", "계정팀"]
    needs_additional_search: bool
    reason: str


def main() -> None:
    os.system("clear")

    client = get_client()

    system_prompt = (
        "고객 문의를 읽고, 문의 유형과 우선순위, 담당 팀, "
        "추가 검색 필요 여부를 분류해야해."
    )
    instruction = (
        "아래 고객 문의를 분석해서 답해줘. "
        "우선순위는 고객 영향도와 긴급도를 함께 고려해."
    )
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
    print("\n--- Structured Output ---")

    response = client.models.generate_content(
        model=get_model(),
        contents=f"{instruction}\n\n고객 문의:\n{customer_message}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            thinking_config=types.ThinkingConfig(
                include_thoughts=False,
                thinking_level="MINIMAL",
            ),
            response_mime_type="application/json",
            response_schema=CustomerInquiryClassification,
            max_output_tokens=600,
            temperature=0.2,
        ),
    )

    data = json.loads(response.text)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
