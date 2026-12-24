# ReAct & Tool Calling Examples

| File | What it shows |
|------|---------------|
| `01_manual_tool_loop.py` | Bind tools, manual tool-call loop, ToolMessage feedback, step limit |

## Run

```bash
pip install langchain langchain-core langchain-groq langchain-openai
export GROQ_API_KEY=...
python 01_manual_tool_loop.py
```

This is the pattern that LangGraph later wraps with a model node + `ToolNode` + conditional edge.
