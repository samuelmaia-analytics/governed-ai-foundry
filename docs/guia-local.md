# Guia da demonstração

## Recuperação e decisão

`config/governance_rag_sources.yml` limita o corpus a oito documentos fictícios
versionados e guarda as 30 perguntas avaliadas. O leitor valida o caminho e o hash e rejeita links simbólicos e
fontes fora do escopo. O SHA-256 das citações admite a conversão CRLF para
LF. O manifesto da distribuição usa os bytes exatos de cada arquivo.

O Publication Gate avalia uma entrada fictícia de maneira independente. O
estado de demonstração é `Needs Review`. A ausência de autorização humana
bloqueia a distribuição na avaliação operacional. Nesta edição não há fluxo
de publicação, download de dados, acesso a artefatos privados ou chamada a
modelos externos.

## MCP local opcional

Use um bearer aleatório por sessão. Exemplo em PowerShell após a instalação:

```powershell
$env:GAP_MCP_LOCAL_TOKEN = uv run --offline --no-sync python -c "import secrets; print(secrets.token_urlsafe(32))"
uv run --offline --no-sync python -m uvicorn src.governance_mcp_http:create_app --factory --host 127.0.0.1 --port 8765 --no-proxy-headers --no-access-log
```

O cliente usa `http://127.0.0.1:8765/mcp`, JSON-RPC e
`Authorization: Bearer <token-local>`. O servidor aceita somente clientes
loopback, rejeita origens de navegador e limita o corpo a 4 KiB. O bearer
expira após 900 segundos por padrão. Mantenha a sessão em loopback e pare o
servidor ao terminar.

## Arquivos da distribuição

`allowlist.json` enumera todos os caminhos permitidos. `manifest.sha256.json`
registra tamanho e SHA-256 dos arquivos, exceto o próprio manifesto.
Execute `python verify_manifest.py` sobre a cópia intacta antes de instalar
dependências ou executar os exemplos. Em uma distribuição autorizada,
o hash do manifesto deve ser aprovado separadamente e vinculado ao público
e à finalidade da entrega.
