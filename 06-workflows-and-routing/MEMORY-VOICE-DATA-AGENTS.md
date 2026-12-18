# Memory Agents, Voice Agents & Session State

> Source material: `full-stack-ai-with-python/mem_agent/mem.py`, `voice_agent/` (`main.py`, `cusor.py`), `ollama_fastapi/server.py`; `generative-ai-mastery/Materials/LangChain_Complete_Notebook.ipynb`, Chainlit and Telegram apps from [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience). Credentials found in the reference are **not** copied; load them from environment variables.

## 1. Long-term memory with mem0 (`mem_agent/mem.py`)

The reference builds a memory client with:

- **Embedder:** OpenAI `text-embedding-3-small`.
- **LLM:** used by mem0 to extract and update memories.
- **Vector store:** Qdrant on `localhost:6333`.
- **Graph store (optional):** Neo4j, for relationships between memories.

Loop for every user message:

1. **Search** memories relevant to the query for this `user_id`.
2. **Inject** them into the system prompt as context.
3. **Generate** the reply.
4. **Add** the user message and reply to memory, so mem0 can extract new facts.

```mermaid
flowchart LR
    U[User message] --> S[mem0 search<br/>by user_id]
    M[(Memory store<br/>Qdrant + optional graph)] --> S
    S --> P[System prompt + relevant memories]
    U --> P
    P --> L[LLM]
    L --> R[Reply]
    R --> A[mem0 add<br/>user + assistant messages]
    A --> M
```

### Lessons

- **Per-user isolation.** The reference hardcodes one `user_id`. In a multi-user app, derive `user_id` from authentication; otherwise users can read or pollute each other's memories.
- **Search vs get all.** Search returns memories relevant to the current message, keeping prompts small.
- **Memory is extracted, not copied.** mem0's LLM decides what facts to store, update or merge; review what gets stored.
- **Privacy.** Long-term memory stores personal facts. Provide deletion, avoid storing secrets, and secure the databases.
- **Secrets.** The reference contains a hardcoded Neo4j password. Use environment variables and rotate any exposed credential.
- **Combine layers.** Use a checkpointer for the current thread and mem0/store for cross-thread facts.

## 2. Short-term memory strategies (LangChain notebook)

| Strategy | Keeps | Pros | Cons |
|----------|-------|------|------|
| Buffer | All turns | Full context | Grows without bound |
| Window (`k`) | Last `k` turns | Bounded cost | Forgets older turns |
| Summary | Running summary | Compact for long chats | Extra LLM calls; details can be lost |
| Trimming by tokens | Messages within a token budget | Precise cost control | Needs token counting |

Modern approach: keep a message list **per session** and trim it before each call. Legacy `ConversationBufferMemory` / `ConversationBufferWindowMemory` classes are deprecated in favour of message history and LangGraph checkpointing.

## 3. Session and state isolation in agent apps

| App type | Where state lives | Correct isolation |
|----------|-------------------|-------------------|
| Chainlit | `cl.user_session` | Initialise in `@cl.on_chat_start`; never a module-level list |
| Telegram | dict / Redis / DB keyed by `chat.id` | Each chat has its own history; `/clear` resets only that chat |
| FastAPI + LangGraph | Checkpointer keyed by `thread_id` | Client sends its thread id; authorise access to it |
| Background jobs | Job store keyed by job id | Per-job outputs, status tracking |

A shared global history is a common bug: one user's conversation leaks into another's.

## 4. Voice agents (`voice_agent/`)

`main.py` pipeline:

1. **Listen:** `speech_recognition` with microphone, ambient noise adjustment, `pause_threshold = 2`.
2. **Speech-to-text:** `recognize_google(audio)`.
3. **LLM:** chat completion with a system prompt telling the model it is a voice agent (answers should sound natural when spoken).
4. **Text-to-speech:** streaming `gpt-4o-mini-tts` with a voice and style instructions, played with `LocalAudioPlayer`.

`cusor.py` combines the **CoT tool agent** with voice: spoken input → START/PLAN/TOOL/OBSERVE loop → spoken OUTPUT.

```mermaid
flowchart LR
    MIC[Microphone] --> STT[Speech-to-Text]
    STT --> AG[Agent loop<br/>PLAN / TOOL / OBSERVE]
    AG <--> T[Tools e.g. weather]
    AG --> TTS[Text-to-Speech]
    TTS --> SPK[Speaker]
```

Lessons:

- **Latency matters.** Stream TTS and start speaking early; tool calls add delay, so consider a short spoken acknowledgement.
- **Errors in STT.** Handle `UnknownValueError` when speech is not recognised; the reference does not.
- **Voice-friendly output.** Ask for short sentences, no markdown tables or code.
- **Same safety rules apply.** The voice tool agent includes the unsafe `run_command` tool; remove or restrict it.
- **History grows.** Keep conversation history but trim it for long sessions.

## 5. Local model backend (`ollama_fastapi/server.py`)

A FastAPI app calls a local Ollama model (`gemma:2b`) at `http://localhost:11434` through `POST /chat`. This is a simple pattern for **local agent backends**: keep tools and orchestration in your service, and swap hosted models for local ones when privacy or cost requires it. Smaller local models are less reliable at tool calling and structured output, so test them on your agent's tasks.

## Practice

- [ ] Build a mem0 memory loop with a `user_id` per user and verify isolation between two users.
- [ ] Implement window memory and token trimming for a chat agent.
- [ ] Add a weather tool to a voice agent and handle unrecognised speech.
- [ ] Serve an agent through FastAPI with a local Ollama model.

## Interview Questions

1. Short-term vs long-term memory: mechanisms and scope?
2. How does mem0 decide what to remember?
3. How do you isolate memory per user?
4. Describe the voice agent pipeline and its latency challenges.
5. When would you run an agent on a local model?
