<h1 align="center">Governed AI Foundry</h1>

<p align="center"><strong>Um assistente que cita a fonte ou diz que não tem evidência.</strong></p>

<p align="center"><strong>Português</strong> · <a href="README.en.md">English</a> · <a href="https://www.samuelmaia-analytics.com.br/">Portfólio</a></p>

[![CI](https://github.com/samuelmaia-analytics/governed-ai-foundry/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/samuelmaia-analytics/governed-ai-foundry/actions/workflows/ci.yml)

Uma resposta de IA sem fonte não ajuda quem precisa justificar uma regra de dados. Construí esta demonstração para equipes de governança: ela responde com o trecho original, mostra de onde ele veio e se abstém quando não encontra termos suficientes na base aprovada.

Esta edição não usa modelo de linguagem. A busca é por TF-IDF, e a resposta é o texto literal da fonte, sem reescrita.

## O que acontece em cada pergunta

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="docs/answer-flow-pt-light-mobile.svg">
  <source media="(max-width: 640px)" srcset="docs/answer-flow-pt-dark-mobile.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/answer-flow-pt-light.svg">
  <img src="docs/answer-flow-pt-dark.svg" alt="Quatro perguntas passam pelas mesmas verificações. Uma recebe a citação, outra fica sem resposta por falta de evidência, uma com CPF é recusada antes da busca e a última recebe uma citação que não responde à pergunta. Em 30 perguntas avaliadas, 16 das 20 com resposta acertaram o documento, e 6 das 10 sem resposta ficaram sem citação." width="960">
</picture>

Os valores foram obtidos ao executar o código com os documentos fictícios. A animação ilustra o caminho, não o tempo de resposta. O diagrama é gerado por [`answer_flow.py`](docs/answer_flow.py).

## Quanto ela acerta

A base tem 8 documentos fictícios, e há 30 perguntas com a resposta esperada em [`governance_rag_sources.yml`](config/governance_rag_sources.yml).

| Tipo de pergunta | O que conta como acerto | Resultado |
|---|---|---|
| Com resposta na base | O documento certo é a primeira citação | **16 de 20** |
| Sem resposta na base | O assistente se abstém | **6 de 10** |

- **Não encontrou:** as quatro perguntas perdidas usam outras palavras. "Como o faturamento é calculado?" não chega ao documento que fala de receita.
- **Citou sem responder:** "Qual é o prazo de entrega dos pedidos?" trouxe o prazo de atualização da tabela.

Os documentos e as perguntas foram escritos juntos, para esta demonstração, e a busca não foi ajustada depois da medição. Os números mostram onde a busca por termos falha; não estimam a qualidade em uma base real. A medição olha só a primeira citação, e a resposta pode trazer até três. O CI roda a mesma conta e falha se aparecer um erro diferente dos conhecidos.

## O que a demonstração garante, e como isso é testado

| Garantia | Como funciona | Teste |
|---|---|---|
| **Fonte alterada sai da base** | O SHA-256 precisa ser igual ao aprovado. Qualquer mudança exige nova aprovação. | [`test_ingestion_requires_approval_and_hash_preserves_metadata`](tests/test_rag_ingestion.py) |
| **Pergunta com dado pessoal não chega à busca** | CPF formatado, e-mail ou credencial reconhecida geram recusa. | [`test_sensitive_question_is_refused_before_the_search`](tests/test_demo.py) |
| **A citação precisa existir** | Um trecho que não aparece literalmente na fonte é rejeitado. | [`test_quote_absent_from_the_source_is_rejected`](tests/test_demo.py) |
| **O assistente não muda a decisão** | O Publication Gate decide por regras fixas, antes e depois da pergunta. | [`test_unrelated_run_has_no_evidence_or_effect_on_gate`](tests/test_demo.py) |
| **O MCP só lê** | Uma única ferramenta, com token temporário e acesso restrito à própria máquina. | [`test_mcp_rejects_permission_and_protocol_bypasses`](tests/test_governance_mcp_http.py) |

**O que ainda não é garantido:** a citação sempre existe na fonte, mas pode não responder à pergunta. A busca compara termos e não entende o sentido. Por isso, a resposta pede que a pessoa confira o contexto.

<details>
<summary><strong>Por que busca por termos, e não por significado</strong></summary>

A busca por termos roda offline, sem chave nem custo por pergunta, e permite refazer a conta de cada resultado. O custo aparece na medição: as quatro perguntas perdidas usam palavras diferentes das do documento.

Em uma base real, eu compararia as duas buscas com perguntas escritas por outras pessoas. Trocaria se a busca por significado encontrasse mais documentos certos sem aumentar as citações que não respondem.

</details>

<details>
<summary><strong>Por que não aumentar o limite de semelhança</strong></summary>

Nestas perguntas, subir o limite de 0,08 para 0,30 tiraria três das quatro citações indevidas e perderia uma das 16 corretas. Mas o valor seria escolhido com as mesmas perguntas usadas para medir, e isso não prova que ele funcione em outras. A quarta citação indevida teve 0,54, mais que a maioria das corretas. Uma base real exigiria um segundo conjunto de perguntas e um critério que verifique se o trecho responde.

</details>

[Arquitetura](docs/architecture.svg) · [Guia local, com o uso do MCP](docs/guia-local.md)

## Como executar

Requisitos: Python 3.11 a 3.13 e [uv](https://docs.astral.sh/uv/). A instalação usa a internet; depois dela, a demonstração roda offline.

```sh
uv sync --locked
uv run --offline --no-sync python -m demo
uv run --offline --no-sync python -m demo --question "Por que a publicacao run_demo foi bloqueada?"
uv run --offline --no-sync python -m demo --evaluate
uv run --offline --no-sync python -m pytest -q
```

Para conferir a integridade dos arquivos, baixe o ZIP do repositório pelo GitHub e execute `python verify_manifest.py` antes de instalar qualquer coisa. O verificador recusa arquivos fora da lista, inclusive a pasta `.git`, por isso não funciona em um clone.

## Limites

- A base é pequena e fictícia. Ela mostra o mecanismo e os erros dele, não a qualidade das respostas em uma base real.
- O MCP aceita só as duas perguntas de exemplo.
- O cenário do Publication Gate é fictício e permanece em `Needs Review`.
- Testei a integração com Azure AI Foundry e Microsoft Entra ID em um piloto privado, com dados sintéticos. O código e os registros desse piloto não estão aqui.

## Autoria e licença

Projeto pessoal de [Samuel de Andrade Maia](https://github.com/samuelmaia-analytics), independente da Avanade e de seus clientes. Os componentes de recuperação e de decisão foram adaptados do [Governed Analytics Platform](https://github.com/samuelmaia-analytics/governed-analytics-platform-public).

O material é proprietário. A [licença](LICENSE) permite consulta e avaliação profissional, inclusive a execução local para esse fim. As dependências seguem as próprias licenças.
