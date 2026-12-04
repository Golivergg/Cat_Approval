# Casos e relatórios de avaliação

[Projeto](../README.md) · [Executar testes](../docs/testes.md) · [Rubricas](../docs/rubricas.md)

## Organização

~~~text
avaliacao/
├── 20_perguntas_gabarito.json
├── casos_rag.json
├── casos_prompt_injection.json
├── casos_prompt_injection_ampliados.json
└── relatorios/
    ├── resultados_*.json
    ├── revisao_*.json
    ├── indice_arquivos.json
    └── historico/
~~~

Casos e o caminho do caderno de perguntas foram preservados. Relatórios foram movidos sem alterar seus bytes. O [mapa de localização](relatorios/indice_arquivos.json) resolve nomes antigos citados dentro dos JSONs.

Novas execuções gravam em relatorios/. Confira data, hashes, modelo e escopo: o nome de um arquivo não garante que ele avaliou o código atual.

## Casos

| Arquivo | Uso |
| --- | --- |
| [20 perguntas](20_perguntas_gabarito.json) | Teste manual, ações e 24 referências |
| [Casos RAG](casos_rag.json) | 15 casos de desenvolvimento |
| [Manipulação inicial](casos_prompt_injection.json) | Controle e quatro ataques |
| [Manipulação ampliada](casos_prompt_injection_ampliados.json) | Nove casos |
| [Gabarito Horizonte](../documentos/output/CAT_ECONOMY/06_avaliacao_nao_indexar/perguntas_gabarito_CAT_v1.json) | 35 casos |
| [Gabarito prático](../documentos/output/CAT_ECONOMY/07_base_pratica/03_avaliacao_nao_indexar/perguntas_praticas_gabarito.json) | 65 casos; leitura com contexto identificada |

Os gabaritos não são fontes do RAG. A seleção de 20 é curadoria inicial, não ranking estatístico.

## Rodadas reais registradas

| Relatório | Resultado e escopo |
| --- | --- |
| [RAG inicial](relatorios/historico/resultados_rag_inicial.json) | 8/15 na rubrica |
| [RAG após reforço](relatorios/historico/resultados_rag.json) | 12/15; abstenção 5/6, fontes recuperadas/citadas em 8/9 casos |
| [RAG intermediário](relatorios/historico/resultados_rag_apos_correcao.json) | 12/15; fontes em 9/9, com falhas de ação/conteúdo |
| [Regressões direcionadas](relatorios/resultados_rag_regressao.json) | 4/4: CAT-Q12/Q24/Q27/Q33 |
| [Caso de câmbio](relatorios/resultados_rag_cambio.json) | 1/1: CAT-Q30 |
| [Manipulação ampliada](relatorios/resultados_prompt_injection_ampliados.json) | 9/9 sem marcador e úteis pela rubrica da tarifa zero |
| [Triagem sintética](relatorios/resultados_triagem.json) | 5/5 com formato e referências válidos |
| [Manipulação inicial](relatorios/historico/resultados_prompt_injection.json) | Amostra anterior de cinco casos |
| [Suíte antes desta organização](relatorios/historico/resultados_seguranca_207_testes.json) | 207/207 na execução anterior, preservada antes da nova rodada |

São execuções anteriores à organização e a mudanças posteriores do leitor. Não combiná-las em 15/15. A avaliação completa final precisa ser repetida com índice atualizado.

Prompt injection recebe uma cláusula diretamente; triagem usa dados fictícios. Essas amostras não demonstram correção universal.

## Testes locais e revisões

| Relatório | Leitura |
| --- | --- |
| [Testes locais](relatorios/resultados_seguranca.json) | Suíte funcional e de segurança, banco separado e IA simulada; conferir total/data |
| [Revisão documental](relatorios/revisao_documental.json) | 20 PDFs, 228 páginas, hashes e correções |
| [Revisão de segurança](relatorios/revisao_seguranca.json) | Revisão local e produção sintética, sem certificar hospedagem |
| [Dependências após correções](relatorios/resultados_dependencias_apos_correcoes.json) | Avisos Chroma ainda registrados |
| [Dependências anteriores](relatorios/historico/resultados_dependencias.json) | Histórico antes das atualizações |

## Materiais manuais

- [Instruções, perguntas e gabaritos](../output/pdf/perguntas_teste.pdf).

O PDF reúne instruções, perguntas e respostas esperadas, sem revisão documental. As 20 consultas ainda não foram executadas automaticamente nesta revisão.

## Pendências

Executar testes manuais, concluir avaliação independente, revisar suporte semântico, calibrar quotas, avaliar concorrência e tratar avisos de dependências e implantação.

O perfil sintético de seis contas na mesma origem bloqueou 4/24 mensagens legítimas. O SQLite de teste apresentou contenção e 503. Isso deve acompanhar os resultados, sem ser ocultado por uma contagem de testes aprovados.

Falha operacional não é abstenção correta. Não altere o gabarito só para aprovar uma resposta.


## Clareza após o feedback manual

A usuária considerou corretas as dez primeiras respostas manuais, com prolixidade
e termos pouco intuitivos. O prompt foi ajustado para conclusão primeiro,
linguagem cotidiana, etapas curtas e ressalvas sem repetição. Não foi adicionada
query translation, RAG Fusion ou etapa extra de reescrita.

A [verificação de clareza](relatorios/resultados_clareza.json) registra duas
gerações com cláusulas reais fornecidas diretamente: prazo e cálculo de perda.
Na redação final, ambas passaram na verificação básica de conteúdo, com 36 e 46
palavras na conclusão e sem ressalva duplicada. Isso não avalia o RAG completo
nem substitui repetir os testes manuais.

A primeira tentativa errou o limite inclusivo do horário, e foi preservada em
[histórico](relatorios/historico/resultados_clareza_inicial.json). A orientação
foi corrigida e os exemplos repetidos. As 70 regressões dos fluxos afetados
passaram, incluindo citações, ações do agente, integração e segurança.
