"""LiteLLM Router fallback chain across open-weight providers.

Needs:  pip install litellm
Env:    GROQ_API_KEY (primary), optionally a local Ollama or vLLM server as fallback.

The router tries the primary model group; on failure (rate limit, outage, timeout)
it falls back to the next group in the chain.

Run:  python litellm_fallback_chain.py
"""
import asyncio
import os

from litellm import Router

router = Router(
    model_list=[
        {"model_name": "primary",
         "litellm_params": {"model": "groq/llama-3.3-70b-versatile", "api_key": os.getenv("GROQ_API_KEY")}},
        {"model_name": "fallback-small",
         "litellm_params": {"model": "groq/llama-3.1-8b-instant", "api_key": os.getenv("GROQ_API_KEY")}},
        {"model_name": "fallback-local",
         "litellm_params": {"model": "ollama/llama3.1", "api_base": os.getenv("OLLAMA_BASE", "http://localhost:11434")}},
    ],
    fallbacks=[{"primary": ["fallback-small", "fallback-local"]}],
    num_retries=1,
    timeout=30,
)


async def ask(question: str) -> str:
    response = await router.acompletion(
        model="primary",
        messages=[{"role": "user", "content": question}],
    )
    # response.model tells you which model actually answered after any fallback.
    print("answered by:", response.model)
    return response.choices[0].message.content


if __name__ == "__main__":
    print(asyncio.run(ask("Explain fallback chains in one sentence.")))
