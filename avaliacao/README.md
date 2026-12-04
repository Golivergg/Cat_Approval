# Avaliação e evidências

[Projeto](../README.md) · [Guias de teste](../docs/testes.md) · [Relatório para a banca](../docs/entrega/README.md)

**Comece pelo [painel de resultados](relatorios/index.html).** Os HTMLs explicam as conclusões; os JSONs guardam casos, respostas, fontes, configuração e hashes para reprodução.

## Resultados atuais

| Assunto | Resultado | Leitura | Dados |
| --- | --- | --- | --- |
| RAG — 12 novas | **12/12**, sem ajustes durante a rodada | [Análise](relatorios/rag/relatorio.html#calculos) | [Consolidado](relatorios/rag/calculos.json) |
| RAG — regressões | **19/20** conhecidas (fonte equivalente); **16/16 +2/2** anteriores/controles | [Mesma análise](relatorios/rag/relatorio.html#calculos) | [Mesmo consolidado](relatorios/rag/calculos.json) |
| Aplicação | **273/273** testes locais; sem API real | [Preparação e limites](../docs/operacao.md) | [Produção](relatorios/producao/resultado.json) |
| Manuais | Reteste 11–20 consistente, conforme relato do time | [Relato](relatorios/manuais/relatorio.html) | Sem percentual de acerto inventado |
| Segurança | Manipulação e triagem em cenários delimitados | [Painel](relatorios/index.html#seguranca) | [Manipulação](relatorios/seguranca/prompt_injection.json), [triagem](relatorios/seguranca/triagem.json) |
| Documentos | 20 PDFs revisados | [Base](../docs/documentos.md) | [Revisão](relatorios/documentos/revisao.json) |
| Dependências | Avisos do Chroma permanecem | [Situação](../docs/operacao.md) | [Auditoria da preparação](relatorios/producao/resultado.json) |

As notas não são somadas entre rodadas. Fonte equivalente foi considerada válida em leitura assistida por IA; a rubrica automática permanece 19/20. Não é validação humana independente nem aprovação de produção.

## Organização

~~~text
avaliacao/
├── casos_*.json                 perguntas e critérios automatizados
├── 20_perguntas_gabarito.json    gabarito do caderno
└── relatorios/
    ├── index.html              entrada para leitura
    ├── rag/                    análise atual e rodadas separadas
    ├── manuais/                observações do time
    ├── seguranca/              manipulação, auditoria e triagem
    ├── documentos/             revisão documental
    ├── dependencias/           auditorias de pacotes
    └── producao/               preparação e limites de implantação
~~~

Os históricos ficam dentro de cada assunto. [Mapa dos caminhos antigos](relatorios/indice_arquivos.json) preserva a rastreabilidade após a organização.

## Perguntas e gabaritos

- [20 perguntas](20_perguntas_gabarito.json), [casos automatizados](casos_20_perguntas.json) e [caderno PDF para teste manual](../output/pdf/perguntas_teste.pdf).
- [12 enunciados da rodada mais recente](casos_novos_financeiros.json).
- [16 enunciados anteriores e dois controles](casos_independentes_final.json). A rodada original com falhas continua em [independentes.json](relatorios/rag/independentes.json).
- [Desenvolvimento](casos_rag.json), [rodada de 28 casos](casos_avaliacao_final.json) e [13 enunciados daquela rodada](casos_independentes.json).
- Manipulação: [inicial](casos_prompt_injection.json) e [ampliada](casos_prompt_injection_ampliados.json).

Gabaritos e relatórios **não entram na base do RAG**. Um conjunto novo torna-se conhecido após executar; novos ajustes exigem reservar outros casos para avaliação independente do desenvolvimento.

## Novas execuções

Os comandos usam por padrão repeticao.json no assunto RAG e repeticao_seguranca.json, repeticao_prompt_injection.json ou repeticao_triagem.json no assunto segurança. Esses arquivos são saídas de trabalho, não substituem a evidência atual do painel.

Para preservar uma execução antes de substituí-la, escolha outra saída com --saida ou consolide-a com identificação de rodada. Evite criar relatórios HTML por tentativa. [Comandos completos](../docs/testes.md).

Diferencie teste automatizado, relato manual e leitura assistida. Falha técnica não conta como abstenção correta. Resultados antigos medem a configuração registrada naquela execução.
