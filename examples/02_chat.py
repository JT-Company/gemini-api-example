import os

from google.genai import types

from common import get_client, get_model


def read_required_input(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print("값을 입력해줘.")


def main() -> None:
    os.system("clear")

    client = get_client()

    system_prompt = "짧고 재치있게 농담조로 답한다."

    chat = client.chats.create(
        model=get_model(),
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

    first_message = read_required_input("User 1")

    print("--- system ---")
    print(system_prompt)
    print("\n--- user ---")
    print(first_message)
    print("\n--- assistant ---")

    first_response = chat.send_message(first_message)
    print(first_response.text)

    second_message = read_required_input("User 2")

    print("\n--- user ---")
    print(second_message)
    print("\n--- assistant ---")

    response = chat.send_message(second_message)
    print(response.text)


if __name__ == "__main__":
    main()
