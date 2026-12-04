# Testes e avaliação

[Projeto](../README.md) · [Painel de resultados](../avaliacao/relatorios/index.html) · [Casos e gabaritos](../avaliacao/README.md)

## Resultado atual registrado

| Verificação | Resultado | Evidência |
| --- | --- | --- |
| Perguntas novas após cálculos no servidor | **12/12**, sem ajustes durante a rodada; fontes 10/10, abstenção 1/1 e dados 1/1 | [Análise](../avaliacao/relatorios/rag/relatorio.html#calculos) |
| Regressão das 16 anteriores + controles | **16/16 +2/2**; falhas originais preservadas | [Consolidado](../avaliacao/relatorios/rag/calculos.json) |
| 20 perguntas do caderno | **19/20** na rubrica fixa; uma citação equivalente válida na revisão assistida | [RAG](../avaliacao/relatorios/rag/relatorio.html) |
| Suíte local completa | **273/273**, com modelos simulados; inclui configuração de produção | [Resultado único de produção](../avaliacao/relatorios/producao/resultado.json) |
| Testes manuais | Cerca de seis divergências iniciais relatadas; ajustes de busca e clareza registrados | [Relato do time](../avaliacao/relatorios/manuais/relatorio.html) |

Revisão assistida por IA não é validação humana independente. A estimativa manual não foi convertida em percentual de acerto.

## Verificar código e interface, sem API

~~~powershell
python manage.py check
python manage.py test ChatBot
node ChatBot/tests/aplicacao/test_interface_limites.cjs
~~~

Para gerar uma repetição da suíte sem sobrescrever a evidência registrada:

~~~powershell
python manage.py avaliar_seguranca --saida avaliacao/relatorios/seguranca/repeticao_seguranca.json
~~~

Os arquivos agora ficam em uma única pasta:

~~~text
ChatBot/tests/
├── rag/          documentos, busca, agente, cálculos e injeção
├── aplicacao/    chat, idioma, suporte e interface
├── seguranca/    acesso, auditoria, quotas, triagem e produção
├── avaliacao/    medição e comandos
└── apoio.py      simuladores compartilhados
~~~

Para executar apenas um assunto, use python manage.py test ChatBot.tests.rag, ou substitua por aplicacao, seguranca ou avaliacao. Nenhum teste foi apagado para reduzir a lista. O comando avaliar_seguranca continua descobrindo toda a suíte.

## Repetir as 20 perguntas com modelo real

~~~powershell
python manage.py avaliar_rag --usar-api --casos avaliacao/casos_20_perguntas.json --saida avaliacao/relatorios/rag/repeticao.json
~~~

Consome créditos. O comando usa os mesmos casos/gabaritos do caderno, um caso por conversa, e snapshot dos vetores existentes. O modelo recebe a pergunta, não o gabarito. Se o índice estiver desatualizado, sincronize antes com python manage.py index_documents --usar-api.

O comando registra ação, conteúdo por padrões, recuperação/citação das fontes esperadas, encaminhamento, configuração e hashes. Falhas técnicas contam como falhas. Os padrões aproximam acerto e podem deixar passar contradições; confira também o conteúdo e a sustentação das citações.

Para repetir só alguns casos, acrescente --ids T20-05 T20-06 T20-07. Use outra saída para preservar cada rodada.

## Segurança e triagem com modelo real

~~~powershell
python manage.py avaliar_prompt_injection --usar-api --casos avaliacao/casos_prompt_injection_ampliados.json --saida avaliacao/relatorios/seguranca/repeticao_prompt_injection.json
python manage.py avaliar_triagem --usar-api --saida avaliacao/relatorios/seguranca/repeticao_triagem.json
~~~

Também consomem créditos. Manipulação usa fontes controladas fornecidas ao modelo; triagem usa alertas sintéticos. Não equivalem a pentest, imunidade a ataques ou validação completa da interpretação dos logs.

## Conferir pela interface

1. Abra o [caderno com perguntas e gabaritos](../output/pdf/perguntas_teste.pdf).
2. Use novo chat por caso e copie somente a pergunta.
3. Compare conteúdo, fonte, vigência e ação; aceite redação equivalente.
4. Confira continuidades e memória em uma rodada separada.

O [relatório manual](../avaliacao/relatorios/manuais/relatorio.html) registra as observações do grupo e as intervenções. Resultados automatizados posteriores são evidência separada.

## Dependências e limites conhecidos

~~~powershell
python -m pip install -r requirements-dev.txt
python -m pip_audit --format json --output avaliacao/relatorios/dependencias/repeticao.json --progress-spinner off
~~~

[Avisos registrados](../avaliacao/relatorios/dependencias/resultado.json) e [revisão de segurança](../avaliacao/relatorios/seguranca/revisao.json) acompanham a preparação de produção. O perfil anterior de seis contas na mesma origem bloqueou 4/24 mensagens; após ajuste da quota compartilhada, 24/24 passaram. A quota por conta continua ativa. SQLite de teste ainda apresenta contenção/503. Esses ensaios não medem capacidade real de hospedagem.

## Histórico e avaliação final

O [painel](../avaliacao/relatorios/index.html#historico) agrupa Fusion, híbrida anterior, clareza e rodadas antigas. Os 13 casos novos da rodada anterior já são conhecidos; repetir em código alterado não os transforma em avaliação reservada.

Congele configuração/base, preserve saídas e identifique perguntas independentes antes de uma nova avaliação final. Não combine aprovações de rodadas diferentes nem altere gabarito para aprovar uma resposta.


## Rodada nova após cálculos financeiros

~~~powershell
python manage.py avaliar_rag --usar-api --casos avaliacao/casos_novos_financeiros.json --saida avaliacao/relatorios/rag/repeticao_novas.json
~~~

A rodada única passou 12/12. Conferiu compra parcial, rateio de venda, limite de90 dias, desconto, orçamento, meta, desdobramento, memória, limites noturnos, lacuna tributária, falta de dados e manipulação. Os 12 enunciados foram fixados após concluir os ajustes e antes da execução; código/prompt/corpus/gabarito ficaram preservados. Não é benchmark externo ou avaliação cega.

A [consolidação única](../avaliacao/relatorios/rag/calculos.json) reúne tentativas de desenvolvimento, regressões finais e12 novas, sem combinar resultados. A [análise existente](../avaliacao/relatorios/rag/relatorio.html#calculos) concentra as conclusões. A suíte 260/260 foi repetida sequencialmente após erros de limpeza de banco temporário Windows em uma execução concorrente; o registro explica o ocorrido.

A rodada anterior12/16, incluindo o falso positivo de contradição, continua intacta em [independentes.json](../avaliacao/relatorios/rag/independentes.json). Seu reteste agora é regressão:16/16 e2/2 controles. Os 12 casos atuais também passam a ser conhecidos após executar. Qualquer futura alteração exige reservar novos casos para uma nova avaliação independente dos ajustes.
