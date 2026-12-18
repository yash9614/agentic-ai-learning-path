# LangChain Core Building Blocks for Agents

> Source: [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) — `Getting Started with LangChain 23-08-2026`, `Getting Started with LangChain Part-2 29-08-2026`, `LangChain Tools and Agents 30-08-2026`, `Data Modeling with Pydantic`. Keys are loaded from `.env`; none are copied here.

Agents are built from the same pieces as chains: **models, messages, prompts, parsers, runnables and structured data**. This guide covers those pieces as the course introduces them, from a raw HTTP call to a streaming LCEL chain.

## 1. Three ways to call a model

| Way | Example | When |
|-----|---------|------|
| Raw HTTP (`requests`) | `POST https://api.openai.com/v1/chat/completions` with `Authorization: Bearer <key>` | Understand what the SDK does |
| Provider SDK | `OpenAI().responses.create(model=..., input=...)` then `response.output_text` | Provider-specific features |
| LangChain chat model | `ChatOpenAI(model="gpt-4o-mini").invoke("...")` then `response.content` | Same interface across providers; composable in chains and agents |

LangChain's value for agents: swap `ChatOpenAI`, `ChatHuggingFace`, or `ChatOllama` without rewriting prompts, tools, or graphs.

## 2. Messages

```python
from langchain_core.messages import SystemMessage, HumanMessage

messages = [
    SystemMessage(content="You are a python trainer. Answer only python questions."),
    HumanMessage(content="tell me about python?"),
]
response = model.invoke(messages)
print(response.content)
print(response.usage_metadata)                        # input/output/total tokens
print(response.response_metadata.get("model_name"))

messages.append(response)                            # keep the AI reply in history
messages.append(HumanMessage(content="Now give me the first thing I should build."))
```

- **System** sets role and rules; **human** is user input; the **AI message** returned must be appended for multi-turn memory.
- `usage_metadata` is how you track cost per call — useful when agents make many calls.
- In agents, **tool messages** are added too: the model asks for a tool, your code returns a `ToolMessage`.

## 3. Prompt templates

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a {language} trainer. Keep answers under {limit} words"),
    ("human", "Explain {topic} to a beginner."),
])
filled = prompt.invoke({"language": "Java", "limit": 60, "topic": "JDBC"})
```

Templates separate **fixed instructions** from **runtime values**. Agent system prompts follow the same idea (role, rules, tool-use guidance).

## 4. Output parsers

| Parser | Returns | Use |
|--------|---------|-----|
| `StrOutputParser()` | Plain string from the AI message | Most text chains |
| `JsonOutputParser()` | Parsed dict | When the prompt asks for JSON |
| `with_structured_output(Model)` / agent `response_format` | Validated Pydantic object | Reliable structured results |

```python
json_prompt = ChatPromptTemplate.from_messages([
    ("system", "Reply with JSON only, using the keys name, creator and year."),
    ("human", "Tell me about the {topic} framework."),
])
data = JsonOutputParser().invoke(model.invoke(json_prompt.invoke({"topic": "Django"})))
print(data["name"], data["year"])
```

`JsonOutputParser` does not validate keys or types. For agent decisions that drive code (routing, actions), prefer schema-validated structured output.

## 5. LCEL: composing with `|`

```python
model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
parser = StrOutputParser()

chain = prompt | model | parser

translate = ChatPromptTemplate.from_messages([
    ("human", "Translate this to Hindi:\n\n{text}")
]) | model | parser

full = chain | translate          # answer, then translate the answer
print(full.invoke({"limit": 30, "question": "What is Java?"}))
```

```mermaid
flowchart LR
    I[Input dict<br/>limit, question] --> P[Prompt template]
    P --> M[Chat model]
    M --> S[StrOutputParser]
    S --> T[Translate prompt]
    T --> M2[Chat model]
    M2 --> S2[StrOutputParser]
    S2 --> O[Hindi answer]
```

LCEL chains are **fixed pipelines**. Agents add a **loop** where the model chooses the next step. Many agent systems combine both: chains for predictable steps, agents for decisions.

## 6. Multiple providers behind one interface

```python
# Hugging Face hosted endpoint
endpoint = HuggingFaceEndpoint(repo_id="meta-llama/Llama-3.1-8B-Instruct",
                               task="text generation", max_new_tokens=200, temperature=0.3)
model = ChatHuggingFace(llm=endpoint)

# Local model via Ollama
model = ChatOllama(model="mistral:latest", temperature=0)
```

Useful for agents when privacy, cost, or offline use matters. Smaller local models are less reliable at tool calling — test on your agent's tasks.

## 7. Streaming

```python
for chunk in model.stream("write a four line poem about debugging at midnight"):
    print(chunk.content, end="", flush=True)

for piece in chain.stream({"topic": "how HTTP works"}):
    print(piece, end="", flush=True)
```

Streaming improves perceived latency in chat UIs. Agents also stream **steps** (see [LangChain Tools & Agents](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)).

## 8. Multimodal input and a small chain project

Images can be sent inside a `HumanMessage` content list, either by URL or as base64 with a MIME type:

```python
message = HumanMessage(content=[
    {"type": "text", "text": "What animal is in this photo, and what is it doing?"},
    {"type": "image", "base64": encoded, "mime_type": "image/jpeg"},
])
```

The course's `imagegen.py` chains a prompt writer with image generation: an LCEL chain (`prompt | model | parser`) writes a short visual prompt, then the image API generates and saves the image. It is a simple example of **one LLM step preparing input for another step**.

## 9. Pydantic for reliable agent data

The `Data Modeling with Pydantic` session covers the features agents rely on:

| Feature | Purpose in agents |
|---------|-------------------|
| `BaseModel` + type hints | Define tool arguments, state, and outputs |
| `Field(gt=0, min_length=..., description=...)` | Constraints and descriptions the model sees |
| Optional fields (`str \| None`) | Arguments that may be missing |
| `field_validator` (`before`, `after`, `wrap`, `plain`) | Clean or reject values (e.g. strip phone formatting, block domains) |
| `model_validator` | Rules across several fields |
| Computed fields | Derived values |
| Nested models | Structured tool outputs |
| Serialization (`model_dump`, `model_dump_json`) | Store or send state |

Tool input validation example (currency tool):

```python
from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.tools import tool

class ConvertInput(BaseModel):
    amount: float = Field(description="How many rupees to convert", gt=0)
    currency: Literal["USD", "EUR", "GBP"] = Field(description="Currency to convert into")

@tool("convert_from_rupees", args_schema=ConvertInput)
def convert_from_rupees(amount: float, currency: str) -> str:
    """Convert an amount in Indian rupees into another currency."""
    rates = {"USD": 0.012, "EUR": 0.011, "GBP": 0.0094}
    return f"{amount} rupees is about {amount * rates[currency]:.2f} {currency}"
```

Negative amounts or unsupported currencies are rejected before the tool body runs.

## Practice

- [ ] Call a model with raw HTTP, the SDK, and `ChatOpenAI`; compare the code.
- [ ] Build a multi-turn message list and print `usage_metadata` each turn.
- [ ] Build `prompt | model | parser`, then chain a second step.
- [ ] Stream a chain's output.
- [ ] Add a Pydantic `args_schema` to a tool and test invalid inputs.

## Interview Questions

1. Why use LangChain chat models instead of provider SDKs?
2. What are system, human, AI and tool messages?
3. `StrOutputParser` vs `JsonOutputParser` vs structured output?
4. What does the `|` operator do in LCEL?
5. How does Pydantic validation protect tools?

**Next:** [LangChain Tools, Agents & Middleware](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)
