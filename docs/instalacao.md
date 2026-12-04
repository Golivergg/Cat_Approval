# Instalação e configuração

[Projeto](../README.md) · [Arquitetura](arquitetura.md) · [Operação](operacao.md)

## Ambiente local

Use Python 3.12 ou superior e uma única .venv. O ambiente validado usa 3.13. Recrie a .venv ao mudar de computador ou sistema operacional.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
~~~

Se já existe uma .venv funcional, ative-a e atualize as dependências. Se a ativação estiver bloqueada, use diretamente:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
~~~

No Linux:

~~~bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
~~~

## Modelos e chave

Preencha o .env local:

~~~dotenv
OPENROUTER_API_KEY=preencha_somente_no_seu_ambiente
OPENROUTER_CHAT_MODEL=deepseek/deepseek-v4.1-flash-1017
OPENROUTER_EMBEDDING_MODEL=qwen/qwen3-embedding-8b
RAG_MAX_ANSWER_TOKENS=700
~~~

Esses são os IDs configurados no projeto; disponibilidade e créditos dependem do provedor. A mesma chave OpenRouter é usada para embeddings e geração. O adaptador OpenAIEmbeddings usa https://openrouter.ai/api/v1.

carregar_modelos lê o .env e reutiliza clientes em memória. Reinicie o processo após trocar chave ou modelo. Nunca envie .env, banco ou índice ao Git.

O recorte é definido no rag.py: 1.000 caracteres com sobreposição de 200. As antigas variáveis RAG_CHUNK_SIZE, RAG_CHUNK_OVERLAP e RAG_TOP_K não configuravam o fluxo e foram retiradas do exemplo.

## Django

~~~powershell
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8000
~~~

Abra http://127.0.0.1:8000/. O manage.py escolhe desenvolvimento se DJANGO_ENV estiver indefinido. WSGI/ASGI usam produção por padrão.

Uma DJANGO_SECRET_KEY estável no ambiente local mantém sessões e referências HMAC entre reinicializações. Sem ela, o desenvolvimento gera chave temporária.

## Comandos do RAG

A sincronização já ocorre antes da busca. Para antecipá-la:

~~~powershell
python manage.py index_documents --usar-api
~~~

O comando usa os manifestos oficiais e o bloqueio do índice. O catálogo da implementação antiga é recusado. Fontes inalteradas reutilizam vetores.

Para consultar o mesmo serviço do chat:

~~~powershell
python manage.py ask_rag "Qual é a tarifa de resgate do CAT Reserva?"
python manage.py ask_rag "Qual era a carência da Horizonte?" --date 2026-12-04 --data-evento 2026-09-15
~~~

Esses comandos podem consumir créditos. No terminal, --date controla a referência; no chat, a data da mensagem é automática. Evento posterior à referência é recusado.

## Dependências

| Grupo | Papel |
| --- | --- |
| Django | Sessões, autenticação, ORM, templates e comandos |
| LangChain Core / LCEL | Prompts, encadeamento e parsing |
| langchain-community e pypdf | Leitura de PDFs |
| langchain-text-splitters | Recorte dos documentos |
| langchain-chroma | Busca vetorial e persistência |
| langchain-openrouter | Modelo de geração |
| langchain-openai | Adaptador de embeddings pelo OpenRouter |
| filelock | Coordenação do índice |
| Pillow | Avatares |
| python-dotenv | Configuração privada |

Veja [requirements.txt](../requirements.txt). Para auditoria:

~~~powershell
python -m pip install -r requirements-dev.txt
python -m pip check
~~~

## Se falhar

| Sintoma | Conferir |
| --- | --- |
| pip aponta para outro usuário | Recriar a .venv e usar python -m pip |
| Chave ausente | .env local, sem compartilhar seu conteúdo |
| Host/segredo inválido em produção | Variáveis Django antes da inicialização |
| Índice desatualizado na avaliação | Sincronizar a base com autorização de API |
| “Não consegui consultar os documentos” | Classe do erro no terminal; é falha técnica |
| 429 | Esperar Retry-After, sem repetir POST automaticamente |

O caderno PDF já está entregue; ferramentas de autoria de PDF não são necessárias para executar o chat. [Produção e WSGI](operacao.md).
