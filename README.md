# Vera for the magicpin AI Challenge

Vera selects and drafts WhatsApp messages for merchants and their customers. It can run without an API key. The optional language model can propose a different draft, which goes through the same checks as the template.

## How it decides what to send

1. [Extract facts](vera/signals/derived.py) from the category, merchant, customer and trigger records. Keep the source field with each fact.
2. [Rank triggers](vera/planner.py) by urgency, timing and relevance. Skip closed conversations, opt-outs and requests outside the customer's consent.
3. [Compose a draft](vera/composer.py) for the recipient and [check it](vera/grounding/validator.py) for unsupported numbers, repeated messages and missing offer terms. If the draft fails, try a repair or skip the send.

## Tradeoffs

The template path gives predictable wording when a provider times out. It can sound repetitive. Number matching can also confuse unrelated fields with the same value. For example, the rationale for T05 links a demand percentage to a subscription duration.

Four of the 30 [submission cases](submission.jsonl) have empty message bodies. In T03 and T04, the customer agreed to promotional offers, while the trigger requested an appointment reminder. T08 and T29 have similar scope mismatches.

## What would help

A separate consent field for each type of reminder would reduce ambiguity. Reply and opt-out rates by time of day would help tune the cooldown.

## Run locally

```sh
python -m pip install -r requirements-dev.txt uvicorn
python -m pytest -q
python -m harness.runner --set E1 --no-llm
python -m uvicorn app:app --port 8080
```

Run `python tools/generate_submission.py` to replace the local submission file. On Windows, `tools/verify.ps1` runs the contract checks, tests and evaluation.

[API examples](examples/api-call-examples.md) · [Configuration](vera/README.md) · [Deployment](deploy/DEPLOY.md) · [Validation cases](docs/validation-cases.md)
