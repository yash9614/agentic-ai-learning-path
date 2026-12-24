# LangGraph Foundations → HITL (runnable scripts)

One short script per concept. Run from this folder after `uv sync`.

| File | Concept |
|------|---------|
| 01_state_nodes_edges.py | State, nodes, edges, partial updates |
| 02_conditional_edges.py | Conditional routing |
| 03_parallel_nodes.py | Parallel fan-out + join |
| 04_loop_retry.py | Loop with retry counter |
| 05_custom_reducer.py | Custom reducer (keep highest) |
| 06_interrupt_checkpointer.py | interrupt + checkpointer |
| 07_tools_in_graph.py | Tools + ToolNode skeleton |
| 08_sqlite_checkpoint.py | Durable SQLite checkpoint |
| 09_parallel_interrupts.py | Resume parallel interrupts by id |
| 10_subgraph_invoke.py | Subgraph via invoke |
| 11_command_and_send.py | Command and Send patterns |

These are the reusable building blocks for Project 1 and Project 2.

| 12_parallel_interrupts.py | Parallel interrupts, resume by interrupt id |
| 13_time_travel.py | get_state, get_state_history, update_state, replay |
