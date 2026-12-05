# LLM Tool Agent

A small, readable implementation of the **agent loop** behind tool-using LLMs:

1. Send the conversation + tool schemas to the model
2. If the model requests a tool call, run the Python function
3. Feed the result back as a tool message
4. Repeat until the model answers (or a step limit is hit)

## Tools included
| Tool | Description |
|---|---|
| calculator | Safe arithmetic using Python's AST (no eval) |
| current_time | Local date/time |
| save_note / list_notes | Simple in-memory notes |

## Run
```bash
pip install -r requirements.txt
export OPENAI_API_KEY=...        # any OpenAI-compatible endpoint works
python agent.py
```

Example:
```
you> what is 17% of 2,450 birr, and save the answer as a note
  [tool] calculator({'expression': '0.17 * 2450'}) -> 416.5
  [tool] save_note({'text': '17% of 2450 birr = 416.5'}) -> Saved note #1
agent> 17% of 2,450 birr is 416.5 birr. I saved it as a note.
```

## Tests
```bash
pytest -q
```

## Next steps
- [ ] Web search tool
- [ ] Persistent memory (SQLite)
- [ ] Streaming responses
