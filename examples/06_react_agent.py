import json
import os
import re

from google.genai import types

from common import get_client, get_model


MAX_STEPS = 5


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


REACT_TOOLS = {
    "get_order_status": get_order_status,
    "get_refund_policy": get_refund_policy,
}


QUESTION = "주문 B456의 배송 상태를 먼저 확인하고, 배송완료 상태일 때만 환불 가능 여부를 추가로 확인해줘."


def build_prompt(question: str, scratchpad: str = "") -> str:
    tool_list = "\n".join(
        f"- {name}: {description}" for name, description in TOOL_DESCRIPTIONS.items()
    )
    return f"""다음 도구를 사용할 수 있습니다:
{tool_list}

아래 형식을 사용하세요:

QUESTION: 사용자의 질문
THOUGHT: 무엇을 해야 할지 판단
ACTION: 사용할 도구 이름
ACTION INPUT: 도구에 전달할 입력
OBSERVATION: 도구 실행 결과
... 이 THOUGHT/ACTION/ACTION INPUT/OBSERVATION은
    필요한 만큼 반복할 수 있음
THOUGHT: 이제 최종 답을 알았다
FINAL ANSWER: 사용자에게 줄 답변

규칙:
- 한 번에 ACTION 하나만 출력하세요.
- OBSERVATION을 보기 전에는 다음 ACTION을 결정하지 마세요.
- 배송 상태가 배송완료일 때만 get_refund_policy를 사용하세요.
- 배송완료가 아니면 get_refund_policy를 사용하지 말고 최종 답변하세요.

시작하세요.

QUESTION: {question}
THOUGHT: {scratchpad}"""


def parse_action(text: str) -> tuple[str, str] | None:
    action_match = re.search(r"^ACTION:\s*(.+)$", text, re.MULTILINE)
    input_match = re.search(r"^ACTION INPUT:\s*(.+)$", text, re.MULTILINE)
    if not action_match or not input_match:
        return None
    return action_match.group(1).strip(), input_match.group(1).strip().strip('"')


def normalize_tool_input(action_input: str) -> str:
    try:
        parsed = json.loads(action_input)
    except json.JSONDecodeError:
        return action_input

    if isinstance(parsed, dict) and "order_id" in parsed:
        return str(parsed["order_id"])
    return action_input


def run_tool(name: str, action_input: str) -> dict[str, str]:
    tool = REACT_TOOLS.get(name)
    if tool is None:
        return {"error": f"알 수 없는 도구: {name}"}
    return tool(normalize_tool_input(action_input))


def main() -> None:
    os.system("clear")

    client = get_client()
    scratchpad = ""

    print("--- 방식 ---")
    print("ReAct Agent: 첫 도구의 OBSERVATION을 보고 다음 ACTION 실행 여부를 판단한다.")
    print("\n--- 질문 ---")
    print(QUESTION)
    print("\n--- ReAct Loop ---")

    for _ in range(MAX_STEPS):
        response = client.models.generate_content(
            model=get_model(),
            contents=build_prompt(QUESTION, scratchpad),
            config=types.GenerateContentConfig(
                system_instruction=(
                    "너는 ReAct 형식을 엄격히 따르는 에이전트다. "
                    "먼저 get_order_status로 배송 상태를 확인한다. "
                    "배송완료일 때만 get_refund_policy를 추가로 사용한다. "
                    "도구가 필요하면 ACTION과 ACTION INPUT을 하나만 출력하고, "
                    "충분한 관찰 결과가 있으면 FINAL ANSWER를 출력한다."
                ),
                thinking_config=types.ThinkingConfig(
                    include_thoughts=False,
                    thinking_level="MINIMAL",
                ),
                max_output_tokens=1200,
                temperature=0.0,
            ),
        )

        text = response.text.strip()
        print(text)

        if "FINAL ANSWER:" in text:
            break

        action = parse_action(text)
        if action is None:
            print("\nFINAL ANSWER: 도구 호출 형식을 찾지 못해 중단합니다.")
            break

        tool_name, action_input = action
        observation = run_tool(tool_name, action_input)
        observation_text = json.dumps(observation, ensure_ascii=False)
        print(f"OBSERVATION: {observation_text}")

        scratchpad += f"{text}\nOBSERVATION: {observation_text}\nTHOUGHT:"
    else:
        print("\nFINAL ANSWER: 최대 실행 횟수에 도달해 중단합니다.")


if __name__ == "__main__":
    main()
