<h1 align="center">Governed AI Foundry</h1>

<p align="center"><strong>Um assistente que cita a fonte ou diz que não tem evidência.</strong></p>

<p align="center"><strong>Português</strong> · <a href="README.en.md">English</a> · <a href="https://www.samuelmaia-analytics.com.br/">Portfólio</a></p>

[![CI](https://github.com/samuelmaia-analytics/governed-ai-foundry/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/samuelmaia-analytics/governed-ai-foundry/actions/workflows/ci.yml)

Uma resposta de IA sem fonte não ajuda quem precisa justificar uma regra de dados. Construí esta demonstração para equipes de governança: ela responde com o trecho original, mostra de onde ele veio e se abstém quando não encontra termos suficientes na base aprovada.

Esta edição não usa modelo de linguagem. A busca é por TF-IDF, e a resposta é o texto literal da fonte, sem reescrita.

## O que acontece em cada pergunta

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/answer-flow-pt-light.svg">
  <img src="docs/answer-flow-pt-dark.svg" alt="Quatro perguntas passam pelas mesmas verificações. Uma recebe a citação, outra fica sem resposta por falta de evidência, uma com CPF é recusada antes da busca e a última recebe uma citação que não responde à pergunta, um limite conhecido." width="960">
</picture>

Os valores foram obtidos ao executar o código com a fonte fictícia. A animação ilustra o caminho, não o tempo de resposta. O diagrama é gerado por [`answer_flow.py`](docs/answer_flow.py).

## O que a demonstração garante, e como isso é testado

| Garantia | Como funciona | Teste |
|---|---|---|
| **Fonte alterada sai da base** | O SHA-256 precisa ser igual ao aprovado. Qualquer mudança exige nova aprovação. | [`test_ingestion_requires_approval_and_hash_preserves_metadata`](tests/test_rag_ingestion.py) |
| **Pergunta com dado pessoal não chega à busca** | CPF formatado, e-mail ou credencial reconhecida geram recusa. | [`test_sensitive_question_is_refused_before_the_search`](tests/test_demo.py) |
| **A citação precisa existir** | Um trecho que não aparece literalmente na fonte é rejeitado. | [`test_quote_absent_from_the_source_is_rejected`](tests/test_demo.py) |
| **O assistente não muda a decisão** | O Publication Gate decide por regras fixas, antes e depois da pergunta. | [`test_unrelated_run_has_no_evidence_or_effect_on_gate`](tests/test_demo.py) |
| **O MCP só lê** | Uma única ferramenta, com token temporário e acesso restrito à própria máquina. | [`test_mcp_rejects_permission_and_protocol_bypasses`](tests/test_governance_mcp_http.py) |

**O que ainda não é garantido:** a citação sempre existe na fonte, mas pode não responder à pergunta. A busca compara termos e não entende o sentido. Na quarta pergunta, "pedidos" e "Farol" bastam para trazer a regra de duplicidade, embora ela não fale de prazo. Por isso, a resposta pede que a pessoa confira o contexto.

<details>
<summary><strong>Por que não aumentar o limite de semelhança</strong></summary>

Não resolveria: a pergunta respondida corretamente teve 0,50, e a que só compartilha termos teve 0,49. Com uma única fonte, não há dados para calibrar um limite. Uma base real exigiria perguntas avaliadas por pessoas e um critério que verifique se o trecho responde à pergunta.

</details>

[Arquitetura](docs/architecture.svg) · [Guia local, com o uso do MCP](docs/guia-local.md)

## Como executar

Requisitos: Python 3.11 a 3.13 e [uv](https://docs.astral.sh/uv/). A instalação usa a internet; depois dela, a demonstração roda offline.

```sh
uv sync --locked
uv run --offline --no-sync python -m demo
uv run --offline --no-sync python -m demo --question "Por que a publicacao run_demo foi bloqueada?"
uv run --offline --no-sync python -m pytest -q
```

Para conferir a integridade dos arquivos, baixe o ZIP do repositório pelo GitHub e execute `python verify_manifest.py` antes de instalar qualquer coisa. O verificador recusa arquivos fora da lista, inclusive a pasta `.git`, por isso não funciona em um clone.

## Limites

- A base tem um único contrato fictício, e a demonstração traz duas perguntas de exemplo. Ela mostra o mecanismo, não a qualidade das respostas em uma base real.
- O cenário do Publication Gate é fictício e permanece em `Needs Review`.
- Testei a integração com Azure AI Foundry e Microsoft Entra ID em um piloto privado, com dados sintéticos. O código e os registros desse piloto não estão aqui.

## Autoria e licença

Projeto pessoal de [Samuel de Andrade Maia](https://github.com/samuelmaia-analytics), independente da Avanade e de seus clientes. Os componentes de recuperação e de decisão foram adaptados do [Governed Analytics Platform](https://github.com/samuelmaia-analytics/governed-analytics-platform-public).

O material é proprietário. A [licença](LICENSE) permite consulta e avaliação profissional, inclusive a execução local para esse fim. As dependências seguem as próprias licenças.
