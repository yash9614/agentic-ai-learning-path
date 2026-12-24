# TELUSKO Agentic AI with Python - Part 34

Authentication and authorisation for A2A agents, and observability with LangSmith

**WHAT THIS SESSION IS**

Run on 20 December 2026, and two halves again. The first finishes A2A by adding the thing the last session deliberately left out: an agent that checks who is calling and what they are allowed to do. The second is LangSmith, which answers a question the whole course has been building towards: when an AI application misbehaves, how do you find out where?

The second half is deliberately an overview rather than a deep dive. LangSmith is large enough to be a course of its own, and what is covered here is tracing in detail, monitoring in outline, and a look at the playground, evaluators and alerts.

**A note on the code.** The A2A auth project is in the course repository under ` AI Evaluation  `&`  LangSmith 20-12-2026 ` , in `a2a_auth_project` , and every listing from the first half has been checked against it. The LangSmith half was demonstrated with small throwaway programs generated live and was not published, so that part is described rather than quoted.

**CONTENTS**

1. [Authentication and authorisation, separated](#1-authentication-and-authorisation-separated)
2. [The API keys file](#1-authentication-and-authorisation-separated)
3. [Scopes on the skills](#3-scopes-on-the-skills)
4. [Two lines that mean different things](#4-two-lines-that-mean-different-things)
5. [Checking the key](#5-checking-the-key)
6. [Returning a 401](#6-returning-a-401)
7. [The card stays public](#7-the-card-stays-public)
8. [Checking the scope in the executor](#7-the-card-stays-public)
9. [Wiring the middleware](#9-wiring-the-middleware)

10. [The client reads the rules first](#10-the-client-reads-the-rules-first)
11. [Five calls, five outcomes](#11-five-calls-five-outcomes)
12. [What this example does not check](#11-five-calls-five-outcomes)
13. [Why observability](#13-why-observability)
14. [The cost argument](#13-why-observability)
15. [Where is it going wrong](#15-where-is-it-going-wrong)
16. [Project, trace, run](#16-project-trace-run)
17. [Switching it on](#16-project-trace-run)
18. [Reading a trace](#18-reading-a-trace)

<div></div>

19. [A RAG pipeline, step by step](#19-a-rag-pipeline-step-by-step)
20. [Errors show up too](#20-errors-show-up-too)
21. [Monitoring](#20-errors-show-up-too)
22. [P50 and P99](#22-p50-and-p99)
23. [Alerts](#22-p50-and-p99)
24. [The playground](#24-the-playground)
25. [Evaluators, prompts and sharing](#24-the-playground)
26. [What goes to LangSmith](#26-what-goes-to-langsmith)
27. [Errors you will meet](#27-errors-you-will-meet)
28. [Questions from the class](#27-errors-you-will-meet)
29. [Key takeaways and official links](#29-key-takeaways-and-official-links)

## 1 Authentication and authorisation, separated

The agents from the last session answered anyone who asked. That is fine for a demo and unacceptable for anything real, particularly once an agent can spend money.

```
authentication   who are you?
an API key in a header
authorisation    what are you allowed to do?
scopes attached to that key
two different questions, answered in two
different places in this project
```

The example is a hotel agent with two skills. Searching is harmless. Booking is not. Two clients exist: one that may only search, and one that may search and book.

Worth noting up front: none of this is A2A machinery. The authentication is Starlette's, the same way it would be in any web application. A2A's part is advertising the rules on the card so a caller can read them.

## 2 The API keys file

```
{
"989e0ff3ae838d147863a6c0f3a02e14e43cd172dff0d1012695d57c2b5e49a9": {
"client": "travel-reader",
"scopes": ["hotels:search"]
},
"72141c471ea10a67176096c3648d7a897e438622db58b2efcf6e33a4f7c87e64": {
"client": "travel-booker",
"scopes": ["hotels:search", "hotels:book"]
}
}
```

**THE KEYS ARE NOT IN THE FILE**

Those long strings are SHA-256 hashes, not the keys themselves. The server hashes an incoming key and looks up the result, so the file never contains anything that could be used to call the agent. That is how password and API key storage is supposed to work, and it is the same content hashing idea from session 30 used for a different purpose. Someone who reads this file learns which clients exist and what they may do, and cannot impersonate either.

```
hotels:search     entity : operation
hotels:book
the standard shape. more operations would be
hotels:add, rooms:remove, and so on.
```

The entity and operation convention was called out as the standard way of writing scopes, and it is: the same shape appears in OAuth, in cloud IAM policies and in the MCP work from earlier in the course.

# 3 Scopes on the skills

```
def needs_scope(scope):
"""Return the card entry that says "this skill needs an API key
with this scope"."""
return [SecurityRequirement(schemes={"apiKey": StringList(list=[scope])})]
```

skills=\[

AgentSkill(

id="search\_hotels",

name="Search hotels",

description="Hotels in a city.",

tags=\["hotels"\],

security\_requirements=needs\_scope(SEARCH\_SCOPE),

),

AgentSkill(

id="book\_hotel",

name="Book hotel",

description="Book a hotel. Messages start with 'book'.",

tags=\["hotels"\],

security\_requirements=needs\_scope(BOOK\_SCOPE),

),

\],

Each skill declares the scope it needs, and that declaration is on the card, which is public. A client can read the rules before it has a key.

skill: search\_hotels needs hotels:search

skill: book\_hotel needs hotels:book

printed by the client straight from the card,

before any authenticated call is made

The helper function exists only so the nested structure is written once. There is no logic in it.

# 4 Two lines that mean different things

This confused the class, was asked about, and the distinction is genuinely worth the time.

```
# describes a way to log in
security_schemes={
"apiKey": SecurityScheme(
api_key_security_scheme=APIKeySecurityScheme(
location="header", name=API_KEY_HEADER))
},
# makes it REQUIRED for every call
security_requirements=[SecurityRequirement(schemes={"apiKey": StringList()})],
```

| **Line** | **What it says** |
| --- | --- |
| `security_schemes` | "Here is a way to authenticate: an API key, in a header, called `X-API-Key` ." A description, nothing more |
| `security_requirements` | "And you must use it." This is what makes the key mandatory |

A scheme on its own is an offer. The requirement is what turns it into a rule. Note the empty `StringList()` at the agent level: a key is needed just to talk to this agent, with no particular scope. The per skill scopes are added on top.

# 5 Checking the key

class ApiKeyBackend(AuthenticationBackend):

"""Turns the X-API-Key header into a user (client name) and scopes."""

async def authenticate(self, conn):

if conn.url.path in PUBLIC\_PATHS:

return None

api\_key = conn.headers.get(API\_KEY\_HEADER)

if not api\_key:

raise AuthenticationError("missing API key")

entry = API\_KEYS.get(hashlib.sha256(api\_key.encode()).hexdigest())

if entry is None:

raise AuthenticationError("invalid API key")

return AuthCredentials(entry\["scopes"\]), SimpleUser(entry\["client"\])

is this a public path? -\> let it through

is there a key? -\> no: "missing API key"

does the hash match? -\> no: "invalid API key"

otherwise -\> return the scopes and the client name

Four steps, and the same four you would write for any web application. The class was told as much, and it is true: AuthenticationBackend , AuthenticationError , AuthCredentials and SimpleUser all come from Starlette, not from A2A.

Note that the two failures are distinguished. A missing key and a wrong key both end in a 401, but the message differs, which is useful when debugging a client.

# 6 Returning a 401

def unauthorized(conn, error):

"""Build the HTTP 401 answer for a failed login."""

return JSONResponse(

{"error": str(error)},

status\_code=401,

headers={"WWW-Authenticate": f'ApiKey header="{API\_KEY\_HEADER}"'},

)

Whatever `AuthenticationError` was raised becomes the body of a 401. The `WWW-Authenticate` header tells the caller how it should have authenticated, which is the correct thing to send with a 401.

## 7 The card stays public

```
PUBLIC_PATHS = {"/.well-known/agent-card.json"}
```

One path is exempt, and it has to be.

```
if the card needed a key:
a client cannot read the rules
until it has a key
but it does not know what key to ask for
because that is written on the card
so the card is public, always.
```

This is the handshake from the last session doing real work. The card says "you need an `X-API-Key` header, and booking needs the `hotels:book` scope", and a caller reads that before it tries anything.

## 8 Checking the scope in the executor

Authentication happened in the middleware, before the executor ran. By the time `execute` is called, the caller is known. What remains is authorisation.

async def execute(self, context, event\_queue):

question = context.get\_user\_input()

client = context.call\_context.user.user\_name

scopes = context.call\_context.state\["auth"\].scopes

task = new\_task\_from\_user\_message(context.message)

await event\_queue.enqueue\_event(task)

updater = TaskUpdater(event\_queue, task.id, task.context\_id)

is\_booking = question.strip().lower().startswith("book")

needed\_scope = BOOK\_SCOPE if is\_booking else SEARCH\_SCOPE

if needed\_scope not in scopes:

reason = new\_text\_message(

f"Not allowed: this needs the '{needed\_scope}' scope.",

task\_id=task.id, context\_id=task.context\_id)

await updater.reject(reason) # task state: REJECTED

return

await updater.start\_work()

...

context.call\_context.user.user\_name who

context.call\_context.state\["auth"\].scopes what they may do

both put there by the middleware

**REJECT, NOT FAIL**

updater.reject() ends the task in REJECTED state rather than throwing an error. The caller gets a clean answer saying which scope was missing, instead of a stack trace or a timeout. That matters because the caller is another agent. A clear rejection is something its model can act on; an exception is not.

The booking test is deliberately crude: a message starting with the word _book_ is a booking request. It was flagged as weak in class, and it is. In a real agent the classification would come from the model or from a structured request.

# 9 Wiring the middleware

app = Starlette(

routes=create\_agent\_card\_routes(agent\_card)

\+ create\_jsonrpc\_routes(handler, rpc\_url="/")

)

app.add\_middleware(AuthenticationMiddleware,

backend=ApiKeyBackend(),

on\_error=unauthorized)

One extra line compared with the last session's agent. Everything else, the handler, the task store, the routes, is unchanged.

request

\|

AuthenticationMiddleware -\> 401 if the key is bad

\| (the executor never runs)

JSON-RPC route

\|

DefaultRequestHandler

\|

HotelAgentExecutor.execute -\> REJECTED if the scope is missing

A question in class was why an unauthorised call never reached a particular line: because the middleware runs first and returns the 401 before any of the executor's code is touched.

# 10 The client reads the rules first

The travel agent fetches the card, finds which header to use, and checks it can satisfy the requirement before sending anything.

fetch /.well-known/agent-card.json (no key needed)

print the skills and the scopes each one needs

find the header name from security\_schemes

if there is no header-based scheme: raise, we cannot call this agent

then send the real request with that header set

Discovering the header name from the card rather than hard coding `X-API-Key` is the point. The client works against any agent that advertises a header based key scheme, whatever the header is called.

## 11 Five calls, five outcomes

The client runs the same request five ways, which is the clearest part of the demonstration.

| **Call** | **Result** | **Stopped by** |
| --- | --- | --- |
| No key | 401, _missing API key_ | Middleware |
| Wrong key | 401, _invalid API key_ | Middleware |
| Reader key, search | Answered | Nothing |
| Reader key, book | _Not allowed: this needs the 'hotels:book' scope_, task REJECTED | The executor |
| Booker key, book | Answered | Nothing |

```
calls 1 and 2 die in the middleware   (authentication)
call 4 dies in the executor           (authorisation)
different failures, different places, different messages
```

Running those five in a row is worth doing yourself. Seeing the fourth one fail differently from the first two is what makes the two concepts stop being words.

## 12 What this example does not check

Tested live, and worth recording honestly: a client identifying itself as the reader, but sending the booker's key, can book.

```
the executor checks:   scopes
the executor ignores:  client
the key decides everything. the name the caller
uses for itself is not verified against it.
```

That is correct behaviour for a key based scheme, since the key is the credential and the name is just a label. But the code does read `context.call_context.user.user_name` and then never uses it, and if you wanted the client identity to matter you would have to check it yourself.

The point made in class stands: scopes are the standard mechanism, the client name is extra, and here the logic is deliberately thin.

**TWO THINGS TO ADD BEFORE THIS IS REAL** Keys in this project come from a JSON file. In production they come from a database or a secrets manager, and often it is a JWT rather than a bare key, which carries the scopes signed inside it. That was mentioned and deliberately skipped to keep the example readable.

And the booking check is string matching. Anything built on this should classify the request properly rather than looking at the first word.

## 13 Why observability

The second half starts from a position, and it is a fair one. After this course you can build almost anything: RAG, MCP, graphs, agents, multi agent systems, A2A. So what is the remaining bottleneck?

```
ordinary code      deterministic
you know the four places it can break
you put logs there
an LLM             not deterministic
it can go wrong anywhere
and logging everywhere makes itharder to find, not easier
```

In a web application you control the logic, so you know where to look. With a model in the middle you do not. And in production, a model that hallucinates costs customers and business, which is a different kind of problem from a bug.

## 14 The cost argument

The example given was a leave policy chatbot, and it is the one that makes the case concrete.

```
one request to the LLM       $0.05
then: k = 4 chunks retrieved
a retry loop when the answer is unsatisfactorymax steps not capped
one request now               $0.50
multiply by number of usersmultiply by usage per user
```

A tenfold change in unit cost, caused by design decisions that each looked reasonable. And you have to quote a price to a client or a manager before you know any of this.

The same argument applies to tokens rather than money if you are on a plan with a limit. Either way, the question is the same: what is one request actually costing, and why?

**THE HONEST VERSION OF THE PROBLEM** You cannot estimate what you cannot measure. Retries, chunk counts, tool loops and agent steps all multiply, and none of them are visible from the outside. Observability is how the estimate stops being a guess.

## 15 Where is it going wrong

The second motivation, drawn on screen as a growing message list.

```
turn 1   human                      -> 1 messageturn 2   human, ai, human           -> 3 messages
turn 3   ... 5 messagesturn 4   ... 7 messages
plus system messages, tool messages, retrieved context
it hallucinates. where?the system prompt?
the retrieved chunks?a tool result?
the accumulated history?
```

And for a RAG pipeline specifically: the model can hallucinate, the retriever can be slow, the retriever can return the wrong chunks, the context can be assembled badly. From outside, all four look like one wrong answer.

You can log the request and the response. What you cannot easily log is what the retriever returned, how the context was built, and what the model was actually sent.

## 16 Project, trace, run

Three words, and the whole LangSmith model fits in them.

| **Term** | **What it is** |
| --- | --- |
| Project | Your application. One project per application, named by you |
| Trace | One execution. One `invoke` , start to finish |
| Run | One component inside a trace: the prompt template, the retriever, the model call, the parser, a tool, an agent, a node |

```
project
trace 1      one invoke
run: chat prompt template      input, output, timerun: vector retriever          input, output, time
run: format documents
run: chat model                tokens, cost, time
run: output parsertrace 2
trace 3
```

Every run records what went in, what came out, how long it took, and for model calls the tokens and the cost. That is the answer to both questions from the last two sections.

## 17 Switching it on

The part that sounds too good and is accurate: you change no code.

```
# .env
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.comLANGSMITH_API_KEY=...
import os
os.environ["LANGSMITH_PROJECT"] = "langchain-one-simple-call"
no new library in your project
no logger, no handler, no decorators
no change to your chains, graphs or agents
three environment variables and a project name
```

Sign in at `smith.langchain.com` , create an API key, put the variables in `.env` . The project appears in the dashboard the first time you run the program. The free tier is enough to follow along.

Setting `LANGSMITH_PROJECT` is worth doing per program. Without it everything lands in one default project and the traces from different applications mix.

## 18 Reading a trace

The first demo is a prompt template, a model and a parser, which produces a trace with one run per component.

chat prompt template

input {audience: "college student", topic: "LangChain"}

output "You are a teacher who explains topics to college

students. Explain LangChain."

time 0.00s

chat model

input that prompt

output the structured answer

time 2.14s

tokens in / out

cost calculated for you

output parser

input the model's output

output the final string

Clicking a run shows its input and output, the timing, and an attributes panel with the LangChain version, the SDK version, the platform and the Python version. The model name is picked up automatically, which is how cost is calculated without you configuring anything.

There is also a feedback control on each trace, where you can mark a response good or bad. Those scores accumulate and can be alerted on later.

# 19 A RAG pipeline, step by step

The example that shows why this is worth setting up. A RAG chain over a CSV of courses, with three questions, producing three traces.

trace: "What does the Generative AI with LangChain

course cover, and what is the price?" 2.67s

| run | key mapping | 0.47s |  |
| --- | --- | ---: | --- |
| run | vector retriever | 0.46s | -\> 3 documents |
| run | format documents | 0.00s |  |
| run | chat prompt template | 0.00s | -\> context + question |
| run | chat model | 2.14s |  |
| run | output parser | 0.00s |  |

Every intermediate step is inspectable. The retriever run shows which three chunks came back, each with its page content and its metadata including the source row. The prompt template run shows the assembled context with the question. The model run shows exactly what was sent.

**THIS IS THE THING YOU COULD NOT LOG YOURSELF**

Three chunks came back because `k` is 3, and the trace makes that visible without reading the code. If the answer were wrong you could see immediately whether the right chunks were retrieved, whether the context was assembled correctly, and whether the model ignored it.

And the timing splits out: 0.46s in the retriever, 2.14s in the model. If the request were slow you would know which half to work on.

A tool calling example behaves the same way, showing each tool call with its arguments and its return value, and the repeated model calls around them.

## 20 Errors show up too

An error was introduced deliberately by removing a step from the chain, and the trace recorded it: a validation error about the output not being a valid string, visible in the dashboard with the run that produced it.

```
a failed trace is still a trace
you see which run failed, and why
```

That matters for the monitoring view in the next section, where a count of errors is one of the first things on the screen.

## 21 Monitoring

Tracing answers questions about one execution. Monitoring answers questions about all of them, which is what you actually have in production: many calls from many users.

| **Chart** | **Tells you** |
| --- | --- |
| Trace count | How many runs, and how many failed |
| Latency | P50 and P99 |
| LLM calls | How many model calls the project made |
| Total cost | What it cost over the period |
| Tokens | Input and output, in total and per trace |
| Latency by tool | Median latency for each tool separately |

The time range is adjustable, from the last hour to the last seven days, which is how you find the point where something changed.

In the demo the total cost was around $0.00002, which is a useful reminder that these numbers are small for one user and a cheap model, and are not small multiplied by a user base.

## 22 P50 and P99

Explained because it comes up on the latency chart, and worth being precise about.

```
P50 = 2.159s    half the requests finish faster than this
P99 = 2.690s    99 out of 100 finish faster than this
P50 is the typical experience
P99 is the bad experience, and it is the one
users complain about
```

An average hides the tail. A P99 far above the P50 means a small number of requests are much slower than the rest, which is exactly the situation worth investigating.

In the demo they were close together, which was honestly described as not a real scenario: with one user and a handful of requests there is no tail to find.

## 23 Alerts

Monitoring is only useful if someone looks, so you can have it tell you instead.

```
alert on:   LLM cost
errors
feedback score
latency
deliver to: Slack, or another channel
so you hear about a cost spike before a user
complains about the bill
```

The feedback score is the same thumbs up or down you can attach to a trace, which means you can be alerted when quality drops as judged by people, not just when something breaks.

## 24 The playground

A side by side comparison of the same prompt against two models.

```
prompt: "Work as a coding assistant and teacher..."
question: "Why choose Python over Java for AI programs?"
output A   model 1
output B   model 2
same prompt, two answers, two styles, two speeds
```

The use case given is the practical one. Your application is built and tuned around one model. Before you switch, you need to know whether the new model still does what you need and still sounds the way your users expect. The playground is where you check that without touching your code.

A model name that no longer exists produced an error in the demo, which is itself a useful thing to have found in a playground rather than in production.

## 25 Evaluators, prompts and sharing

| **Feature** | **What it is for** |
| --- | --- |
| Evaluators | LLM as a judge: a model scores your outputs against criteria you set, with a reason for the score. A common way to test generated text |
| Prompts | Save prompts, with versions, so you can keep the one that works with a particular model |
| Datasets and experiments | Hold examples and run against them. Not demonstrated |
| Studio | Available for agents built in LangSmith, not for an external project |
| Sharing | A dashboard can be shared by link. Built for teams, not for one person |

Anything marked with a plus is on a paid tier. Tracing and the basic monitoring are on the free tier, which is enough to follow this session.

These, together with tracing and monitoring, are what people mean by LLM ops. The point was made that a proper treatment is a course of its own, and this session is an overview deliberately.

## 26 What goes to LangSmith

Raised in the chat twice, and the answer is straightforward and worth stating plainly.

```
whatever your application sends to the model,
LangSmith records.
prompts, retrieved documents, tool results,
the model's answers.
```

That is the deal with any monitoring service: to observe the data, it has to see the data. The answer given is the right one: handle it before it leaves, the same way you would anywhere else. Strip personal information, redact what should not go out, check documents before you pass them in.

If you did the context engineering session, this is the isolation pillar again: deciding what may leave your system is a design decision, not something a tool does for you.

**DECIDE THIS BEFORE YOU SWITCH TRACING ON**

Tracing is one environment variable, which makes it very easy to enable on an application handling real user data without thinking about it. Think about it first, particularly for anything with personal, financial or health information in it.

## 27 Errors you will meet

| **Symptom** | **Cause** | **Fix** |
| --- | --- | --- |
| 401 _missing API key_ | No header sent | Read the header name off the card and set it |
| 401 _invalid API key_ | The hash is not in the keys file | Check you are hashing with SHA-256 and comparing hex digests |
| Task comes back REJECTED | Authenticated, but the scope is missing | Expected. Use a key that has the scope |
| A client cannot read the card | The card path is not in `PUBLIC_PATHS` | It must be public, or nobody can discover the rules |
| Your 401 handler never runs | The middleware answered first | Expected. Authentication happens before the executor |
| The wrong client name still works | Only scopes are checked | Check `user_name` too if identity matters to you |
| Nothing appears in LangSmith | `LANGSMITH_TRACING` not true, or the key is wrong | Check the three variables are actually loaded |
| Traces land in the wrong project | No `LANGSMITH_PROJECT` | Set it per program |
| More traces than you expected | Each `invoke` is its own trace, and generated code often runs several | Check how many questions the program asks |
| The dashboard shows runs oddly grouped | A display glitch seen during the session | Refresh. It was noted live and not resolved |
| A playground model errors | That model name no longer exists | Pick a current model |

## 28 Questions from the class

- **Can the scopes come from a JWT instead of a file?** Yes. A file was used to keep the example simple; a database or a JWT is the real answer.
- **Why do we always have to send scopes?** Scopes are the standard way of expressing what a caller may do, and the same shape was used in the MCP work.

<div></div>

- **Is the scope format a convention?** Yes. `entity:operation` , and it extends naturally as you add operations.
- **Why did my 401 not come from the function I expected?** Because the middleware runs before the executor, so it answers first.
- **Can the client identity be checked as well as the scope?** Yes, add a check on `user_name` . This example does not.
- **Is LangSmith needed for a single agent?** Yes, if you care about latency. Some requests take much longer than others and you need to find them.
- **Does it check RAG accuracy?** You can see every retrieval step, and evaluators let a model judge the output.
- **Do we have to change our project to use it?** No. Environment variables only.
- **Is it like a general purpose observability tool?** Similar in spirit, and built specifically for LLM applications, which is where the token and cost accounting comes from.
- **Will sensitive data appear in LangSmith?** Yes, whatever you send to the model. Handle it before it leaves your application.
- **Can an error be seen in a trace?** Yes, with the run that failed.
- **Can a dashboard be shared?** Yes, by link. It is built for teams.
- **Are there alternatives?** Several exist. The advice given: you do not have to try them all, you have to know what works for you.

## 29 Key takeaways and official links

- **Authentication is who you are; authorisation is what you may do.** Middleware and executor, two different places.
- **Store hashes, not keys.** SHA-256 the incoming key and look up the digest.
- **Scopes go on the skills,** and the card advertises them.
- `security_schemes` **describes a way in;** `security_requirements` **makes it compulsory.**
- **The agent card must stay public,** or nobody can learn the rules.
- **Reject, do not fail.** Another agent can act on a clear rejection.
- **The authentication is Starlette's, not A2A's.** A2A's job is advertising the rules.
- **LLM applications are not deterministic,** so ordinary logging does not tell you where they went wrong.
- **Retries, chunk counts and tool loops multiply cost.** You cannot estimate what you cannot measure.
- **Project, trace, run.** One application, one execution, one component.
- **Tracing needs no code change,** only environment variables and a project name.
- **A trace shows every intermediate step:** the chunks retrieved, the context assembled, the exact prompt sent, the tokens and the cost.
- **Monitoring is the view across all executions:** errors, latency, cost, tokens, latency by tool.

<div></div>

- **P50 is typical, P99 is the complaint.**
- **Alerts on cost, errors, latency or feedback** mean you hear about it first.
- **Test a model swap in the playground** before changing your application.
- **Whatever you send to the model is visible in LangSmith.** Redact before it leaves.

### Official links

| **What** | **Link** |
| --- | --- |
| LangSmith | [smith.langchain.com](https://smith.langchain.com/) |
| LangSmith documentation | [docs.langchain.com/langsmith/home](https://docs.langchain.com/langsmith/home) |
| Tracing concepts | [docs.langchain.com/langsmith/observability-concepts](https://docs.langchain.com/langsmith/observability-concepts) |
| Evaluation | [docs.langchain.com/langsmith/evaluation-concepts](https://docs.langchain.com/langsmith/evaluation-concepts) |
| A2A protocol | [a2a-protocol.org](https://a2a-protocol.org/) |
| A2A Python SDK | [github.com/a2aproject/a2a-python](https://github.com/a2aproject/a2a-python) |
| Starlette authentication | [starlette.io/authentication](https://www.starlette.io/authentication/) |
| Course repository | [github.com/telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) |

**BEFORE NEXT CLASS**

Run the auth project and watch all five outcomes go past. Then change one thing: give the reader key the `hotels:book` scope in `api_keys.json` and watch the fourth call start succeeding. That is the clearest demonstration that the scopes, and nothing else, are doing the work.

For LangSmith, the homework set in class: add the three environment variables to one of your own agentic applications, the more complex the better, and run it. Then read the traces. Find which run takes the longest, how many model calls one question made, and what it cost. A multi agent application is where this gets genuinely interesting, because there is far more happening than you can hold in your head.

One more worth doing: break something on purpose, as the demo did, and find the failed run in the dashboard.

This was the last session with this trainer. What remains in the course is the production deployment and the pending topics, roughly two or three more classes.

Telusko \| Agentic AI Engineering with Python. Notes for Session 34, recorded 20 December 2026.
