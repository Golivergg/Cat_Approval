# Cat Approval

Para desenvolver ou revisar mudanças, consulte o [contexto e as regras de segurança do projeto](CONTEXT.md).

RAG para consultar documentos FICTÍCIOS de um cenário de compliance.
O fluxo usa Chroma persistente e está preparado para conectar embeddings e
um modelo DeepSeek pelo OpenRouter. Nenhuma chave direta da OpenAI ou do DeepSeek é necessária.

## O que está pronto e o que falta

**O RAG completo ainda não está conectado aos modelos reais.** O exemplo para em
`embeddings = None`. Os testes usam embeddings e respostas simulados.

| Parte | Estado atual |
| --- | --- |
| Documentos | Lê o manifesto existente e usa os PDFs declarados nele. |
| Metadados | Associa documento, edição, cláusula, página, publicação, vigência e errata. |
| Indexação | Salva o Chroma e detecta PDFs novos, alterados ou retirados do manifesto. |
| Economia | PDFs inalterados não passam por nova extração nem por novos embeddings. |
| Atualização automática | A verificação está ligada ao retriever, antes da pergunta; não é um monitor em segundo plano. |
| Busca temporal | Seleciona regras por cláusula, data de referência e data do evento informadas. |
| Fontes | Mantém os metadados na resposta e verifica se as citações existem nos trechos. |
| Abstenção e conflito | Prompt e retorno estruturado preparados; sem evidência, JSON válido ou citação verificável, indica humano. |
| Embeddings | Falta escolher o modelo e implementar a conexão pelo OpenRouter. |
| LLM | Código com ChatOpenRouter escrito; falta executar e avaliar com o DeepSeek escolhido. |
| Encaminhamento humano | Só retorna `encaminhar_humano: true`; não notifica uma pessoa. |
| Aplicação | Ainda falta integrar com tela, API, conversas e usuários do Django. |

Ainda falta:

- Escolher e conectar o modelo de embeddings usando a chave do OpenRouter.
- Confirmar os IDs dos modelos e configurar limites de entrada e saída.
- Gerar a base real e executar o fluxo inteiro com modelos reais.
- Avaliar recuperação, interpretação, conflitos, abstenção e citações com o gabarito.
- Integrar o resultado ao chat e ao atendimento humano.
- Implementar registros persistentes das respostas e, para uma API pública,
  autenticação, limites de requisição e demais controles necessários.

O código **não cria nem atualiza o manifesto de documentos novos**: ele lê o
manifesto que acompanha a base. Um PDF não declarado fica fora da busca.
As datas são entradas explícitas; não são extraídas automaticamente da conversa.

Encontrar uma citação literal não prova que a conclusão está correta.
A decisão semântica de responder, reconhecer conflito ou pedir mais informações
ainda depende da LLM e precisa de avaliação real.

## Organização atual

A lógica continua em um único arquivo: `ChatBot/services/rag.py`.

- `carregar_fontes`: lê o manifesto e seleciona os PDFs autorizados.
- `preparar_trechos` e `separar_clausulas`: identificam edição, cláusula, página, regra e transição.
- `atualizar_base`: sincroniza apenas arquivos novos ou alterados.
- `recuperar_trechos`: seleciona a regra por cláusula e data antes da busca.
- `dados_fonte`: monta em um só lugar os dados da fonte usados no contexto e na resposta.
- `gerar_resposta` e `validar_resposta`: mantêm fontes e verificam as citações.

`ChatBot/tests.py` usa os PDFs reais e modelos simulados, sem chamadas pagas.

## 1. Preparar o ambiente

Instale o **Python 3.12 ou superior** no computador. O projeto utiliza apenas
um ambiente virtual local, chamado `.venv`.

No primeiro uso, abra o PowerShell na pasta do projeto e execute uma linha por vez:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

O comando de instalação inclui **Django** e todos os pacotes declarados em
`requirements.txt`:

| Pacote | Uso |
| --- | --- |
| Django | Aplicação web e comandos do projeto |
| langchain | Base para montar o fluxo RAG |
| langchain-community | Carregadores e integrações da comunidade |
| langchain-text-splitters | Divisão dos documentos em trechos |
| langchain-chroma | Integração com o Chroma; instala também o chromadb |
| langchain-openrouter | Conexão com a LLM pelo OpenRouter |
| pypdf | Leitura de PDFs com texto |
| python-dotenv | Leitura das variáveis do arquivo .env |

Para verificar a instalação:

```powershell
python -m pip --version
python -m django --version
python manage.py check
```

O caminho mostrado pelo pip deve estar dentro de `.venv` deste projeto.
Nas próximas vezes, basta ativar o ambiente com
`.\.venv\Scripts\Activate.ps1`. Se `requirements.txt` mudar, execute novamente
`python -m pip install -r requirements.txt`.

