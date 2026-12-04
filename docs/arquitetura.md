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
    I --> B["Vetor + BM25 + RRF + referências permitidas"]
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
| buscar_palavras | BM25 local nos trechos permitidos pela vigência |
| fundir_rankings | Combina as posições dos resultados por RRF |
| recuperar_trechos | Filtra vigência, combina vetor/BM25 e expande referências |
| executar_agente | Controla rodadas e decisões |
| calcular_prazo_documentado | Calcula prazos simples de resgate a partir do corte, crédito e calendário recuperados |
| executar_calculo_financeiro | Confere plano/dados/fontes e faz seis tipos de contas com Decimal |
| fontes_calculo / resposta_calculo | Seleciona evidências aplicáveis e monta saída curta sem reescrita numérica pela LLM |
| gerar_resposta | Usa prazo documental ou cadeia LangChain; encaminha planos de cálculo ao servidor |
| validar_resposta / reconhece_lacuna | Valida saída e algumas contradições explícitas de lacuna |
| responder_pergunta | Entrada compartilhada por web e terminal |
| carregar_modelos | Configura e reutiliza os clientes OpenRouter |

A LLM propõe ações. O código decide quais são permitidas, quais fontes podem ser vistas e quem pode acessar cada chat.

## Persistência e custo

Chroma fica em data/chroma/. A sincronização verifica arquivos antes das buscas; não há monitor de pasta em segundo plano. A assinatura inclui arquivo, metadados, recorte, modelo e versão do leitor. Fontes novas/alteradas geram embeddings; inalteradas reutilizam vetores; retiradas são removidas do índice.

O bloqueio de arquivo protege o índice. A chamada da LLM ocorre fora desse bloqueio e da transação de gravação das mensagens.

Cada rodada calcula um vetor da consulta e reutiliza-o nas referências. Combina até oito candidatos vetoriais e oito lexicais por RRF, selecionando até oito cláusulas antes da expansão. Não há geração prévia de reformulações. Perguntas repetidas ainda geram chamadas; não há cache geral de respostas.

A revisão de extração v3 invalida os três manuais uma vez. Erratas e complementos inalterados conservam a assinatura anterior.

## Autonomia limitada

| Controle | Limite |
| --- | --- |
| Rodadas | Até 2 por mensagem |
| buscar | Consulta de até 2.000 caracteres |
| solicitar_dados | Até 4 campos de lista permitida |
| Busca inicial | Até 8 candidatos vetoriais + 8 BM25; RRF seleciona até 8 cláusulas |
| Chamadas de geração | Até 2 decisões/respostas por mensagem |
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

buscar e calcular são intermediários. Abstenção e pedido de dados ocultam fontes na tela; conflitos podem exibir as evidências. Citação literal não prova correção semântica.


## Clareza na geração

O prompt orienta resposta direta primeiro, termos cotidianos e cálculos em etapas curtas.
A conclusão simples tem preferência de concisão, sem truncamento que elimine condições.
O campo limite pode ficar vazio em respondido quando não houver ressalva adicional; a tela
já o oculta nesse caso. Fontes e citações continuam obrigatórias e literais. O ajuste de estilo foi independente do Fusion; a recuperação permanece híbrida e não exige reindexação.


A instrução de concisão preserva limites inclusivos, marcos de contagem e valores.
Quando a conclusão já diz antes de tributos, o campo limite não deve repetir
a mesma ressalva. A preferência de tamanho não é truncamento automático.

O ajuste de estilo atua na geração; a busca híbrida abaixo atua na recuperação.

## Busca híbrida: vetores + BM25

A consulta original é enviada ao modelo de embeddings uma vez por rodada. Em paralelo lógico, buscar_palavras pontua a presença e raridade de palavras, códigos e horários nos trechos permitidos, usando BM25 (k1=1,5; b=0,75), com normalização de acentos e remoção de palavras comuns. O processamento lexical é local, sem API ou dependência nova.

fundir_rankings combina as duas listas por RRF, constante 60, com uma contribuição por regra/fonte em cada ranking. Chunks repetidos não multiplicam os pontos da mesma cláusula. Documentos distintos permanecem distintos, inclusive para detectar conflitos. Os trechos selecionados seguem a expansão anterior de cláusulas e referências.

