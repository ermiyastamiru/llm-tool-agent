"""A minimal LLM agent: the model decides which tool to call, we run it, and feed the result back."""
import ast
import json
import operator
import os
from datetime import datetime

from openai import OpenAI

NOTES = []

# ---------- tools ----------
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Unsupported expression")


def calculator(expression: str) -> str:
    """Safely evaluate an arithmetic expression (no eval())."""
    return str(_eval(ast.parse(expression, mode="eval").body))


def current_time() -> str:
    return datetime.now().isoformat(timespec="seconds")


def save_note(text: str) -> str:
    NOTES.append(text)
    return f"Saved note #{len(NOTES)}"


def list_notes() -> str:
    return json.dumps(NOTES)


TOOLS = {f.__name__: f for f in (calculator, current_time, save_note, list_notes)}

SCHEMAS = [
    {"type": "function", "function": {"name": "calculator", "description": "Evaluate arithmetic",
     "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {"name": "current_time", "description": "Get the current local time",
     "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "save_note", "description": "Save a short note",
     "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
    {"type": "function", "function": {"name": "list_notes", "description": "List saved notes",
     "parameters": {"type": "object", "properties": {}}}},
]


# ---------- agent loop ----------
def run_agent(client, messages, model, max_steps=6):
    for _ in range(max_steps):
        resp = client.chat.completions.create(model=model, messages=messages, tools=SCHEMAS)
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            try:
                result = TOOLS[call.function.name](**args)
            except Exception as exc:  # report tool errors back to the model
                result = f"Error: {exc}"
            print(f"  [tool] {call.function.name}({args}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "Stopped: too many steps."


def main():
    client = OpenAI(base_url=os.getenv("OPENAI_BASE_URL"))
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    messages = [{"role": "system", "content": "You are a helpful assistant. Use tools when they help."}]
    print("Chat with the agent (empty line to quit).")
    while True:
        user = input("\nyou> ").strip()
        if not user:
            break
        messages.append({"role": "user", "content": user})
        print("agent>", run_agent(client, messages, model))


if __name__ == "__main__":
    main()
