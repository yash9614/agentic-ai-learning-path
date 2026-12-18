# Five Workflow Patterns (LangGraph + CrewAI)

From d-hackmt/langgraph-life/04-workflows.

1. Prompt Chaining — sequential nodes / sequential crew
2. Parallelization — multiple edges + reducer / multiple agents
3. Routing — conditional edge / Flow @router
4. Orchestrator-Worker — supervisor or Send / hierarchical crew
5. Evaluator-Optimizer — generate → evaluate → loop / Flow with score check

Practice: implement each once in LangGraph and once in CrewAI.
