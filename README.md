# Cat Approval

Para desenvolver ou revisar mudanças, consulte o [contexto e as regras de segurança do projeto](CONTEXT.md).

RAG para consultar documentos FICTÍCIOS de um cenário de compliance.
O fluxo usa Chroma persistente e está preparado para conectar embeddings e
um modelo DeepSeek pelo OpenRouter. Nenhuma chave direta da OpenAI ou do DeepSeek é necessária.

## O que está pronto e o que falta

**As conexões estão configuradas para os modelos escolhidos.** Preencha a chave
no `.env` antes de executar. Os testes usam transporte e respostas simulados;
o fluxo com os modelos reais ainda precisa ser avaliado.

| Parte | Estado atual |
| --- | --- |
| Documentos | Lê o manifesto existente e usa os PDFs declarados nele. |
| Metadados | Associa documento, edição, cláusula, página, publicação, vigência e errata. |
| Indexação | Salva o Chroma e detecta PDFs novos, alterados ou retirados do manifesto. |
| Economia | PDFs inalterados não passam por nova extração nem por novos embeddings. |
| Atualização automática | A verificação está ligada ao retriever, antes da pergunta; não é um monitor em segundo plano. |
| Busca temporal | Seleciona regras por cláusula, data automática da mensagem e data do evento opcional. |
| Fontes | Mantém os metadados na resposta e verifica se as citações existem nos trechos. |
| Abstenção e conflito | Prompt e retorno estruturado preparados; sem evidência, JSON válido ou citação verificável, indica humano. |
| Embeddings | Qwen `qwen/qwen3-embedding-8b` configurado pelo OpenRouter. |
| LLM | DeepSeek `deepseek/deepseek-v4.1-flash-1017` configurado; avaliação real pendente. |
| Encaminhamento humano | Só retorna `encaminhar_humano: true`; não notifica uma pessoa. |
| Aplicação | Formulário do Django integrado; respostas e fontes salvas no histórico da conta ou visitante. |

Ainda falta:

- Preencher sua chave no `.env` e validar os modelos com chamadas reais.
- Avaliar os limites de entrada e saída; a saída já está limitada por `RAG_MAX_ANSWER_TOKENS`.
- Gerar a base real e executar o fluxo inteiro com modelos reais.
- Avaliar recuperação, interpretação, conflitos, abstenção e citações com o gabarito.
- Implementar o encaminhamento efetivo para uma equipe humana; a indicação já aparece no chat.
- Definir controle global de volume das consultas, métricas e alertas para produção.
  Autorização de chats, CSRF e limite de tamanho continuam aplicados no Django.

O código **não cria nem atualiza o manifesto de documentos novos**: ele lê o
manifesto que acompanha a base. Um PDF não declarado fica fora da busca.
A data de referência é capturada automaticamente quando a pergunta é recebida,
no fuso America/Sao_Paulo. A data de um evento específico continua sendo uma
entrada opcional; ela não é extraída automaticamente do texto da conversa.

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
- `responder_pergunta`: entrada compartilhada pelo chat Django e pelo terminal.
- `carregar_modelos`: configura e reutiliza os clientes dos modelos no servidor.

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
| langchain-openai | Adaptador compatível para embeddings do Qwen via OpenRouter |
| filelock | Evita atualizações simultâneas do mesmo índice |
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
A saída da LLM usa `RAG_MAX_ANSWER_TOKENS`, com padrão de 700 tokens. A conexão solicita raciocínio desativado e resposta em JSON, reservando esse limite para a resposta e suas citações.
As demais variáveis RAG_* do .env.example ainda não são lidas pelo rag.py;
o recorte e a quantidade de trechos permanecem nas constantes e na busca.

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

### Linha Cotidiano adicionada em 03/12/2026

O acervo original foi preservado. O carregador também lê o cadastro explícito
`documentos/output/CAT_ECONOMY/07_base_pratica/manifesto_pratico.json`, quando
presente. Ele autoriza 12 PDFs financeiros novos, com identidade documental
própria, datas e cláusulas. A nova linha em reais não altera a Estrutura
Horizonte em dólares: preços, carência, tarifas e liquidação são específicos
do produto. Um complemento não pode usar a identidade do manual principal.

O guia de leitura e o inventário estão em `07_base_pratica/05_documentacao`.
Os 65 casos de desenvolvimento ficam em `03_avaliacao_nao_indexar`.
Dois distratores editoriais ficam em `04_distratores_nao_indexar`, fora do
índice padrão, para ensaios isolados de relevância. O caderno de leitura,
fontes editáveis, gabaritos e distratores não são fontes autorizadas.

Cada página dos complementos inicia uma cláusula, depois do cabeçalho visual.
A sincronização existente incluirá os novos PDFs na próxima consulta que
atualizar a base. A geração de embeddings usa o provedor configurado; os
testes `ChatBot.test_base_pratica` verificam compatibilidade sem API paga.

A cada consulta, o código verifica as assinaturas dos arquivos aprovados.
PDFs inalterados não passam por nova extração nem por novos embeddings.
Adicionar uma errata não regenera os embeddings dos manuais inalterados:
as janelas de aplicação por cláusula são calculadas em memória na busca.

