# Gemini Python Examples

`GEMINI_API_KEY`를 설정한 뒤 각 파일을 직접 실행한다.

```bash
source .venv/bin/activate
pip install -r requirements.txt
python examples/01_completion.py
python examples/02_chat.py
python examples/03_json_completion.py
python examples/04_structured_output.py
python examples/05_tool_call.py
python examples/06_react_agent.py
```

기본 모델은 `gemini-3.5-flash`다. 다른 모델을 쓰려면 `GEMINI_MODEL`을 설정한다.

```bash
GEMINI_MODEL=gemini-3.5-flash python examples/01_completion.py
```