Se a ativação do PowerShell estiver bloqueada, você pode instalar e executar tudo
sem ativar o ambiente, usando diretamente seu Python:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
```

**Não copie a pasta `.venv` de outro computador e não a envie pelo Git.** Ela guarda
caminhos locais do Python. Compartilhe `requirements.txt`; cada pessoa cria sua
própria `.venv`. Um erro contendo o caminho de outro usuário indica que o ambiente
precisa ser recriado com o Python do computador atual.

Preencha no `.env`:

- `OPENROUTER_API_KEY`: sua chave.
- `OPENROUTER_CHAT_MODEL`: ID exato do modelo DeepSeek escolhido no OpenRouter.
- `OPENROUTER_EMBEDDING_MODEL`: ID de um modelo de embeddings do OpenRouter.

Não é escolhido automaticamente um modelo pago. Chat e embeddings são modelos
separados. Os documentos e as perguntas precisam usar o mesmo modelo de embeddings.
Se trocar esse modelo, altere `PASTA_CHROMA` no `rag.py` e reindexe a base.
Trocar somente o modelo de resposta não exige reindexar.

O recorte atual usa 1.000 caracteres por trecho e sobreposição de 200.
A busca retorna até seis trechos de regra e acrescenta suas transições.
O limite de tokens de saída da LLM ainda não foi configurado. As variáveis
RAG_* do .env.example ainda não são lidas pelo rag.py; hoje o recorte está
nas constantes do arquivo.

## 2. Base documental e cadastro automático

A base está em `documentos/output/CAT_ECONOMY/`.
O cadastro é lido de `04_documentacao/manifesto_documental.json`; não há
mais preenchimento de `DOCUMENTOS_INFO` no código.

São indexados os três manuais declarados em `versoes` e as cinco erratas
individuais declaradas em `erratas`. Gabarito, guia, caderno duplicado,
arquivos de produção e cópias editáveis ficam fora do índice.

**Um novo PDF precisa constar no manifesto para entrar na base.** Só colocá-lo
em uma pasta não o torna fonte oficial. Mantenha o manifesto junto das novas
edições e erratas; a leitura dos seus campos é automática.

Os manuais usam cabeçalhos como `01 | IDENTIDADE | CLÁUSULA 1.1`.
As erratas usam as seções `Redação substitutiva` e `Transição e aplicação`.
Formatos diferentes precisam de adaptação do leitor, sem adivinhar metadados.

## 3. Atualização, vigência e eventos

A cada consulta, o código verifica as assinaturas dos arquivos aprovados.
PDFs inalterados não passam por nova extração nem por novos embeddings.
Adicionar uma errata não regenera os embeddings dos manuais inalterados:
as janelas de aplicação por cláusula são calculadas em memória na busca.

`data_referencia` é a data da consulta normativa. Para um caso concreto,
informe também `data_evento`: conclusão da ordem, comunicação da pendência,
recebimento da reclamação, protocolo ou encerramento, conforme a cláusula.
Sem esse dado, a consulta é geral; o prompt solicita esclarecimento quando o
caso depende de um evento não informado. Essa interpretação ainda precisa
ser avaliada com o modelo escolhido e o gabarito.

Uma errata modifica apenas a cláusula indicada, sem invalidar todo o manual.
Regras de transição acompanham as cláusulas recuperadas como contexto
separado. Edição do PDF da errata e versão resultante do manual são campos
diferentes. Fontes de mesma prioridade não são descartadas por conveniência.

O `end` do manifesto é o último dia válido. Internamente, o intervalo usa
fim exclusivo; as citações mostram novamente o último dia válido.

A indexação sincroniza o manifesto completo e remove do Chroma fontes
retiradas dele. Se um arquivo declarado estiver ausente, gera erro antes de
alterar o índice. Execute um único processo de atualização por vez.

## 4. Estado da conexão e resposta

A conexão dos embeddings ainda está pendente: o exemplo contém
`embeddings = None` e para com uma mensagem até ser configurado.
A LLM usa `ChatOpenRouter` com as variáveis do `.env`.
Depois de configurar os embeddings, execute:

```powershell
python ChatBot/services/rag.py
```

O exemplo pede data de referência, data do evento opcional e pergunta.
O retorno contém status, conclusão, limite, fontes, datas e indicação de
atendimento humano. Essa indicação não envia uma mensagem a uma pessoa.
Ainda não há interface de chat, API pública ou registro persistente de respostas.

## Custos e limites atuais

A indexação usa a API de embeddings; a consulta usa embeddings da pergunta e
tokens do modelo de resposta. Perguntas repetidas ainda fazem novas chamadas:
não há cache de respostas. Não são enviados todos os PDFs ao DeepSeek.

O filtro de vigência é determinístico. A decisão semântica de responder, abster-se
ou reconhecer conflito ainda depende do modelo. A checagem de uma citação literal
não prova que ela sustenta a conclusão; a busca dos primeiros trechos pode deixar
de recuperar uma evidência ou conflito relevante.

O prompt trata documentos e perguntas como dados, sem autoridade para modificar
as regras. Isso é uma defesa inicial contra prompt injection, não garantia de
imunidade. Valide com tentativas em documentos e perguntas e registre o resultado
real do modelo escolhido. Os testes locais usam respostas simuladas para não gerar
custo e não substituem essa avaliação.

## Verificação e próximos incrementos

```powershell
python manage.py check
python -m unittest ChatBot.tests -v
```

Os testes cobrem persistência, reindexação, remoção, vigência, citações e contrato
de resposta usando embeddings e respostas simulados, sem consumir saldo.

Quando os documentos e os modelos forem escolhidos, falta executar uma avaliação
real com o gabarito do time: recuperação e resposta separadas, acertos e abstenções
com numerador e denominador, conflitos e ataques, incluindo perguntas reservadas
para a avaliação final. Interface, segurança de API pública e alertas de incidente
também são etapas futuras; esta implementação é a base de indexação e consulta.

Referências:
- [Notebook usado como base](https://github.com/langchain-ai/rag-from-scratch/blob/main/rag_from_scratch_1_to_4.ipynb)
- [ChatOpenRouter](https://reference.langchain.com/python/langchain-openrouter/chat_models/ChatOpenRouter)
- [Embeddings OpenRouter](https://openrouter.ai/docs/api_reference/embeddings)
- [Chroma com LangChain](https://docs.langchain.com/oss/python/integrations/vectorstores/chroma)
