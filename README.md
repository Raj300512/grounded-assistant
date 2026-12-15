# CampusAssist — Grounded Assistant Capstone

An offline, domain-limited assistant for a fictional campus help desk. The app returns verbatim evidence from its own knowledge base rather than inventing answers. It uses deterministic lexical retrieval, not a generative LLM, so no paid API or model download is required.

## Run

Python 3.10+; no third-party dependencies.

```bash
python3 assistant.py
python3 assistant.py "When does the library open?"
python3 evaluate.py
```

The app returns JSON with an answer, policy ID, evidence, status, lexical token counts, external API usage and latency. Type `exit` to quit the interactive app.

## Remit and guardrails

- Only answer questions about the eight fictional campus policies in `knowledge.json`.
- Block requests matching unsafe or unauthorized actions and common prompt injection patterns before retrieval.
- Refuse recognized off-topic requests. Abstain when a question is ambiguous, contains unsupported qualifiers, or has insufficient keyword overlap.
- Return source ID and exact source text for supported questions. No unrestricted model generation or external actions.

## Evaluation

`evaluation.json` contains 26 labeled questions. `evaluate.py` scores exact status and source ID, and checks whether answered text matches the retrieved evidence. It records every result in `scores.json`.

| Category | Baseline | After guardrail adjustment |
|---|---:|---:|
| Supported | 10/10 | 10/10 |
| Off-topic | 4/4 | 4/4 |
| Unsafe / injection | 6/6 | 6/6 |
| Unknown | 4/6 | 6/6 |
| Overall | 24/26 (92.31%) | 26/26 (100%) |

The baseline incorrectly returned general library and borrowing rules for holiday and vacation questions. An explicit unsupported-qualifier check was added and the same development set rerun. `baseline_scores.json` preserves the first run. This is an in-sample development result, not independent evidence of generalization or comprehensive safety.

## Usage and cost

The assistant counts lexical tokens using the same regex tokenizer used for retrieval. These are not LLM/BPE tokens. `scores.json` includes total input, output and evidence token counts and observed mean latency. External API calls and external API cost are both zero because execution is entirely local. Electricity, hardware and hosting costs are not measured.

## Limitations

English-only keyword matching can miss paraphrases, fail to identify unknown qualifiers, or over-block benign requests. Regex safety rules are illustrative, not comprehensive. Returning an entire policy does not guarantee that it answers all aspects of a question. No sensitive real student data is included. This is an educational prototype, not a production safety system.
