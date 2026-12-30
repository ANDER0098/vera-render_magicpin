# Message pipeline

The API accepts versioned context records. A write with the same or an older version returns HTTP 409. The server uses one worker and journals context updates, opt-outs and recent sends under `VERA_STATE_DIR`.

| Module | Responsibility |
|---|---|
| [signals](signals/) | Extract facts, select relevant offers and compare performance with category averages. |
| [planner.py](planner.py) | Filter triggers by consent, cooldown and conversation state before ranking them. |
| [voice.py](voice.py) | Set the recipient, salutation and language. |
| [fallbacks](fallbacks/) | Render a draft from the available facts and trigger type. |
| [llm](llm/) | Request an optional alternative using the [prompt templates](prompts/README.md). |
| [grounding](grounding/) | Check wording and numbers against the supplied context. |
| [conversation.py](conversation.py) | Handle confirmations, cancellations, slot choices and automatic replies. |

## Validation

A hard violation blocks the draft. A soft violation flags wording for review. The composer can fall back to a template or return no action. A number can occur in more than one field, so the first matching field in the rationale can be ambiguous.

The local checks include [HTTP contracts](../tests/test_contract.py), [message rules](../tests/test_message_rules.py) and [example scenarios](../docs/validation-cases.md).

## Runtime configuration

Keyless mode is the default. The supported environment variables are:

| Variable | Purpose | Default |
|---|---|---|
| `VERA_STATE_DIR` | Context/conversation/cache state directory | `<project>/vera_state` |
| `VERA_TEAM_NAME`, `VERA_TEAM_MEMBERS`, `VERA_CONTACT_EMAIL` | Submission metadata; members are comma-separated | Magicpin Vera Challenge, empty member list, placeholder email |
| `VERA_VERSION`, `VERA_SUBMITTED_AT`, `VERA_APPROACH` | Submission metadata | `0.1.0`, `not submitted`, default approach text |
| `VERA_LLM_PROVIDER` | `noop`, `openai_compat`, `anthropic`, `gemini`, `ollama`, `vllm`, or a comma-separated provider chain | `noop` |
| `VERA_LLM_BASE_URL`, `VERA_LLM_API_KEY`, `VERA_LLM_MODEL` | OpenAI-compatible endpoint/key/model | empty |
| `VERA_LLM_FALLBACK_PROVIDER`, `VERA_LLM_FALLBACK_MODEL` | Provider failover chain after primary failures | empty |
| `VERA_LLM_TIMEOUT`, `VERA_COMPOSE_BUDGET` | Per-call and overall composer bounds, seconds | `5.5`, `6.0` |
| `VERA_ACTION_LIMIT`, `VERA_COOLDOWN_SECONDS` | Per-tick top K (hard-capped at 20) and merchant cooldown | `5`, `86400` |
| `VERA_SCORE_URGENCY`, `VERA_SCORE_FACT_DENSITY`, `VERA_SCORE_DEADLINE`, `VERA_SCORE_PEER_GAP`, `VERA_SCORE_CATEGORY_FIT`, `VERA_SCORE_NOVELTY`, `VERA_SCORE_RECENCY_PENALTY` | Deterministic planner weights | `1.0`, `0.7`, `1.0`, `0.8`, `0.6`, `0.5`, `0.7` |
| `VERA_LOG_LEVEL` | Python log verbosity | `INFO` |

Set `VERA_LLM_PROVIDER`, `VERA_LLM_MODEL` and the provider credentials through environment variables. Local Ollama and vLLM servers can run without a key. Use one Uvicorn worker per state directory.
