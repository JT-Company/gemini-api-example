import os

from google.genai import types

from common import get_client, get_model


def get_order_status(order_id: str) -> dict[str, str]:
    """고객 주문의 배송 상태를 조회한다."""
    fake_orders = {
        "A123": {
            "order_id": "A123",
            "status": "배송중",
            "eta": "2026-06-03",
            "carrier": "Goward Express",
        },
        "B456": {
            "order_id": "B456",
            "status": "배송완료",
            "eta": "2026-05-30",
            "carrier": "Goward Express",
        },
    }
    return fake_orders.get(
        order_id,
        {
            "order_id": order_id,
            "status": "주문 없음",
            "eta": "알 수 없음",
            "carrier": "알 수 없음",
        },
    )


def get_refund_policy(order_id: str) -> dict[str, str]:
    """고객 주문의 환불 가능 여부와 조건을 조회한다."""
    fake_policies = {
        "A123": {
            "order_id": "A123",
            "refundable": "가능",
            "condition": "상품 수령 전이라면 즉시 취소 가능",
            "owner_team": "지원팀",
        },
        "B456": {
            "order_id": "B456",
            "refundable": "부분 가능",
            "condition": "배송완료 후 7일 이내, 미사용 상태일 때 가능",
            "owner_team": "지원팀",
        },
    }
    return fake_policies.get(
        order_id,
        {
            "order_id": order_id,
            "refundable": "확인 필요",
            "condition": "주문 정보를 먼저 확인해야 함",
            "owner_team": "지원팀",
        },
    )


TOOL_DESCRIPTIONS = {
    "get_order_status": "get_order_status(order_id: str) -> 주문 배송 상태, 도착 예정일, 배송사를 조회",
    "get_refund_policy": "get_refund_policy(order_id: str) -> 주문 환불 가능 여부와 조건을 조회",
}


QUESTION = "주문 B456의 배송 상태를 먼저 확인하고, 배송완료 상태일 때만 환불 가능 여부를 추가로 확인해줘."


def main() -> None:
    os.system("clear")

    client = get_client()

    print("--- 방식 ---")
    print("Gemini Function Calling: 모델이 도구 결과를 보고 다음 함수 호출 여부를 자동으로 결정한다.")
    print("--- 사용 가능한 도구 ---")
    for name, description in TOOL_DESCRIPTIONS.items():
        print(f"- {name}: {description}")
    print("\n--- 질문 ---")
    print(QUESTION)
    print("\n--- 답변 ---")

    chat = client.chats.create(
        model=get_model(),
        config=types.GenerateContentConfig(
            tools=[get_order_status, get_refund_policy],
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="AUTO",
                )
            ),
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=False,
                maximum_remote_calls=4,
            ),
            system_instruction=(
                "반드시 get_order_status를 먼저 호출해 배송 상태를 확인해. "
                "배송 상태가 배송완료일 때만 get_refund_policy를 추가로 호출해. "
                "배송완료가 아니면 환불 도구를 호출하지 마. "
                "도구 결과를 종합해서 한국어로 짧고 실무적으로 답해."
            ),
            thinking_config=types.ThinkingConfig(
                include_thoughts=False,
                thinking_level="MINIMAL",
            ),
            max_output_tokens=5000,
            temperature=0.0,
        ),
    )

    response = chat.send_message(QUESTION)
    print(response.text)

    if response.function_calls:
        print("\n--- 함수 호출 ---")
        for call in response.function_calls:
            print(f"{call.name}: {call.args}")


if __name__ == "__main__":
    main()
