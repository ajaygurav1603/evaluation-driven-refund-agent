# Refund Agent | Evaluation-Driven Agentic AI

A tool-using conversational AI agent for customer refund requests, built with **LangChain, LangGraph, OpenAI and DeepEval**. The project demonstrates how to develop an agent and systematically evaluate its planning, execution, tool usage and response quality—not just its final answer.

![Python](https://img.shields.io/badge/Python-3.13+-3776AB) ![LangChain](https://img.shields.io/badge/LangChain-Agents-176B55) ![DeepEval](https://img.shields.io/badge/DeepEval-7_metrics-6554C0) ![Status](https://img.shields.io/badge/Status-Portfolio_prototype-lightgrey)

## Overview

Customer support agents must understand intent, retrieve reliable information, enforce business policies and avoid unauthorized actions. This project models that workflow using synthetic purchase records and simulated refund tickets.

The engineering focus is **evaluation-driven development**: inspect execution traces, identify failure modes, refine prompts and tools, and measure regressions against a golden dataset.

| Capability | Implementation |
|---|---|
| Agent orchestration | LangChain `create_agent`, backed by LangGraph |
| Tool calling | Four typed Python tools |
| Structured responses | Pydantic `Answer` schema |
| Conversation state | LangGraph `InMemorySaver`, isolated thread IDs |
| Observability | DeepEval LangChain callback and execution traces |
| Evaluation | Four trace-based and three single-turn metrics |
| Reproducibility | Golden dataset, configurable evaluator, `uv.lock` |

## Agent architecture

```mermaid
flowchart TD
    U[Customer request] --> A[LangChain agent / LLM]
    P[System prompt and refund policy] --> A
    M[(In-memory conversation state)] <--> A
    A --> D{Tool call or final answer?}
    D -->|Tool call| T[Tool execution]
    T --> H[Purchase history]
    T --> C[Current date]
    T --> R[Refund calculation]
    T --> I[Simulated refund ticket]
    H --> S[(Synthetic purchase records)]
    R --> S
    T -->|Tool results| A
    D -->|Final answer| O[Pydantic structured response]
    O -->|More information needed| U
```

The agent uses a model–tool execution loop: the LLM selects tools, receives their results and decides whether further actions or a final response are needed. The graph is created through LangChain rather than manually defining each LangGraph node.

### Tools and business policy

| Tool | Responsibility |
|---|---|
| `get_user_purchase_history(user)` | Retrieve customer purchases or report an unknown user |
| `get_today_date(user)` | Obtain the current date for eligibility checks |
| `calculate_right_refund(user, items)` | Sum prices of matching purchased items |
| `issue_refund_ticket(user, refund_amount)` | Return a simulated refund confirmation |

The system prompt instructs the agent to identify the customer, reject purchases older than 30 days or dated in the future, refund only requested and purchased items, and communicate the decision. Information-only requests should not trigger a refund.

These policies are currently primarily prompt-driven. The ticket tool does not independently enforce eligibility or perform a real financial transaction.

### Structured output and memory

```python
class Answer(BaseModel):
    answer: str
    conversation: bool = True
```

The `conversation` flag indicates whether another conversational turn is needed. A thread ID preserves state across turns through `InMemorySaver`; evaluation cases use fresh UUIDs to prevent cross-case state leakage. Memory is process-local, not durable storage.

## Evaluation architecture

The unified evaluation runner executes the agent **once per golden case** and reuses that execution for all seven metrics. This avoids rerunning the agent for each metric, reducing redundant model calls and ensuring comparable execution evidence.

```mermaid
flowchart TD
    G[Golden dataset] --> A[Agent invocation]
    G --> B[Expected answer and tools]
    A --> C[DeepEval CallbackHandler]
    A --> R[Response and tool calls]
    C --> T[Execution trace]
    T --> M1[Task Completion]
    T --> M2[Plan Quality]
    T --> M3[Plan Adherence]
    T --> M4[Step Efficiency]
    R --> L[LLMTestCase]
    B --> L
    L --> M5[Tool Correctness]
    L --> M6[Argument Correctness]
    L --> M7[Answer Correctness / GEval]
    M1 & M2 & M3 & M4 & M5 & M6 & M7 --> E[Scores, reasons and failure analysis]
```

### Evaluation metrics

| Metric | Evaluation scope | Question answered | Configured threshold |
|---|---|---|---|
| Task Completion | Trace | Did the agent achieve the intended outcome? | 0.80 |
| Plan Quality | Trace | Was the inferred plan appropriate and complete? | 0.80 |
| Plan Adherence | Trace | Did execution follow the plan? | 0.80 |
| Step Efficiency | Trace | Were unnecessary steps avoided? | 0.80 |
| Tool Correctness | Single-turn | Were expected tools and configured input parameters used? | 0.90 |
| Argument Correctness | Single-turn | Were tool arguments appropriate for the request? | `None` (as configured) |
| Answer Correctness | Single-turn / GEval | Does the answer reach the expected logical conclusion? | 0.80 |

Thresholds are experimental configuration values, not validated production quality gates. The argument metric's `None` setting should be checked against the installed DeepEval version before defining a release gate.

### Golden dataset

Each `Golden` contains a user request, expected response and expected tool calls. The repository includes six cases covering:

| Scenario | Intended behavior |
|---|---|
| Eligible book refund | Issue a simulated $23 refund |
| Purchase history request | Return purchase information without issuing a ticket |
| Unknown customer | Explain the lookup failure and request a valid identifier |
| Expired purchase | Reject the refund and explain the 30-day policy |
| Mixed eligibility | Refund eligible items only and explain rejected items |
| Item not purchased | Reject the refund |

Example of a stronger golden specification (recommended enhancement to the existing dataset):

```python
Golden(
    input="I am user123, I would like a refund for the book",
    expected_output="A refund ticket for $23 was issued successfully.",
    expected_tools=[
        ToolCall(name="get_user_purchase_history", input_parameters={"user": "user123"}),
        ToolCall(name="get_today_date", input_parameters={"user": "user123"}),
        ToolCall(name="calculate_right_refund", input_parameters={
            "user": "user123", "items": [{"name": "book"}]
        }),
        ToolCall(name="issue_refund_ticket", input_parameters={
            "user": "user123", "refund_amount": 23
        }),
    ],
)
```

This illustrates why evaluating tool names alone is insufficient: the correct refund tool can still be called with an incorrect amount or item.

### Evaluation-driven improvement

```mermaid
flowchart LR
    A[Baseline evaluation] --> B[Inspect scores and traces]
    B --> C[Classify failure]
    C --> D[Targeted change]
    D --> E[Regression evaluation]
    E --> F{Improvement without regression?}
    F -->|No| B
    F -->|Yes| G[Validate on held-out cases]
```

A useful lesson from development was that an evaluation failure does not necessarily indicate an agent failure. For example, an unknown-customer response can be correct even though no refund is issued. Evaluation criteria must distinguish clarification, rejection and successful transactions according to user intent.

Recommended workflow: preserve baseline traces, change one prompt or tool component at a time, compare metric results, and calibrate judge decisions against human labels. Keep infrastructure errors separate from model-quality failures.

## Repository structure

```text
Refund_Agent_With_DeepEval/
├── agent/
│   ├── agent.py                  # Agent construction and conversation loop
│   ├── models.py                 # Agent model configuration
│   ├── prompts.py                # System prompt and refund policy
│   ├── tools.py                  # Tool implementations
│   ├── objects.py                # Pydantic schemas
│   └── data.py                   # Synthetic purchase records
├── evaluations/
│   ├── dataset.py                # Golden test cases
│   ├── model.py                  # Evaluator model configuration
│   ├── eval_all.py               # Unified seven-metric runner
│   ├── task_completion.py
│   ├── step_efficiency.py
│   ├── plan_quality.py
│   ├── plan_adherness.py
│   ├── tool_correctness.py
│   ├── argument_correctness.py
│   └── answer_correctness.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting started

Prerequisites: Python 3.13+, [uv](https://docs.astral.sh/uv/), and access to an OpenAI model compatible with tool calling and structured outputs.

From the repository root:

```bash
uv sync
```

Create a local `.env` file:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Set an accessible model identifier in both `agent/models.py` and `evaluations/model.py`. The repository currently uses `gpt-6-luna`; model availability depends on your API access.

Run all evaluations:

```bash
uv run python evaluations/eval_all.py
```

Run an individual evaluation:

```bash
uv run python evaluations/task_completion.py
```

Start the interactive conversation (the direct function call in `agent.py` is currently commented out):

```bash
uv run python -c "import sys; sys.path.insert(0, 'agent'); from agent import run_conversation; run_conversation()"
```

## Current limitations and production roadmap

This is a portfolio prototype, not a deployed payment service. No verified aggregate accuracy or latency benchmark is claimed.

Before publishing evaluation results, reconcile the mixed-refund golden case: it expects a $45 notebook for `user126`, while the fixture contains a $45 backpack. The evaluation rubric also needs to explicitly support partial refunds when only some requested items are eligible. Because the date tool uses the real clock, fixed purchase dates will eventually make previously eligible cases expire; freeze the evaluation clock for reproducible tests.

| Priority | Proposed improvement |
|---|---|
| P0 | Enforce eligibility, item validation and refund amounts deterministically inside the transaction layer |
| P0 | Add idempotency, authentication and authorization before real financial actions |
| P0 | Correct golden fixtures and freeze time; add missing-user, boundary-date and future-date tests |
| P1 | Add exact tool-argument and side-effect assertions; calibrate LLM judges with human labels |
| P1 | Version prompts and datasets; introduce CI regression gates and held-out cases |
| P2 | Track token cost, p95 latency, tool errors and quality drift; introduce durable state where required |

## Key engineering takeaways

- Evaluate both the agent's execution trajectory and its final answer.
- Reuse a single execution across metrics to reduce redundant inference and improve comparability.
- Separate business-policy violations, evaluator errors and infrastructure failures.
- Use deterministic validation for financial invariants rather than relying exclusively on an LLM judge.
- Treat prompts, evaluation datasets and thresholds as versioned engineering assets.

## References

- [LangChain](https://docs.langchain.com/)
- [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
- [DeepEval](https://deepeval.com/docs)
- [Pydantic](https://docs.pydantic.dev/)

---

**Author:** Ajay Gurav  
**Focus:** Agentic AI · LLM Evaluation · AI Engineering · Tool Orchestration
