# Cat Approval

**Assistente documental com RAG e agente de consulta, integrado ao Django.**

O Cat Approval responde a dúvidas sobre documentos fictícios de um cenário financeiro. Recupera fontes oficiais, considera versão e vigência, apresenta citações e pede dados ou oferece atendimento humano quando necessário.

A solução usa **Django, LangChain, Chroma e OpenRouter**. O agente é orquestrado em [rag.py](ChatBot/services/rag.py), com busca híbrida (embeddings + BM25) e até duas rodadas por mensagem.

> Material FICTÍCIO, sem validade para operações reais. Implementação e testes locais não equivalem a aprovação de produção.

## Comece por aqui

| Quero… | Abrir |
| --- | --- |
| Executar a aplicação | [Instalação](docs/instalacao.md) |
| Entender o agente e o código | [Arquitetura](docs/arquitetura.md) |
| Conferir os critérios do desafio | [Mapa das rubricas](docs/rubricas.md) |
| Entender documentos e versões | [Base documental](docs/documentos.md) |
| Ver as proteções | [Segurança](docs/seguranca.md) |
| Rodar e interpretar avaliações | [Testes](docs/testes.md) |
| Operar suporte, auditoria e triagem | [Operação e implantação](docs/operacao.md) |
| Testar e conferir respostas | [Instruções, 20 perguntas e gabaritos](output/pdf/perguntas_teste.pdf) |
| Navegar pelas evidências | [Índice de avaliação](avaliacao/README.md) |

## Fluxo da solução

~~~mermaid
flowchart LR
    U["Mensagem"] --> D["Django: sessão, permissão e quotas"]
    D --> A["Agente + memória do chat"]
    A --> R["Fontes autorizadas e vigentes"]
    R --> L["LangChain + LLM via OpenRouter"]
    L --> V["Validação de ação e citações"]
    V --> T["Tela + histórico + fontes"]
    V --> H["Dados faltantes ou suporte humano"]
~~~

A busca combina resultados semânticos e palavras-chave por RRF, sem gerar reformulações extras. A LLM pode propor uma busca dirigida na segunda rodada. Prazos simples de resgate podem ser calculados no servidor usando as cláusulas vigentes e o calendário recuperado. Cálculos financeiros suportados usam Decimal no servidor, com regras e arredondamento das fontes; a LLM identifica os dados. O código limita as rodadas, as fontes e as ações. Embeddings localizam trechos; autorização e operações do sistema permanecem no servidor.

## Critérios e evidências

| Critério esperado | Implementação e referência |
| --- | --- |
| Respostas fundamentadas nos documentos oficiais fictícios | Manifestos, busca temporal, prompt e validador em [rag.py](ChatBot/services/rag.py). |
| Base com documentos, versões, vigências e gabaritos | [20 PDFs revisados](avaliacao/relatorios/documentos/revisao.json), [20 perguntas](avaliacao/20_perguntas_gabarito.json) e [casos automatizados](avaliacao/casos_rag.json). |
| Citação com trecho ou item | Documento, versão, cláusula, página, vigência e trecho, persistidos com a resposta. |
| Abstenção e humano | Estados de abstenção/conflito e link para suporte; pedido de dados é um estado distinto. |
| Regra mais recente aplicável | Seleção por cláusula e data, com erratas e transições; não antecipa versões futuras. |
| Avaliação automatizada | [Comandos e métricas](docs/testes.md), com numeradores, denominadores e limitações explícitas. |
| Código, testes adversariais e rastreabilidade | [Arquitetura](docs/arquitetura.md), [segurança](docs/seguranca.md), histórico de respostas e auditoria. |
| Rotas protegidas e alerta com IA | Quotas, CSRF, ORM, escape, detecção por regras e triagem administrativa de suspeitas. |

O [mapa completo](docs/rubricas.md) distingue implementação, testes disponíveis e pendências de entrega. A base preparada localmente ainda precisa ser disponibilizada na publicação do projeto. A triagem com IA é solicitada por operador autorizado.

## Executar localmente

Python **3.12 ou superior**; ambiente local validado com Python 3.13.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
~~~

