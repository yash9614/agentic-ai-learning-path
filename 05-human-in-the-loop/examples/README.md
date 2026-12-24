# HITL Examples

| File | What it shows |
|------|---------------|
| `14_hitl_sqlite.py` | `interrupt()` + durable `SqliteSaver` + `Command(resume=...)`. Side effect after the gate. |

## Run

```bash
pip install langgraph langgraph-checkpoint-sqlite
python 14_hitl_sqlite.py
```

Related notes: [HITL-STATE-TIME-TRAVEL-AND-STREAMING.md](../HITL-STATE-TIME-TRAVEL-AND-STREAMING.md)
