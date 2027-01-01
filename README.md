# Governed AI Foundry

**Português** · [English](README.en.md) · [Portfólio](https://www.samuelmaia-analytics.com.br/)

Uma resposta de IA sem fonte não ajuda quem precisa justificar uma regra de dados. Construí esta demonstração para equipes de governança: ela responde com o trecho original, mostra de onde ele veio e se abstém quando a base não sustenta a resposta.

Esta edição não usa modelo de linguagem. A busca é por TF-IDF, e a resposta é o texto literal da fonte, sem reescrita.

## O que acontece em cada pergunta

| Pergunta | Resposta |
|---|---|
| Como validar a duplicidade de pedidos fictícios do Projeto Farol? | Cita a regra, com arquivo, linhas 1 a 5 e SHA-256 do documento |
| Por que a publicação run_demo foi bloqueada? | "Não há evidência suficiente nas fontes aprovadas para responder." |
| Qualquer pergunta com CPF formatado, e-mail ou credencial reconhecida | É recusada antes da busca |

## Decisões técnicas

- **Só entra na base o que foi aprovado:** cada fonte tem um SHA-256 registrado. Se o arquivo mudar, ele deixa de ser usado até nova aprovação.
- **A citação precisa existir:** um trecho que não aparece literalmente na fonte é rejeitado.
- **O assistente só lê:** ele não grava, não executa SQL e não publica. O Publication Gate decide por regras fixas, sem consultar o assistente.
- **O acesso por MCP é local:** o servidor aceita apenas a própria máquina, exige um token temporário e oferece uma única ferramenta de leitura.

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
