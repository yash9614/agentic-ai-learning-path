# TELUSKO Agentic AI with Python - Part 33

MCP prompts, resources and subscriptions, and the A2A protocol for agent to agent communication

**WHAT THIS SESSION IS**

Run on 19 December 2026, back with the trainer from the LangGraph block, and two subjects in one evening. The first finishes MCP: prompts, resources, resource templates and subscriptions with server notifications. The second is new, and it is the harder half: A2A, Google's protocol for one agent to talk to another agent it did not build.

The framing offered at the start held up: the MCP half is easy, especially after four sessions of CrewAI, and the A2A half is not hard so much as unfamiliar. The syntax is new, and it takes three or four passes. **A note on the code.** Both projects are in the course repository under

` MCP  `&`  A2A Connecting Agents to Tools and to Each Other 19-12-2026 ` , as `MCP_Project` and `A2A_Project` . Every listing below has been checked against them.

**CONTENTS**

1. [Where MCP stood](#1-where-mcp-stood)
2. [Setup, and a naming trap](#1-where-mcp-stood)
3. [The tool loop, recapped](#3-the-tool-loop-recapped)
4. [Prompts on the server](#4-prompts-on-the-server)
5. [Listing prompts needs a session](#5-listing-prompts-needs-a-session)
6. [Using a prompt](#5-listing-prompts-needs-a-session)
7. [Why a server would ship prompts](#7-why-a-server-would-ship-prompts)
8. [Resources](#7-why-a-server-would-ship-prompts)
9. [Resource templates](#9-resource-templates)

10. [Resources are not tools](#9-resource-templates)
11. [Reading resources from the client](#11-reading-resources-from-the-client)
12. [Subscriptions need the low level server](#12-subscriptions-need-the-low-level-server)
13. [Telling the subscribers](#13-telling-the-subscribers)
14. [The client side: a message handler](#14-the-client-side-a-message-handler)
15. [Watching subscriptions work](#15-watching-subscriptions-work)
16. [A2A: the problem](#16-a2a-the-problem)
17. [Why not just use MCP](#16-a2a-the-problem)
18. [The agent card](#18-the-agent-card)
19. [The card in code](#19-the-card-in-code)

<div></div>

20. [The AgentExecutor](#20-the-agentexecutor)
21. [Serving the agent](#21-serving-the-agent)
22. [The same wrapper, a different framework inside](#21-serving-the-agent)
23. [The travel agent: the client side](#23-the-travel-agent-the-client-side)
24. [The one line that stops hallucination](#24-the-one-line-that-stops-hallucination)
25. [What comes back: the event stream](#24-the-one-line-that-stops-hallucination)
26. [Errors you will meet](#26-errors-you-will-meet)
27. [Questions from the class](#27-questions-from-the-class)
28. [Key takeaways and official links](#28-key-takeaways-and-official-links)

## 1 Where MCP stood

MCP was covered back in sessions 7 to 10, and one third of it was left unfinished.

```
tools       done, and used ever since
prompts     not covered
resources   not covered
plus two extras on resources:
subscribe to one and be told when it changes
unsubscribe and stop being told
```

That is the whole plan for the first half. All three are things an MCP server can offer a client, and tools are only the one you have been using.

## 2 Setup, and a naming trap

```
uv init
uv venv
uv sync
```

Ten minutes went on a setup problem at the start, and the cause is worth knowing because it will happen to you too.

**DO NOT NAME THE PROJECT MCP**

The folder was called `mcp` , so the package name was `mcp` , which collides with the `mcp` library the project depends on. Imports resolve to your own empty package and nothing works, with an error that does not say so.

The fix was to start a new project under a different name. The same applies to any project named after a library you are installing: `crewai` , `openai` , `langchain` . Name it `mcp_project` and move on.

## 3 The tool loop, recapped

The client starts from the tool flow you already know, and it is worth reading once more because the next sections are deliberately different from it.

client = MultiServerMCPClient({

"notes": {

"transport": "streamable\_http",

"url": "http://127.0.0.1:8000/mcp",

}

})

async def use\_tools():

tools = await client.get\_tools()

llm\_with\_tools = llm.bind\_tools(tools)

messages = \[HumanMessage("What is 15 + 27?")\]

ai\_message = await llm\_with\_tools.ainvoke(messages)

messages.append(ai\_message)

tools\_by\_name = {tool.name: tool for tool in tools}

for tool\_call in ai\_message.tool\_calls:

tool = tools\_by\_name\[tool\_call\["name"\]\]

result = await tool.ainvoke(tool\_call\["args"\])

messages.append(ToolMessage(

content=result\[0\]\["text"\],

tool\_call\_id=tool\_call\["id"\],

name=tool\_call\["name"\],

))

final\_answer = await llm\_with\_tools.ainvoke(messages)

print("LLM answer:", final\_answer.content)

The dictionary keyed by tool name was asked about in class, and the answer is the right one: the model returns a tool's _name_, so you need a way to get from a name to the tool object. That is all it is for.

# 4 Prompts on the server

A prompt is a prompt template that lives on the server instead of in your client.

@mcp.prompt

def explain\_topic(topic: str) -\> str:

"""A prompt that asks the LLM to explain a topic simply."""

return f"Explain {topic} to a beginner in 3 short bullet points."

@mcp.prompt

def quiz\_me(topic: str) -\> str:

"""A prompt that asks the LLM to make a short quiz on a topic."""

return f"Ask me 3 short quiz questions about {topic}. Do not give the answers."

One decorator, a function that takes the arguments and returns the text. The docstring becomes the description the client sees, exactly as with tools.

# 5 Listing prompts needs a session

A real asymmetry in the client API, and it cost a few minutes on screen.

client.get\_prompt(...) works directly fetch ONE prompt

client.get\_prompts() does not exist

to LIST them you need a session:

async with client.session("notes") as session:

result = await session.list\_prompts()

async with client.session("notes") as session:

result = await session.list\_prompts()

print(result.prompts)

The listing gives you each prompt's name, title, description and arguments, with required on each argument. That is how a client discovers what a server offers without being told.

Asked why the API is split this way, the honest answer was given: no idea, this is simply the only way that works. The same split appears again for resource templates in section 11.

# 6 Using a prompt

```
prompt_messages = await client.get_prompt("notes",                 # which server
"explain_topic",         # which prompt
arguments={"topic": "Model Context Protocol (MCP)"},
)
answer = await llm.ainvoke(prompt_messages)print(answer.content)
```

Three arguments: the server name you registered, the prompt name, and the arguments the prompt declared. What comes back is a list of messages, which you hand straight to the model.

```
server                      client
@mcp.prompt explain_topic   get_prompt("notes", "explain_topic",
{"topic": ...})-> messages
-> llm.ainvoke(messages)
```

There is no extra step. The prompt is text, and the client already knows what to do with text.

## 7 Why a server would ship prompts

Asked in the chat, and the answer is the one that justifies the feature.

The person who wrote the server knows how their tools and data behave. They know which phrasing gets a usable answer and which does not. Shipping the prompt means a client gets that knowledge for free, instead of inventing its own phrasing and getting worse results.

**THE SAME IDEA AS A TOOL DOCSTRING, ONE LEVEL UP** A tool's docstring tells the model when to call it. A server prompt tells the client how to ask well. Both are the server author sharing what they know about their own system.

Also noted, briefly: if a server is untrusted, a prompt is text it controls and your model will follow. Treat prompts from a server you do not own the way you would treat any other input from it.

## 8 Resources

A resource is content the server exposes at a URI. The server keeps two lists, standing in for a database.

notes = \["Learn what MCP is", "Build an MCP server"\]

tasks = \["Buy milk", "Record the MCP video"\]

@mcp.resource("notes://all")

def all\_notes() -\> str:

"""All saved notes."""

return "\\n".join(notes)

@mcp.resource("tasks://all")

def all\_tasks() -\> str:

"""All saved tasks."""

return "\\n".join(tasks)

The decorator takes a URI. These two are **static**: the address never changes and there is nothing to fill in.

# 9 Resource templates

@mcp.resource("notes://{index}")

def one\_note(index: int) -\> str:

"""One note, chosen by its position."""

return notes\[index\]

notes://all a resource the whole collection

notes://{index} a template one item, chosen by the client

notes://1 -\> "Build an MCP server"

The braces make it a template, and the function parameter has to match the placeholder name. The comparison made in class is the right one: this is the same idea as a path parameter in a web URL, and you would use it for an id, a slug, a student number, a blog post.

The example given for why it matters: in a blog application, blogs://all tells you when any post changes, while blogs://{id} lets a client watch one post.

# 10 Resources are not tools

Asked directly in the chat, because a resource can look like a tool that returns data. The answer was firm.

|  | **Tool** | **Resource** |
| --- | --- | --- |
| What it is | A function | An entity, content |
| What it does | Performs an operation | Is read |
| Think of it as | A verb | A noun |
| Examples | Book a flight, add a note, run a query | A document, a blog post, the policy file, a student record |
| Can be subscribed to | No | Yes |

```
tools      "do something"
resources  "know about something"
```

In this project the resources are Python lists, but the point was made that they would normally be a database or an API. The decorator does not care where the content comes from.

# 11 Reading resources from the client

The same split as prompts, for the same unexplained reason.

```
async def use_resources():
# standard resources: straight off the client
resources = await client.get_resources()
for resource in resources:
print("Resource found:", resource.metadata["uri"])
# resource TEMPLATES: only through a session
async with client.session("notes") as session:
result = await session.list_resource_templates()
print(result)
```

```
client.get_resources()            lists the static ones only
session.list_resource_templates() lists the templates
notes://{index} does NOT appear in the first list
```

Reading one, by URI:

```
response = await client.get_resources("notes", uris=["notes://all"])
print(response[0].as_string())
response = await client.get_resources("notes", uris=["notes://1"])
print(response[0].as_string())
response = await client.get_resources("notes", uris=["tasks://all"])
print(response[0].as_string())
```

Note that the template is read exactly like a static resource. You pass `notes://1` and the server works out which handler matches. The client does not need to know it was a template.

`.as_string()` is worth remembering. Print the raw response and you get the URI, the content and the MIME type in one object; `.as_string()` gives you the text.

**URL AND URI, SINCE IT CAME UP**

A URL is the full address including the scheme and host. A URI is the identifier, which here is the scheme and path the server defined: `notes://all` . The schemes are yours to invent; `notes://` and `tasks://` mean nothing outside this server.

## 12 Subscriptions need the low level server

Here the convenient API runs out. FastMCP gives you decorators for tools, prompts and resources, and nothing for subscribe and unsubscribe. You reach past it.

low\_level\_server = mcp.\_mcp\_server

subscribers = {

"notes://all": \[\],

"tasks://all": \[\],

}

@low\_level\_server.subscribe\_resource()

async def on\_subscribe(uri):

client\_session = low\_level\_server.request\_context.session

subscribers\[str(uri)\].append(client\_session)

print(f"\[server\] a client subscribed to {uri}")

@low\_level\_server.unsubscribe\_resource()

async def on\_unsubscribe(uri):

client\_session = low\_level\_server.request\_context.session

subscribers\[str(uri)\].remove(client\_session)

print(f"\[server\] a client unsubscribed from {uri}")

mcp.\_mcp\_server the low level server FastMCP wraps

FastMCP gives you: @mcp.tool @mcp.prompt @mcp.resource

it does not give you: subscribe, unsubscribe

so you use the server underneath

The subscriber list is a dictionary from URI to the client sessions watching it. Here it is in memory; in a real server it would be a table, and the session detail would be whatever you need to reach that client later.

**AN UNDERSCORE IS A WARNING**

mcp.\_mcp\_server is a private attribute. It works, it is how this is done today, and it is not part of the public API, so a future version can move it. Keep that in mind if you build on it.

# 13 Telling the subscribers

async def tell\_subscribers(uri):

print(f"\[server\] {uri} changed, telling "

f"{len(subscribers\[uri\])} subscriber(s)")

for client\_session in subscribers\[uri\]:

\# sends "notifications/resources/updated" to that client

await client\_session.send\_resource\_updated(uri)

And the tools that change the data call it.

@mcp.tool

async def add\_note(text: str) -\> str:

"""Save a new note."""

notes.append(text)

await tell\_subscribers("notes://all")

return f"Saved {text}"

@mcp.tool

async def add\_task(text: str) -\> str:

"""Save a new task."""

tasks.append(text)

\# the tasks changed, so tell everyone who subscribed to tasks://all

await tell\_subscribers("tasks://all")

return f"Saved: {text}"

add\_note -\> notes.append -\> tell\_subscribers("notes://all")

\|

for each subscriber:

send\_resource\_updated(uri)

Nothing is automatic. MCP does not watch your data; you tell it when something changed. A tool is used here because these lists have no other way to change, but the point made in class is that the update can come from anywhere. What matters is that something calls tell\_subscribers .

Note also what the notification contains: the URI, and nothing else. The client is told that something changed, not what it changed to. If it wants the new value it reads the resource.

# 14 The client side: a message handler

For the client to hear notifications it has to register a handler when the connection is created.

from mcp.types import ResourceUpdatedNotification, ServerNotification

async def on\_server\_message(message):

if (isinstance(message, ServerNotification)

and isinstance(message.root, ResourceUpdatedNotification)):

print(" \>\>\> SERVER SAYS:", message.root.params.uri, "was updated!")

client = MultiServerMCPClient({

"notes": {

"transport": "streamable\_http",

"url": "http://127.0.0.1:8000/mcp",

"session\_kwargs": {"message\_handler": on\_server\_message},

}

})

session\_kwargs passed through to the session

message\_handler the key name is fixed

on\_server\_message your function, name it what you like

It is a callback: the server pushes, this runs. The two isinstance checks are there because the handler receives every server message, and you only want resource updates.

# 15 Watching subscriptions work

async def subscribe\_unsubscribe():

async with client.session("notes") as session:

await session.subscribe\_resource("notes://all")

await session.call\_tool("add\_note", {"text": "Learn subscriptions"})

await asyncio.sleep(5)

await session.call\_tool("add\_task", {"text": "Learn subscriptions"})

await asyncio.sleep(5)

result = await session.read\_resource("tasks://all")

print("New tasks:\\n" + result.contents\[0\].text)

await session.unsubscribe\_resource("notes://all")

await session.call\_tool("add\_note",

{"text": "Nobody is told about this one"})

await asyncio.sleep(1)

subscribe to notes://all

add\_note -\> SERVER SAYS: notes://all was updated

add\_task -\> (silence: not subscribed to tasks://all)

read tasks -\> the new task is there anyway

unsubscribe from notes://all

add\_note -\> (silence: no longer subscribed)

Three results in one run, and together they make the point. You are told about what you subscribed to. You are not told about what you did not. And not being told does not mean nothing happened: the task was added, and reading the resource shows it.

The sleep calls are there so the notification arrives before the next print, which makes the ordering visible on screen. They are a demonstration device, not part of the mechanism.

**WHAT WENT WRONG LIVE, WHICH IS WORTH KNOWING** **A typo stopped the notifications.** Several minutes went into wondering why nothing arrived, and the cause was a misspelling, not the protocol. Worth remembering because a subscription that does not fire looks identical to one that is not working.

**Subscribing twice errors.** Running the client again without restarting the server tried to subscribe an already subscribed session. The `subscribers` dictionary here does not check for duplicates, and `remove` on a missing entry would fail the same way. Real code should guard both. **An SSE writer error appeared and was left unresolved.** It was noted on screen, deliberately not chased during the class, and flagged as something to look at later. Honest, and the right call during a session.

## 16 A2A: the problem

Everything built in this course so far has one thing in common, and it is easy to miss until it is pointed out.

```
you wrote the agent
you wrote the sub agents
you wrote the toolsyou chose the model
you decided the flow
every piece was yours
```

Now suppose your travel planner knows nothing about hotels, and the hotel agent belongs to another company. You did not write it, you cannot see inside it, and it may not even be Python.

```
travel agent  (yours)|
|  ???v
hotel agent   (someone else's)
```

The analogy used: to book time with someone, you do not call their receptionist. You call their agent, which knows what they offer and what they do not, and your agent talks to theirs.

A2A is Google's protocol for that conversation. It was released in 2025.

## 17 Why not just use MCP

The obvious objection, and it was put to the class before the answer. If the other company exposes an MCP server, your model can call its tools directly. So why another protocol?

Two answers came out, and the second one is the real argument.

**One: abstraction.** With MCP you see their tools and call them. With A2A you see what their agent can do, and their agent decides how. They are free to change their tools, their prompts and their internals without breaking you.

**Two, and this is the important one: whose model is doing the thinking.**

```
with MCP:
YOUR model reads THEIR tool descriptions
and decides how to call them
their docstrings, their naming, their conventions,
written by a team that never met you
more room to get it wrong
with A2A:
your model talks to THEIR agent in plain language
their model, tuned for their system, picks their tools
each model works on what it knows
```

The reasoning given: you know your own system. You know the chunk size that works, the `k` value, the retriever, the phrasing your prompts need. You know none of that about theirs. Asking your model to drive their tools well is asking it to do a job it has no information for, and that is where hallucination comes from.

**THE ONE LINE VERSION**

MCP connects an agent to tools. A2A connects an agent to another agent. With MCP your model has to be good at their system; with A2A their model is, and yours only has to ask clearly.

## 18 The agent card

Before two agents can work together they need a handshake, and the analogy used for it is a business card.

meeting someone, you need three things:

who are you -\> name

what do you do -\> skills

how do I reach you -\> server

an agent card is those three things as JSON

The card is public. Any agent can fetch it, read what this agent offers, and decide whether it is worth talking to. A skill is roughly a tool, but the word is deliberately different: you are advertising a capability, not exposing a function.

Also in the handshake: what message formats the agent accepts and returns, so a caller knows whether to send plain text or JSON and what shape the answer will take.

# 19 The card in code

agent\_card = AgentCard(

name="Weather Agent",

description="Tells you the current weather in a city.",

version="1.0.0",

supported\_interfaces=\[AgentInterface(

url="http://127.0.0.1:9001",

protocol\_binding="JSONRPC",

protocol\_version="1.0",

)\],

capabilities=AgentCapabilities(streaming=True),

default\_input\_modes=\["text/plain"\],

default\_output\_modes=\["text/plain"\],

skills=\[AgentSkill(

id="get\_weather",

name="Get weather",

description="Weather for a city.",

tags=\["weather"\],

)\],

)

| **Field** | **What it says** |
| --- | --- |
| `name` , `description` , `version` | Who this agent is |
| `supported_interfaces` | Where to reach it, over what protocol. JSON-RPC, the same one MCP uses |
| `capabilities` | What it can do beyond its skills. Here, streaming: it can send progress updates |
| `default_input_modes` , `default_output_modes` | What it accepts and returns. Plain text here |
| `skills` | What it can actually do, each with an id, name, description and tags |

Capabilities and skills are different things and the distinction is easy to blur. A skill is a job it does. A capability is a property of how it communicates.

## 20 The AgentExecutor

The card advertises. The executor does the work. This is the class A2A calls when a message arrives.

class WeatherAgentExecutor(AgentExecutor):

async def execute(self, context, event\_queue):

question = context.get\_user\_input()

task = new\_task\_from\_user\_message(context.message)

await event\_queue.enqueue\_event(task)

updater = TaskUpdater(event\_queue, task.id, task.context\_id)

await updater.start\_work() # task state: WORKING

result = await graph.ainvoke({"messages": \[HumanMessage(question)\]})

answer = result\["messages"\]\[-1\].content

await updater.add\_artifact(\[new\_text\_part(answer)\])

await updater.complete() # task state: COMPLETED

async def cancel(self, context, event\_queue):

"""Called by A2A to stop a task. We don't support it."""

raise NotImplementedError

get\_user\_input the question the other agent sent

new\_task\_from\_user\_... wrap it as a task

enqueue\_event put the task on the queue

TaskUpdater the handle for progress updates

start\_work -\> WORKING

graph.ainvoke YOUR agent runs. this is the only

line that is actually about weather

add\_artifact the answer

complete -\> COMPLETED

**ONE LINE OF YOUR OWN, EIGHT LINES OF WRAPPER**

Look at how little of that function is about the agent. Everything else is A2A bookkeeping: make a task, announce it, say you have started, hand back an artifact, say you are done. That is the shape to internalise. A2A does not change how you build an agent. It wraps one you already built so another agent can reach it, and the task states are what let the caller follow along.

cancel is abstract, so it has to be implemented. Raising NotImplementedError is a legitimate answer: this agent does not support stopping a task, and a caller that tries will be told so.

# 21 Serving the agent

handler = DefaultRequestHandler(

agent\_executor=WeatherAgentExecutor(),

task\_store=InMemoryTaskStore(),

agent\_card=agent\_card,

)

card\_routes = create\_agent\_card\_routes(agent\_card)

message\_routes = create\_jsonrpc\_routes(handler, rpc\_url="/")

app = Starlette(routes=card\_routes + message\_routes)

if \_\_name\_\_ == "\_\_main\_\_":

uvicorn.run(app, host="127.0.0.1", port=9001)

| **Piece** | **Job** |
| --- | --- |
| DefaultRequestHandler | Understands A2A requests and calls your executor. You write none of this |
| InMemoryTaskStore | Where task state lives. Needed because streaming means tasks have state. Lost on restart |
| create\_agent\_card\_routes | Serves the card |
| create\_jsonrpc\_routes | Serves the message endpoint |
| Starlette and uvicorn | An ordinary web application. Nothing AI specific |

the card is always at a fixed path:

http://127.0.0.1:9001/.well-known/agent-card.json

.well-known and agent-card.json are the same for every

A2A agent in the world. that is how discovery works.

That fixed path is the whole discovery story. Give a client a base URL and it knows where to look.

# 22 The same wrapper, a different framework inside

The hotel agent makes the point that matters most about A2A. Its card, its executor and its serving code are the same shape as the weather agent's. What is inside is not.

@tool("find\_hotels")

def find\_hotels(city: str) -\> str:

"""Find hotels in a city, with their price per night."""

hotels = {

"paris": "Hotel Lumiere ($180/night), Seine Stay ($120/night)",

"tokyo": "Sakura Inn ($150/night), Shibuya Pods ($60/night)",

...

}

return hotels.get(city.lower(), "No hotels found in this city.")

hotel\_agent = Agent(

role="Hotel Agent",

goal="Find hotels for travellers.",

backstory="You know hotels. Always use the find\_hotels tool.",

tools=\[find\_hotels\],

llm="gpt-4o-mini",

)

weather agent LangGraph port 9001

hotel agent CrewAI port 9002

travel agent LangGraph the client

different frameworks. same protocol. they talk.

Inside its execute , the hotel agent builds a CrewAI Task and Crew and runs it, where the weather agent called graph.ainvoke . Everything around that line is identical.

**THIS IS THE WHOLE CLAIM**

A2A does not give you a new way to build agents. It says: you built one in CrewAI, good; you built one in LangGraph, good; here is how they talk. Google ADK or anything that comes next would slot in the same way.

The only dependency the two sides share is the A2A SDK. Nothing else about their stacks has to match, including the model each one uses.

# 23 The travel agent: the client side

The caller. One function does the A2A part, and two tools wrap it.

async def send\_a2a\_message(url, question):

"""Send a question to the A2A agent at url and return its answer."""

async with httpx.AsyncClient(timeout=60) as http:

card = await A2ACardResolver(http, url).get\_agent\_card()

print(f"\\n --\> asking {card.name}: {question}")

client = await create\_client(card, ClientConfig(httpx\_client=http))

message = new\_text\_message(question, role=Role.ROLE\_USER)

answer = ""

async for event in client.send\_message(

SendMessageRequest(message=message)):

if event.HasField("artifact\_update"):

answer = get\_artifact\_text(event.artifact\_update.artifact)

print(f" \<-- {card.name}: {answer}")

return answer

httpx.AsyncClient an ordinary HTTP client

A2ACardResolver fetch the card: the handshake

create\_client build a client FROM the card

new\_text\_message wrap the question

send\_message send it, get a stream of events

artifact\_update the one event that carries the answer

Notice that the client is created _from the card_. The card says where the agent is and how it speaks, so the client configures itself from what it was told. That is why the handshake comes first.

```
@tool
async def ask_weather_agent(question: str) -> str:
"""Ask the Weather Agent a question about the weather in a city."""
return await send_a2a_message("http://127.0.0.1:9001", question)
@tool
async def ask_hotel_agent(question: str) -> str:
"""Ask the Hotel Agent a question about hotels in a city."""
return await send_a2a_message("http://127.0.0.1:9002", question)
```

And there is the pattern from session 26 again, one level up: a remote agent wrapped as a tool. The travel agent is an ordinary LangGraph agent whose two tools happen to reach other agents over the network.

# 24 The one line that stops hallucination

```
system_prompt = SystemMessage(
"You are a travel agent. You don't know the weather or hotels yourself. "
"Always ask the other agents with your tools."
)
```

Flagged as very important, and from experience: without it the travel agent answers from the model's own knowledge and never calls anyone. A lot of issues were traced to its absence.

```
without it:  "Paris is usually mild in December..."
(invented. no agent was asked.)
with it:     --> asking Weather Agent: ...
<-- Weather Agent: 18C, light rain
```

This is the same lesson as the to do middleware in session 26 and the tool prompts in session 29. Giving a model a capability does not make it use one. If the whole point is that it must not answer from memory, say so.

# 25 What comes back: the event stream

Printing every event rather than only the artifact shows what streaming actually produces.

```
task state: SUBMITTED      the task was accepted
status update: WORKING     from updater.start_work()
artifact update            the answer. this is the one you wantstatus update: COMPLETED   from updater.complete()
```

Four events for one question. The client filters for `artifact_update` because that is the one carrying the answer, and the others are progress you can show or ignore.

This is the `capabilities=AgentCapabilities(streaming=True)` on the card paying off. Set it to False and you would get the result without the commentary. With it, a long running agent can tell a caller what it is doing.

Running all three agents and asking three questions, the last of which needs both, the travel agent calls the weather agent for Goa, the hotel agent for Goa, and combines the two answers. Nothing in the travel agent knows how either one works.

## 26 Errors you will meet

| **Symptom** | **Cause** | **Fix** |
| --- | --- | --- |
| Imports break in a fresh project | The project is named after a library it depends on | Rename it. `mcp_project` , not `mcp` |
| `client.get_prompts()` does not exist | Listing is only on the session | `async with client.session(...)` then `list_prompts()` |
| A resource template is missing from the list | `get_resources()` returns static ones only | `session.list_resource_templates()` |
| A resource prints as an object | You printed the response, not the text | `.as_string()` , or `result.contents[0].text` |
| Subscribed, but no notification arrives | Often a typo in a name or URI. This happened live | Check both sides spell the URI identically |
| Notifications arrive but nothing prints | No `message_handler` | `session_kwargs={"message_handler":...}` ; the key name is fixed |
| Error on a second run of the client | That session is already subscribed | Restart the server, or guard against duplicates in your subscriber list |
| A2A client cannot find the agent | The agent is not running, or the port is wrong | Start the remote agents first. Check `/.well-known/agent-card.json` in a browser |
| The travel agent answers without calling anyone | No system prompt forbidding it | Tell it explicitly that it does not know, and must use its tools |
| No artifact in the event stream | The executor never called `add_artifact` | Add the artifact before `complete()` |
| Task state is lost after a restart | `InMemoryTaskStore` | Expected. Use a persistent store for anything real |
| Calling `cancel` raises | It is deliberately not implemented | Implement it if your agent can genuinely stop work |

## 27 Questions from the class

- **Why is listing only available on a session?** No good reason was found. It is simply how the client API is shaped today.
- **What is the point of server side prompts?** The server author knows how to phrase requests against their own system, and can hand that to clients.

<div></div>

- **Can a hacker use a server's prompts?** If the security is weak, yes. Treat a server you do not own as untrusted.
- **How are resources different from tools?** A tool performs an operation; a resource is content you read. Noun and verb.
- **Can a resource template be read without a session?** Reading one, yes. Listing the templates, no.
- **What is the difference between a URL and a URI?** A URL is the full address; a URI is the identifier, here the scheme and path.
- **Why the low level server?** FastMCP has no decorator for subscribe and unsubscribe, so you use the server it wraps.
- **Can a resource be updated other than by a tool?** Yes, from anywhere. A tool was used because these lists had no other source. What matters is calling `tell_subscribers` .
- **Could A2A be done with MCP?** Partly, but you lose the abstraction, and your model ends up driving another team's tools without knowing their system.
- **Who created A2A?** Google, in 2025.
- **Can agents built with different frameworks talk?** Yes. The demo used LangGraph and CrewAI. Google ADK or anything else would work the same.
- **Can A2A carry images and video?** Yes, through the input and output modes. The demo used plain text only.
- **Can authentication and authorisation be added?** Yes, and that is the next session.
- **Why use a different model for a reviewer agent?** The same reason you do not review your own code. A model that wrote something is poorly placed to find its mistakes, so a second agent should use a different model.
- **How do you monitor agent to agent communication?** Evaluation and tracing tooling. That is the next session as well.
- **Why is there a** @`tool` **decorator on a function no model calls?** Leftover habit. If you call the function directly from your own code, the decorator and the docstring are not needed.

## 28 Key takeaways and official links

- **An MCP server offers three things:** tools, prompts and resources. Most people only ever use tools.
- **A prompt is a template that lives on the server,** so a client gets the author's phrasing instead of inventing its own.
- **Fetching one works on the client; listing needs a session.** True for prompts and for resource templates.
- **A resource is content at a URI,** and a template takes a parameter like a path variable.
- **Tools do, resources are.** Only resources can be subscribed to.
- **Subscriptions use the low level server** behind FastMCP, and nothing is automatic: your code calls `tell_subscribers` .
- **A notification carries the URI, not the new value.** Read the resource if you want the content.

<div></div>

- **The client needs a** `message_handler` in `session_kwargs` to hear anything.
- **A2A connects agents; MCP connects an agent to tools.**
- **The real argument for A2A:** their model knows their system, yours knows yours. Neither has to drive the other's tools.
- **An agent card is name, skills and server,** served at the fixed path `/.well-known/agent-card.json` .
- **An** `AgentExecutor` **wraps an agent you already built.** One line of your own, surrounded by task bookkeeping.
- **The framework inside does not matter.** LangGraph and CrewAI agents talk to each other through the same protocol.
- **A client builds itself from the card,** which is why the handshake comes first.
- **Tell the calling agent it does not know anything.** Without that line it answers from memory and never calls out.
- **With streaming on, one question yields four events.** `artifact_update` is the answer; the rest is progress.

### Official links

| **What** | **Link** |
| --- | --- |
| Model Context Protocol | [modelcontextprotocol.io](https://modelcontextprotocol.io/) |
| MCP prompts | [modelcontextprotocol.io/docs/concepts/prompts](https://modelcontextprotocol.io/docs/concepts/prompts) |
| MCP resources | [modelcontextprotocol.io/docs/concepts/resources](https://modelcontextprotocol.io/docs/concepts/resources) |
| FastMCP | [gofastmcp.com](https://gofastmcp.com/) |
| langchain-mcp-adapters | [github.com/langchain-ai/langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) |
| A2A protocol | [a2a-protocol.org](https://a2a-protocol.org/) |
| A2A Python SDK | [github.com/a2aproject/a2a-python](https://github.com/a2aproject/a2a-python) |
| Starlette | [starlette.io](https://www.starlette.io/) |
| Course repository | [github.com/telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) |

**BEFORE NEXT CLASS** For the MCP half, run `client.py` four times, uncommenting a different demo in `main()` each time. The subscription one is the only one worth running twice, once as written and once with the subscribe line removed, so you see the silence.

For the A2A half, the advice given in class is right: type it out yourself once. Three terminals, the two remote agents first. Then try two changes. Remove the system prompt from the travel agent and watch it answer from memory. And print every event instead of filtering for `artifact_update` , so you have seen the task states go past.

Then the real exercise: take any agent you built in the CrewAI block and wrap it in an `AgentExecutor` so the travel agent can call it. If you can do that, you have understood the session. Next session adds authentication and authorisation to A2A, and then LangSmith for tracing and evaluating everything built in this course.

Telusko \| Agentic AI Engineering with Python. Notes for Session 33, recorded 19 December 2026.
