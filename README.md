# Governed AI Foundry

Demonstração local de recuperação de evidências para governança de dados. O
assistente consulta um contrato fictício, mostra citações literais com origem e
hash e informa quando a base não sustenta uma resposta.

## Executar

Requisitos: Python 3.11 a 3.13 e uv. A instalação inicial consulta o índice de
pacotes. A demonstração roda offline após a instalação.

```sh
python verify_manifest.py
uv sync --locked
uv run --offline --no-sync python -m demo
uv run --offline --no-sync python -m demo --question "Por que a publicacao run_demo foi bloqueada?"
uv run --offline --no-sync python -m pytest -q
```

O primeiro exemplo cita a regra fictícia de duplicidade. O segundo se abstém
porque o corpus não contém uma decisão para essa execução. O cenário do
Publication Gate permanece em `Needs Review`.

## Escopo e evidências

| Implementado nesta edição | Evidência e limite |
| --- | --- |
| Recuperação TF-IDF e citação literal | O manifesto aceita o contrato sintético pelo SHA-256 normalizado para LF. A saída aponta arquivo, linhas e hash. |
| MCP em loopback | Uma ferramenta de leitura atende perguntas sintéticas fixas. O transporte exige bearer temporário quando iniciado. |
| Publication Gate | A mesma regra determinística avalia entradas fictícias. O assistente não possui ação de escrita, SQL ou publicação. |

O projeto de origem validou uma integração versionada com Azure Foundry e
Microsoft Entra ID usando evidência sintética. Essa validação ocorreu em edição
privada. Esta edição contém apenas a demonstração local, com componentes
adaptados do Governed Analytics Platform. Os resultados desta edição são
reproduzíveis com os testes acima.

[Arquitetura](docs/architecture.svg) · [Guia local](docs/guia-local.md) · [Licença](LICENSE)

## Licença

Portfólio proprietário de Samuel de Andrade Maia. Copyright © 2026.
Todos os direitos reservados. A licença permite consulta e avaliação
profissional, incluindo execução local para esse fim. Outros usos do
material proprietário seguem as condições da licença. As dependências e
os materiais de terceiros conservam seus próprios termos.