`data_referencia` é a data de recebimento da pergunta, capturada automaticamente
no horário de São Paulo. Para um caso concreto, a função de busca aceita
também `data_evento`: conclusão da ordem, comunicação da pendência,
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

O `.env.example` já contém os IDs do Qwen e do DeepSeek escolhidos.
Preencha `OPENROUTER_API_KEY` no seu `.env`. A mesma chave é usada nas duas
chamadas. `OpenAIEmbeddings` funciona como cliente compatível: o endpoint é
`https://openrouter.ai/api/v1`, e o modelo chamado é o Qwen pelo OpenRouter.
Não é necessária uma chave direta da OpenAI.

Na primeira pergunta, os PDFs aprovados são indexados e há consumo da API de
embeddings. As próximas consultas reutilizam os arquivos inalterados. Execute:

```powershell
python ChatBot/services/rag.py
```

O exemplo pede apenas a pergunta. A data de referência é preenchida
automaticamente no recebimento da mensagem; a data do evento fica vazia.
A coleta de datas de casos históricos durante a conversa ainda não foi integrada.
O retorno contém status, conclusão, limite, fontes, datas e indicação de
atendimento humano. Essa indicação não envia uma mensagem a uma pessoa.
O chat Django está integrado e salva as respostas com fontes. Ainda não há
uma API REST independente nem encaminhamento automático a uma equipe.

## 5. Usar pela aplicação Django

Com a chave no .env e o ambiente ativado:

```powershell
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Abra http://127.0.0.1:8000/ e envie uma mensagem no formulário existente.
A mensagem do usuário aparece imediatamente. O envio ocorre em segundo plano e, quando o RAG termina, a caixa do bot aparece com conclusão, limite da informação, data de referência,
fontes e indicação de revisão humana. A primeira consulta pode demorar mais para
indexar a base. O servidor processa a resposta completa, sem streaming; a tela permanece interativa durante a espera. A pergunta e a resposta são salvas juntas ao terminar. Em falha de rede, recarregue antes de reenviar para conferir se já foram salvas.

As fontes ficam em uma área expansível da mensagem. A resposta e seus metadados
são salvos em MensagemChatBot.resposta_rag e continuam disponíveis ao recarregar
o chat. Visitantes mantêm as regras anteriores de sessão, aba e expiração.
Cumprimentos, agradecimentos e despedidas simples recebem respostas locais, sem consumir a API.
Se houver cumprimento junto de uma dúvida, a resposta cumprimenta e mantém a consulta ao RAG, com fontes ou indicação de revisão humana.

O RAG usa memória curta do mesmo chat: até seis mensagens anteriores, com até 1.500 caracteres cada e 6.000 no total. O histórico já salvo é reutilizado ao reabrir a conversa, sem misturar contas ou abas de visitantes. Isso acrescenta contexto às consultas e consome tokens de entrada, sem uma chamada extra de resumo. A extração automática de datas do evento ainda não foi implementada.

A chave fica no servidor. Alterações no .env exigem reiniciar o Django para
recriar os clientes dos modelos. Falhas do serviço exibem uma mensagem genérica
e permitem tentar novamente sem mostrar detalhes internos ou credenciais.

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
python manage.py test ChatBot.tests ChatBot.test_chat_rag ChatBot.test_seguranca
```

Os testes cobrem persistência, reindexação, remoção, vigência, citações e contrato
de resposta usando embeddings e respostas simulados, sem consumir saldo.

Quando os documentos e os modelos forem escolhidos, falta executar uma avaliação
real com o gabarito do time: recuperação e resposta separadas, acertos e abstenções
com numerador e denominador, conflitos e ataques, incluindo perguntas reservadas
para a avaliação final. Segurança de implantação pública, controle global de
volume e alertas de incidente também precisam de avaliação antes de produção.

Referências:
- [Notebook usado como base](https://github.com/langchain-ai/rag-from-scratch/blob/main/rag_from_scratch_1_to_4.ipynb)
- [ChatOpenRouter](https://reference.langchain.com/python/langchain-openrouter/chat_models/ChatOpenRouter)
- [Embeddings OpenRouter](https://openrouter.ai/docs/api_reference/embeddings)
- [Chroma com LangChain](https://docs.langchain.com/oss/python/integrations/vectorstores/chroma)

Os chats recebem automaticamente um título de até 72 caracteres a partir da primeira pergunta, sem chamada adicional à IA. Cumprimentos não fixam o tema; o título permanece no histórico e é atualizado na barra lateral sem recarregar a tela.

O agente usa a mesma LLM e pode reformular uma busca ou solicitar dados mínimos. O limite é de duas rodadas por mensagem, com no máximo duas chamadas à LLM; cada rodada pode acompanhar referências documentais limitadas. Os embeddings apenas localizam trechos. Fontes, vigência e citações permanecem sob validação do servidor. O status solicitar_dados mantém a conversa aberta, sem fontes e sem encaminhamento humano automático. Não há acesso à web nem execução de operações.
