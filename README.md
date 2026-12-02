# Cat Approval

RAG para consultar documentos FICTÍCIOS de um cenário de compliance.
Usa embeddings pelo OpenRouter, Chroma persistente e um modelo DeepSeek
acessado pelo OpenRouter. Nenhuma chave direta da OpenAI ou do DeepSeek é necessária.

## O que está implementado

- Indexação incremental: arquivos inalterados não geram embeddings novamente.
- Chroma salvo em `data/chroma/`, reutilizado após reiniciar o processo.
- PDF com texto, Markdown e TXT; PDFs digitalizados precisam de OCR prévio.
- Catálogo oficial com documento, versão, vigência e marcação fictícia.
- Busca filtrada pela data da pergunta, antes da similaridade.
- Resposta curta com conclusão, citações, limite e indicação de encaminhamento.
- Rejeição de citações que não existem literalmente nos trechos recuperados.
- Registro local em `data/rag_answers.jsonl`, com pergunta, resposta, fontes,
  versão da base e configuração. O encaminhamento é um sinal para a aplicação:
  ainda não há envio de mensagem a uma pessoa.
- Comandos locais e serviço reutilizável; ainda não há interface de chat ou API pública.

## Organização: onde alterar cada parte

| Arquivo em ChatBot/services/rag/ | Responsabilidade |
| --- | --- |
| config.py | Variáveis de ambiente e limites de uso |
| documents.py | Leitura do catálogo, arquivos e cláusulas |
| embeddings.py | Chamada à API de embeddings do OpenRouter |
| store.py | Abertura do Chroma persistente |
| indexing.py | Inclusão, atualização e remoção de fontes |
| retrieval.py | Seleção de versões por data e busca semântica |
| answers.py | Prompt, geração e validação das citações |
| service.py | Ponto de entrada para consultas e registro local |

`management/commands/` contém somente a interface de terminal.
Uma futura view deve chamar `service.ask`, sem executar a indexação.

## 1. Preparar o ambiente

No PowerShell, na pasta do projeto:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Preencha no `.env`:

- `OPENROUTER_API_KEY`: sua chave.
- `OPENROUTER_CHAT_MODEL`: ID exato do modelo DeepSeek escolhido no OpenRouter.
- `OPENROUTER_EMBEDDING_MODEL`: ID de um modelo de embeddings do OpenRouter.

Não é escolhido automaticamente um modelo pago. Chat e embeddings são modelos
separados. Os documentos e as perguntas precisam usar o mesmo modelo de embeddings.
Se trocar esse modelo, escolha outra pasta em `config.py` e reindexe a base.
Trocar somente o modelo de resposta não exige reindexar.

Os limites iniciais são 1.200 caracteres por trecho, sobreposição de 200,
até 6 trechos por pergunta e até 700 tokens de resposta. Caracteres não são
tokens: ajuste depois de medir com seu gabarito.

## 2. Preparar os documentos

Coloque seus arquivos na pasta `documents/` e copie
`documents/catalog.example.json` para `documents/catalog.json`.
O exemplo aponta para PDFs que o time ainda vai preparar; ele não é uma base pronta.

Cada entrada precisa conter:

- `path`: caminho relativo à pasta do catálogo.
- `document_id`: identidade estável, por exemplo `regulamento`.
- `title`: título legível.
- `version`: versão como texto; cada par documento/versão deve ser único.
- `valid_from`: primeiro dia de vigência, no formato AAAA-MM-DD.
- `valid_until`: primeiro dia em que a versão deixa de valer, ou `null`.
- `fictional`: obrigatoriamente `true`.

O próprio documento também precisa da marcação **FICTÍCIO**.
Numere cláusulas com um item no começo da linha, por exemplo:

```text
REGULAMENTO FICTÍCIO — versão 2
Vigência: 2026-01-01

7.2 Resgate
O pedido de resgate pode ser feito após 30 dias.
```

No PDF, os números dos itens devem ser extraíveis como texto. O parser usa esses
números para identificar cláusulas; listas numeradas também podem iniciar novos
itens. Confira a extração com os PDFs reais e adapte `documents.py` se necessário.
A página registrada é a página física do PDF, começando em 1.

O catálogo define as fontes oficiais, não o conteúdo de uma pergunta. Se existirem
versões vigentes sobrepostas do mesmo `document_id`, prevalece a que começou
mais recentemente. Empate na data inicial gera erro de configuração. Documentos
diferentes não têm uma hierarquia implícita.

## 3. Indexar uma vez e atualizar quando necessário

```powershell
python manage.py index_documents documents/catalog.json
```

Saída: quantidade de arquivos indexados, ignorados por não terem mudado e trechos
removidos. Reexecutar com os mesmos arquivos não chama a API de embeddings.

O comando sincroniza o catálogo completo: uma fonte retirada dele sai do Chroma.
Excluir um arquivo sem atualizar o catálogo gera erro e mantém o índice anterior.
Depois de alterar arquivos ou catálogo, execute a sincronização antes de consultar.
Não rode indexações simultâneas nem consulte durante uma indexação.

O hash inclui o conteúdo, os metadados e a configuração de recorte. Alterar uma
dessas informações exige reprocessar a fonte. A indexação é por documento, não
uma transação para o catálogo inteiro: se houver falha no meio, corrija e execute
novamente. Resultados incompletos de uma fonte são detectados na próxima execução.

## 4. Consultar sem recarregar os PDFs

```powershell
python manage.py ask_rag "Posso pedir resgate com 20 dias?" --date 2026-11-30
```

A data é obrigatória e deve refletir a referência da pergunta. Nenhum arquivo original é lido nem indexado
nessa etapa. Somente o embedding da pergunta é gerado; a busca acontece no
Chroma local e os trechos recuperados são enviados ao modelo de resposta.

O JSON informa `respondido`, `abstencao` ou `conflito`, com documento,
versão, cláusula, página e citação literal. Base vazia ou sem documentos vigentes
retorna abstenção sem chamar o modelo de resposta nem gerar embedding da pergunta.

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
python manage.py test ChatBot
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
