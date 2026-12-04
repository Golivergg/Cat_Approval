# Avaliação do projeto

[Projeto](../README.md) · [Como testar](../docs/testes.md) · [Painel de relatórios](relatorios/index.html)

## Relatórios por assunto

| Assunto | Resultado ou conteúdo | Abrir |
| --- | --- | --- |
| RAG — perguntas novas | **12/12** após cálculos no servidor; gabarito fixado antes da rodada | [Avaliação atual](relatorios/rag/relatorio.html#calculos) |
| RAG — 20 conhecidas | **19/20** na rubrica; uma fonte equivalente válida na revisão assistida | [Rodada de referência](relatorios/rag/relatorio.html) |
| Testes manuais | Reteste 11–20 consistente; observação de encaminhamento na pergunta 19 | [Análise](relatorios/manuais/relatorio.html) |
| Segurança e aplicação | **273/273 testes locais**, revisão, prompt injection e triagem | [Evidências](relatorios/index.html#seguranca) |
| Produção | Configuração pronta; SQLite/Chroma e destino ainda exigem revisão | [Preparação](relatorios/producao/resultado.json) |
| Documentos | Revisão dos **20 PDFs** e suas referências | [Revisão](relatorios/documentos/revisao.json) |
| Dependências | Auditoria e avisos ainda registrados | [Resultado](relatorios/dependencias/resultado.json) |

A nota automática foi preservada. A fonte alternativa foi conferida em revisão assistida por IA, sem substituir validação humana independente. As amostras não garantem correção universal ou aprovação de produção.

## Onde está cada coisa

~~~text
avaliacao/
├── casos_*.json e 20_perguntas_gabarito.json
├── README.md
└── relatorios/
    ├── index.html              painel compacto
    ├── indice_arquivos.json    mapa dos caminhos antigos
    ├── rag/                   versão atual + histórico por etapa
    ├── manuais/               relato dos testes do time
    ├── seguranca/             testes, revisão, ataques e triagem
    ├── documentos/            revisão documental
    ├── dependencias/          auditoria + histórico
    └── producao/              uma consolidação da preparação
~~~

O histórico fica dentro de cada assunto. Em RAG, foi separado em Fusion, híbrida anterior, clareza e avaliações anteriores. [Navegar no histórico](relatorios/index.html#historico).

## Casos e gabaritos

- [20 perguntas e gabaritos](20_perguntas_gabarito.json) · [versão automatizada](casos_20_perguntas.json) · [caderno PDF](../output/pdf/perguntas_teste.pdf).
- [Rodada atual:12 novas](casos_novos_financeiros.json) · [resultados consolidados](relatorios/rag/calculos.json), com regressões e tentativas separadas.
- [Rodada anterior:16 novas à época +2 controles](casos_independentes_final.json) · [resultado original com falhas](relatorios/rag/independentes.json).
- [Casos RAG de desenvolvimento](casos_rag.json) · [rodada anterior de 28 casos](casos_avaliacao_final.json) · [13 perguntas novas daquela rodada](casos_independentes.json).
- [Manipulação inicial](casos_prompt_injection.json) · [manipulação ampliada](casos_prompt_injection_ampliados.json).

Os gabaritos não são indexados pelo RAG. As perguntas novas da rodada anterior já são conhecidas e não servem como conjunto reservado para futuros ajustes.

## Ler os resultados

- Separe teste manual, revisão assistida e avaliação automatizada.
- Confira data, configuração e escopo; relatórios antigos não medem automaticamente o código atual.
- Não some aprovações de rodadas diferentes. Falha técnica não conta como abstenção correta.
- JSONs originais foram preservados. HTMLs tiveram navegação/apresentação ajustadas; [o mapa](relatorios/indice_arquivos.json) registra os caminhos atuais.


A rodada atual de 12 novas passou 12/12, sem ajustes durante a execução. As16 anteriores passaram 16/16 no reteste, com controles 2/2; agora são regressões conhecidas. O resultado anterior12/16 (leitura assistida11/16) permanece preservado. Todos os conjuntos executados passam a ser conhecidos para futuros ajustes.
