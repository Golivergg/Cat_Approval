# Arquitetura e agente de consulta

[Projeto](../README.md) · [Fontes](documentos.md) · [Segurança](seguranca.md)

## Django e LangChain no mesmo fluxo

~~~mermaid
flowchart TD
    U["Mensagem no navegador"] --> D["POST: sessão, CSRF, quotas e propriedade"]
    D --> R["responder_pergunta"]
    R --> C{"Conversa simples?"}
    C -->|sim| S["Resposta local"]
    C -->|dúvida documental| A["executar_agente: até 2 rodadas"]
    A --> I["Índice persistente + seleção temporal"]
    I --> B["Busca e referências permitidas"]
    B --> L["Prompt LCEL + LLM + parser"]
    L --> V["Validação no servidor"]
    V -->|buscar, se permitido| A
    V -->|responder, esclarecer ou abster| H["Histórico e tela / suporte"]
    S --> H
~~~

O agente usa um loop Python limitado em [rag.py](../ChatBot/services/rag.py). A geração usa LangChain Expression Language: prompt, modelo e parser encadeados. O fluxo de partida veio do [notebook informado pelo time](https://github.com/langchain-ai/rag-from-scratch/blob/main/rag_from_scratch_1_to_4.ipynb), acrescido de persistência, fontes, datas, memória, decisões e integração web.

## Mapa do código

| Local | Responsabilidade |
| --- | --- |
| [views.py](../ChatBot/views.py) | Chat, autenticação, histórico e suporte |
| [urls.py](../ChatBot/urls.py) | Rotas |
| [models.py](../ChatBot/models.py) | Chats, mensagens, suporte, contadores, auditoria e triagem |
| [middleware.py](../ChatBot/middleware.py) | Idioma, auditoria, administração e limites |
| [rag.py](../ChatBot/services/rag.py) | Pipeline documental completo |
| [auditoria.py](../ChatBot/services/auditoria.py) | Eventos e detecção por regras |
| [triagem.py](../ChatBot/services/triagem.py) | Análise administrativa com IA |
| [visitantes.py](../ChatBot/services/visitantes.py) | Vínculos de sessão/aba e expiração |
| [settings.py](../compliance/settings.py) | Ambientes, banco e controles |
| [Templates](../ChatBot/templates/pages/) e [estáticos](../ChatBot/static/chatbot/) | Interface |

## Etapas do rag.py

| Função | O que faz |
| --- | --- |
| carregar_fontes | Lê os manifestos e seleciona PDFs autorizados |
| preparar_trechos / separar_clausulas | Identifica edição, cláusula, página, regra e transição |
| atualizar_base | Compara assinaturas e sincroniza fontes |
| recuperar_trechos | Filtra vigência, busca e expande referências |
| executar_agente | Controla rodadas e decisões |
| gerar_resposta | Monta os dados e executa a cadeia LangChain |
| validar_resposta / reconhece_lacuna | Valida saída e algumas contradições explícitas de lacuna |
| responder_pergunta | Entrada compartilhada por web e terminal |
| carregar_modelos | Configura e reutiliza os clientes OpenRouter |

A LLM propõe ações. O código decide quais são permitidas, quais fontes podem ser vistas e quem pode acessar cada chat.

## Persistência e custo

Chroma fica em data/chroma/. A sincronização verifica arquivos antes das buscas; não há monitor de pasta em segundo plano. A assinatura inclui arquivo, metadados, recorte, modelo e versão do leitor. Fontes novas/alteradas geram embeddings; inalteradas reutilizam vetores; retiradas são removidas do índice.

O bloqueio de arquivo protege o índice. A chamada da LLM ocorre fora desse bloqueio e da transação de gravação das mensagens.

Cada rodada calcula uma vez o vetor da consulta e o reutiliza nas buscas por referências. Perguntas repetidas ainda geram chamadas; não há cache geral de respostas.

A revisão de extração v3 invalida os três manuais uma vez. Erratas e complementos inalterados conservam a assinatura anterior.

## Autonomia limitada

| Controle | Limite |
| --- | --- |
| Rodadas | Até 2 por mensagem |
| buscar | Consulta de até 2.000 caracteres |
| solicitar_dados | Até 4 campos de lista permitida |
| Busca inicial | Até 6 trechos |
| Referências de documentos | Até 3 documentos, 2 trechos por busca |
| Referências internas | Até 3 referências explícitas, mesma identidade e vigência |
| Partes de cláusula | Até 3 partes buscadas por regra, com orçamento de expansão |
| Contexto acumulado do agente | Até 18 trechos |
| Recorte | 1.000 caracteres / sobreposição de 200 |
| Saída | RAG_MAX_ANSWER_TOKENS, padrão 700 |

Transições têm seu fluxo específico. O agente não recebe ferramentas para SQL, arquivos privados, movimentação financeira ou outros chats.

## Datas e memória

A referência é a data de recebimento em America/Sao_Paulo. Datas explícitas em AAAA-MM-DD ou DD/MM/AAAA nas falas do usuário podem orientar nova busca. Para o agente mudar o evento, a data precisa estar no texto do usuário e não pode ser futura. Ao mudar a data, os trechos anteriores são descartados.

A memória usa até seis mensagens do mesmo chat, até 1.500 caracteres por mensagem e 6.000 no total. Só falas do usuário complementam a busca; respostas do bot não são evidência documental.

## Interface e registro

A mensagem aparece imediatamente e o POST espera a resposta completa, sem streaming. Título deriva da primeira pergunta temática. Saudações simples podem ter resposta local; saudação com dúvida mantém o RAG.

Há visitantes por sessão/aba, suporte humano separado e interface em português/inglês. O histórico de suporte não alimenta a memória do RAG.

MensagemChatBot salva conteúdo, autoria, data e resposta_rag. Pergunta e resposta são gravadas juntas após a consulta.

| Estado | Retorno |
| --- | --- |
| respondido | Conclusão com fonte validada |
| solicitar_dados | Pergunta específica; conversa continua |
| abstencao | Lacuna e oferta de suporte |
| conflito | Divergência com evidências e revisão |
| conversa | Resposta local |
| erro | Falha técnica, sem regra confirmada |

buscar é intermediário. Abstenção e pedido de dados ocultam fontes na tela; conflitos podem exibir as evidências. Citação literal não prova correção semântica.


## Clareza na geração

O prompt orienta resposta direta primeiro, termos cotidianos e cálculos em etapas curtas.
A conclusão simples tem preferência de concisão, sem truncamento que elimine condições.
O campo limite pode ficar vazio em respondido quando não houver ressalva adicional; a tela
já o oculta nesse caso. Fontes e citações continuam obrigatórias e literais. A mudança não
adiciona buscas, reescrita por outra LLM ou reindexação.


A instrução de concisão preserva limites inclusivos, marcos de contagem e valores.
Quando a conclusão já diz antes de tributos, o campo limite não deve repetir
a mesma ressalva. A preferência de tamanho não é truncamento automático.

Query translation e RAG Fusion são opções para dificuldades de recuperação;
a mudança atual atua na geração e não introduz buscas extras.
[Referência LangChain sobre transformação de consultas](https://www.langchain.com/blog/query-transformations).
