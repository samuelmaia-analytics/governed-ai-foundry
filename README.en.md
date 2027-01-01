# Governed AI Foundry

[Português](README.md) · **English** · [Portfolio](https://www.samuelmaia-analytics.com.br/)

An AI answer without a source does not help someone who has to justify a data rule. I built this demo for governance teams: it replies with the original passage, shows where it came from and declines to answer when the source does not support a reply.

This edition uses no language model. Search is done with TF-IDF, and the answer is the literal text of the source, with no rewriting. The demo questions, its output and the linked documents are in Portuguese.

## What happens with each question

| Question | Answer |
|---|---|
| How are duplicate fictional orders checked in the Farol project? | Cites the rule, with the file, lines 1 to 5 and the SHA-256 of the document |
| Why was the run_demo publication blocked? | States that the approved sources do not have enough evidence |
| Any question with a formatted CPF (Brazilian taxpayer number), an email address or a recognized credential | Refused before the search |

## Technical decisions

- **Only approved content enters the corpus:** each source has a recorded SHA-256. If the file changes, it is no longer used until it is approved again.
- **The citation must exist:** a passage that does not appear literally in the source is rejected.
- **The assistant only reads:** it does not write, run SQL or publish. The Publication Gate decides by fixed rules, without consulting the assistant.
- **MCP access is local:** the server accepts only the same machine, requires a temporary token and offers a single read-only tool.

[Architecture](docs/architecture.svg) · [Local guide, including MCP](docs/guia-local.md)

## How to run

Requirements: Python 3.11 to 3.13 and [uv](https://docs.astral.sh/uv/). Installation uses the internet; after that, the demo runs offline.

```sh
uv sync --locked
uv run --offline --no-sync python -m demo
uv run --offline --no-sync python -m demo --question "Por que a publicacao run_demo foi bloqueada?"
uv run --offline --no-sync python -m pytest -q
```

To check file integrity, download the repository ZIP from GitHub and run `python verify_manifest.py` before installing anything. The verifier refuses files outside its list, including the `.git` folder, so it does not work in a clone.

## Limits

- The corpus has a single fictional contract, and the demo comes with two sample questions. It shows the mechanism, not the quality of answers over a real corpus.
- The Publication Gate scenario is fictional and stays at `Needs Review`.
- I tested the integration with Azure AI Foundry and Microsoft Entra ID in a private pilot, with synthetic data. The code and records of that pilot are not here.

## Author and license

Personal project by [Samuel de Andrade Maia](https://github.com/samuelmaia-analytics), independent of Avanade and its clients. The retrieval and decision components were adapted from the [Governed Analytics Platform](https://github.com/samuelmaia-analytics/governed-analytics-platform-public).

The material is proprietary. The [license](LICENSE) allows consultation and professional evaluation, including running it locally for that purpose. Dependencies keep their own licenses.
