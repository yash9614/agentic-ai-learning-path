"""09 — Parallel interrupts: resume with a dict keyed by interrupt id."""
# Pattern:
# result = graph.invoke(input, config)
# pending = result["__interrupt__"]
# replies = {item.id: "yes" for item in pending}
# graph.invoke(Command(resume=replies), config)
print("See comment for parallel interrupt resume-by-id pattern.")