Isso substituiu o RAG Fusion com duas reformulações geradas pela LLM. O RRF permanece como algoritmo de combinação das duas buscas; não há mais geração de variações da pergunta. O limite volta a duas chamadas de geração/decisão por mensagem, mantendo duas rodadas de recuperação.

A seleção de fontes e vigência acontece antes de pontuar BM25 ou buscar vetores. Datas, permissões e ações continuam decididas pelo servidor. Não há reindexação dos PDFs. O acervo atual é pequeno; nesta implementação, os textos persistidos são lidos e pontuados por consulta, sem índice lexical persistente separado. Reavaliar essa etapa quando o acervo crescer.

A identificação inicial de data do evento cobre datas explicitamente ligadas a pedido, ordem ou protocolo apresentado/recebido/protocolado. Não infere a data a partir da aquisição, rejeita datas inválidas/futuras e deixa ambiguidades para esclarecimento ou a decisão limitada do agente. Casos fora desse formato continuam usando o fluxo anterior. O prompt também distingue falta de cotação fornecível pelo usuário de ausência de regra documental: pede preco_cota quando necessário.

A estratégia combina correspondência textual e semântica. [Referência técnica sobre busca híbrida e RRF](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking). O projeto não depende do serviço Azure.

## Prazos com cálculo documental

calcular_prazo_documentado trata perguntas simples em português com pedido completo, um produto (CAT Reserva ou Planejado), uma data DD/MM/AAAA e uma hora explícitas. Lê corte e deslocamento de crédito em CAT-LIQ-001 1.1 e calendário/feriados em 1.2, somente nas regras recuperadas válidas para o evento. As constantes financeiras não ficam fixas no código.

O resultado traz uma data curta e citações literais, validadas pelo mesmo parser do RAG. Não chama a LLM para escolher ou redigir a data nesse fluxo. Limite inclusivo, fim de semana e feriado têm testes próprios; alterar corte ou prazo no texto altera o cálculo.

Sem calendário ou regra completa no padrão suportado, com versões concorrentes, data futura/ambígua, idioma inglês ou pergunta mista/negada, a função devolve o controle ao agente. Não interpreta qualquer regulamento livre nem substitui todos os cálculos financeiros. Casos fora do formato ainda podem exigir revisão da geração.

## Cálculos financeiros no servidor

A LLM pode retornar somente um plano com status calcular, operação e dados. As operações permitidas são compra, venda, orcamento, resgate_planejado, meta_planejado e desdobramento. O servidor usa Decimal, arredonda por componente conforme a fonte e monta o texto sem pedir que a LLM refaça as contas.

Os campos numéricos precisam corresponder a números fornecidos em falas do usuário. Total derivado de quantidade e preço unitário só é aceito se o servidor comprovar a combinação explícita. Histórico do assistente e exemplos documentais não fornecem operandos. Ainda há dependência da extração correta: presença numérica não prova associação semântica do campo.

Tarifa fixa/percentual vêm de CAT-TAR-001 1.2; arredondamento de 1.1; desconto e idade-limite de CAT-SAI-001 1.1; desdobramento de CAT-PRO-001 1.2. Rateio e execução parcial incluem CAT-ACO-001. A recuperação adiciona essas cláusulas sob a mesma seleção de vigência, sem embeddings extras nem reindexação.

Contrato fechado: sem expressões arbitrárias, eval, SQL, acesso externo ou transações. Falta de fonte gera busca limitada/abstenção; plano inválido pode pedir nova extração dentro das duas rodadas e depois confirmação de dados. A função não interpreta qualquer regulamento livre. Mudança de formato não reconhecida bloqueia o cálculo, exigindo adaptação ou revisão.

[18 testes financeiros](../ChatBot/tests/rag/test_calculos_financeiros.py) cobrem custo, rateio, fronteiras, orçamento, meta, desdobramento, alteração de tarifa na fonte, números de origem inválida, fontes futuras/concorrentes e contrato fechado. [Resultados](../avaliacao/relatorios/rag/relatorio.html#calculos).
