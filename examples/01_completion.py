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
    prompt = read_required_input("Prompt")

    print("--- Instruction ---")
    print(system_prompt)
    print("\n--- Prompt ---")
    print(prompt)
    print("\n--- Output ---")

    response = client.models.generate_content(
        model=get_model(),
        contents=prompt,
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


if __name__ == "__main__":
    main()