Preencha **OPENROUTER_API_KEY** somente no .env local. Depois:

~~~powershell
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8000
~~~

Abra [a aplicação local](http://127.0.0.1:8000/). Fontes novas ou alteradas podem ser indexadas na primeira consulta, consumindo embeddings. [Detalhes de instalação](docs/instalacao.md).

| Componente | Configuração |
| --- | --- |
| LLM | DeepSeek pelo OpenRouter, ID configurável |
| Embeddings | Qwen pelo OpenRouter, ID configurável |
| Índice | Chroma persistente em data/chroma/ |
| Banco da aplicação | SQLite no ambiente local |
| Acervo autorizado | 20 PDFs, 228 páginas, dois escopos |

Os IDs atuais estão em [.env.example](.env.example). OpenAIEmbeddings é o adaptador usado para chamar embeddings pelo OpenRouter.

## Verificar

Sem chamadas pagas:

~~~powershell
python manage.py avaliar_seguranca
node ChatBot/tests/aplicacao/test_interface_limites.cjs
~~~

A última suíte completa passou **273/273 testes**, com modelos simulados e verificações de produção. A rodada real com **12 perguntas novas passou 12/12**; regressões conhecidas ficaram em 19/20 (uma fonte equivalente) e16/16 +2/2 controles. Veja [a preparação de produção](avaliacao/relatorios/producao/resultado.json), [a análise](avaliacao/relatorios/rag/relatorio.html#calculos) e [os resultados separados](avaliacao/relatorios/rag/calculos.json).

As avaliações reais exigem **--usar-api** e consomem créditos. Veja o [guia de testes](docs/testes.md).

## Estrutura do projeto

~~~text
Cat_Approval/
├── README.md                  apresentação e navegação
├── docs/                      guias técnicos e rubricas
├── ChatBot/
│   ├── services/rag.py         pipeline documental e agente
│   ├── services/auditoria.py   eventos e detecção por regras
│   ├── services/triagem.py     análise de alertas com IA
│   ├── management/commands/    comandos e avaliações
│   ├── templates/ e static/    interface
│   └── tests/                  testes por assunto e apoio compartilhado
├── compliance/                configuração e entrada Django
├── documentos/                corpus e manifestos
├── avaliacao/                 casos e catálogo de evidências
│   └── relatorios/            resultados por assunto e histórico
└── output/pdf/                perguntas e gabaritos no mesmo caderno
~~~

A pasta documents/ contém um catálogo legado; o RAG atual usa **documentos/** e os manifestos oficiais.

Destino escolhido: **PythonAnywhere — conta gratuita**. [Roteiro específico](docs/operacao.md#pythonanywhere--conta-gratuita); espaço, banco e compatibilidade do índice ainda precisam ser conferidos na conta.

## Antes da entrega final

- Concluir a validação manual com o grupo.
- Avaliação automatizada desta etapa concluída: [12/12 novas](avaliacao/relatorios/rag/relatorio.html#calculos). Preservar as falhas da [rodada anterior](avaliacao/relatorios/rag/relatorio.html#independentes), corrigidas e repetidas como regressões; futuras alterações exigem outro conjunto reservado.
- Manter as divergências e a configuração da [rodada anterior de 28 casos](avaliacao/relatorios/rag/historico/anteriores/avaliacao_final_rag.html), executada antes do Fusion; não somar resultados de conjuntos diferentes.
- [Preparação local de produção](docs/operacao.md#preparação-de-produção) realizada; falta escolher o destino, configurar/migrar o banco real e verificar capacidade. Quotas ajustadas, avisos do Chroma preservados.
- Validar HTTPS, proxy, arquivos privados, rede administrativa, backups e retenção.
- Publicar código e materiais atualizados; os ZIPs antigos não foram regenerados.

Os [relatórios](avaliacao/README.md) preservam falhas, resultados parciais e limites. Uma citação literal não garante suporte semântico, e testes adversariais não provam imunidade.

Para desenvolver: [AGENTS.md](AGENTS.md) e [CONTEXT.md](CONTEXT.md).
