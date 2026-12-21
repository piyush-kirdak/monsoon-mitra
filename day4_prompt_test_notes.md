# Day 4 — Prompt test notes

## Setup
- Model tag: `qwen3.5:4b` (verify with `ollama list`)
- Temperature: 0; Ollama JSON output mode enabled
- Required fields: `summary` (string), `precautions` (list of strings),
  `uncertainty` (string), `sources_used` (list of strings)
- Same five test questions are run against prompt V1 and prompt V2.

## Before testing
Replace `SOURCE_CONTEXT` in `structured_response.py` with short excerpts
from verified official documents in your project's `docs/` folder. Include
the exact source titles. If no excerpts are supplied, expect `sources_used`
to be an empty list.

## Results log

| Test | V1 schema-valid? | V2 schema-valid? | Source accuracy / notes |
|---|---|---|---|
| 1. Before travelling in heavy rainfall | | | |
| 2. Pedestrian precautions near flooded streets | | | |
| 3. Official rainfall warning | | | |
| 4. Risk of driving through waterlogged roads | | | |
| 5. Uncertain local conditions | | | |

## Summary
- V1 schema-valid responses: ___ / 5
- V2 schema-valid responses: ___ / 5
- More reliable prompt: ___
- Any invented or misidentified source? ___
- Any unsupported precaution? ___
- Most useful prompt improvement: ___

## Reliability criteria
A response is reliable only if it parses as JSON, has all four fields
with the correct types, has no unexpected fields, stays grounded in the
supplied source context, and communicates uncertainty honestly.

Schema validity alone does not prove factual accuracy.
