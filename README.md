# Cat Approval

Assistente documental com RAG e agente de consulta, integrado ao **Django, LangChain, Chroma e OpenRouter**.

Responde sobre um cenário financeiro **fictício**, com fontes verificáveis, versão e vigência. Pode pedir dados, reformular a busca ou indicar suporte quando falta evidência ou existe conflito.

## Onde começar

| Objetivo | Arquivo |
| --- | --- |
| Ler o relatório para a banca | [Relatório atual e texto para inscrição](docs/entrega/README.md) |
| Instalar e configurar | [Instalação](docs/instalacao.md) |
| Entender o agente e o código | [Arquitetura](docs/arquitetura.md) |
| Conferir os critérios do desafio | [Rubricas](docs/rubricas.md) |
| Consultar todos os guias | [Índice da documentação](docs/README.md) |
| Ver resultados e gabaritos | [Avaliação](avaliacao/README.md) |
| Preparar a demonstração online | [Operação e implantação](docs/operacao.md) |

## Como funciona

~~~mermaid
flowchart LR
    U["Mensagem e memória do chat"] --> D["Django: validação, sessão e quotas"]
    D --> R["Fontes oficiais e seleção de vigência"]
    R --> B["Busca híbrida: embeddings + BM25 + RRF"]
    B --> A["Agente: até duas rodadas"]
    A --> V["Validação e cálculos no servidor"]
    V --> T["Resposta com fonte, dados faltantes ou suporte"]
~~~

O agente pode realizar uma segunda busca dirigida. O servidor limita fontes, datas e ações; cálculos suportados usam Decimal e regras documentais. A LLM identifica os dados e não reescreve o resultado dessas contas.

São **20 PDFs oficiais, 228 páginas**, com manuais, erratas e complementos. O índice persistente reaproveita embeddings de documentos inalterados e sincroniza novas fontes, alterações e retiradas. Gabaritos e relatórios ficam fora da base consultada.

A interface oferece memória por chat, título automático, mensagens exibidas no envio, fontes recolhíveis, suporte humano, idiomas e temas. O mascote lê enquanto o bot prepara a resposta, carimba e passa o papel ao responder e sai de cena ao abrir o suporte pelo chat. Os quadros originais e o [site de demonstração](animacoes-miau/site/index.html) ficam na pasta `animacoes-miau`.

## Executar localmente

Python 3.12 ou superior; ambiente validado com **3.13**. Use uma única .venv:

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
~~~

Preencha OPENROUTER_API_KEY somente no .env privado. Depois:

~~~powershell
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8000
~~~

Abra [a aplicação local](http://127.0.0.1:8000/). Embeddings e geração via OpenRouter consomem créditos. Os modelos configuráveis estão em [.env.example](.env.example); OpenAIEmbeddings é o adaptador dos embeddings pelo OpenRouter. [Instruções completas](docs/instalacao.md).

## Resultados atuais

- **273/273 testes locais** passaram; modelos simulados, sem chamadas pagas nessa suíte.
- **12/12 perguntas novas** passaram na rodada após congelar os ajustes.
- **19/20 perguntas conhecidas** na rubrica fixa; a divergência usa fonte equivalente válida.
- **16/16 regressões anteriores e 2/2 controles** passaram.

Resultados de rodadas distintas não são somados. As perguntas novas tornam-se conhecidas após executar; a avaliação é interna, sem garantia universal ou aprovação de produção. [Métricas, limitações e histórico](avaliacao/README.md).

Para conferir o código e a interface:

~~~powershell
python manage.py test ChatBot
node ChatBot/tests/aplicacao/test_interface_limites.cjs
~~~

As avaliações com modelos reais exigem --usar-api. Os comandos gravam repetições em arquivos próprios, preservando as evidências registradas. [Como testar](docs/testes.md).

## Organização

~~~text
ChatBot/               aplicação Django
  services/            RAG, auditoria, triagem e serviços
  tests/               rag, aplicacao, seguranca e avaliacao
compliance/            configurações e entrada Django
docs/                  guias técnicos
  entrega/             relatório atual e texto para inscrição
    historico/         três versões anteriores do relatório
documentos/            PDFs e manifestos oficiais do cenário
avaliacao/             perguntas, gabaritos e resultados por assunto
output/pdf/            caderno de perguntas para teste manual
~~~

A pasta documents/ é um catálogo legado; a fonte atual é documentos/ e seus manifestos. Arquivos de trabalho e o ZIP de demonstração ficam em tmp/, ignorado pelo Git. Banco, .env, .venv e data/chroma são privados e não devem ser publicados.

## Estado da publicação

**Demonstração da banca ainda não publicada.** A tentativa no PythonAnywhere gratuito confirmou Python 3.13.1, mas a instalação parou por cota de disco. O time poderá tentar outra conta; ainda precisa confirmar espaço, compatibilidade/persistência de SQLite e Chroma, HTTPS e funcionamento após reinício.

O código tem configuração de implantação, quotas, auditoria, detecção de suspeitas e triagem com IA sob demanda. Permanecem avisos de dependências do Chroma e verificações no servidor. [Situação e roteiro](docs/operacao.md).

Antes da entrega: disponibilizar o link validado e o repositório com documentos, gabaritos e evidências. Testes de segurança não provam imunidade a ataques. Uma citação literal não garante toda interpretação.

Para desenvolver: [AGENTS.md](AGENTS.md) e [CONTEXT.md](CONTEXT.md).
