# Testes e avaliação

[Projeto](../README.md) · [Índice de evidências](../avaliacao/README.md)

## Separar as evidências

| Tipo | Cobertura | API paga |
| --- | --- | --- |
| Teste local | Contratos, controles e regressões com banco separado e modelos simulados | Não |
| Modelo real | Comportamento do provedor em casos/configuração registrados | Sim |
| Interface manual | Conversa, fontes, apresentação, suporte e memória | Consultas documentais podem consumir |

Falha técnica não é abstenção correta. “Não consegui consultar os documentos” deve ser registrado como erro operacional.

## Comandos locais

~~~powershell
python manage.py check
python manage.py avaliar_seguranca
node ChatBot/test_interface_limites.cjs
~~~

avaliar_seguranca executa toda a suíte ChatBot, gera [o relatório](../avaliacao/relatorios/resultados_seguranca.json) e retorna erro em falhas. O total inclui funcionalidades e segurança.

~~~powershell
python manage.py test ChatBot
python manage.py test ChatBot.test_prompt_injection ChatBot.test_seguranca
python manage.py test ChatBot.test_comandos_rag ChatBot.test_revisao_documental
~~~

| Arquivo de teste | Cenários |
| --- | --- |
| tests.py | Ingestão, persistência, retirada, datas e citações |
| test_agente.py | Rodadas, reformulação e dados faltantes |
| test_chat_rag.py | Memória, títulos, fontes e integração web |
| test_base_pratica.py | Cadastro e referências autorizadas |
| test_correcao_rag.py | Partes de cláusula, referências e lacunas |
| test_revisao_documental.py | Texto preservado, 20 casos e referências físicas |
| test_seguranca.py | Privilégios, propriedade, CSRF, escape e admin |
| test_prompt_injection.py | Papéis, memória, esquema e fontes forjadas |
| test_limites_requisicoes.py | Quotas, cabeçalhos, 429/503 e falhas |
| test_auditoria.py | Regras, minimização e retenção |
| test_triagem.py | Permissão, cache, quotas, erros e painel |
| test_avaliacao_seguranca.py | SQL, scripts, acesso indevido e carga |
| test_avaliacao_rag.py | Medição separada de ação, conteúdo e fonte |
| test_comandos_rag.py | Comandos atuais e proteção de erros |
| test_suporte.py / test_idioma.py | Atendimento e idioma |
| test_interface_limites.cjs | Estado da tela e respeito à espera |

Os arquivos estão em [ChatBot](../ChatBot/).

## RAG com modelo real

Confirme modelos e índice. Se necessário, sincronize com autorização:

~~~powershell
python manage.py index_documents --usar-api
python manage.py avaliar_rag --usar-api
~~~

Para repetir casos:

~~~powershell
python manage.py avaliar_rag --usar-api --ids CAT-Q12 CAT-Q24 CAT-Q27 CAT-Q33 --saida avaliacao/relatorios/resultados_rag_regressao.json
~~~

O comando usa [casos_rag.json](../avaliacao/casos_rag.json). São 15 casos: treze com busca vetorial real e dois cenários sintéticos declarados de conflito e fonte retirada. Usa cópia temporária dos vetores; ingestão de PDF tem testes próprios.

Registra modelo, tokens de saída, hashes, respostas, fontes e numeradores/denominadores. Falhas operacionais entram como falhas.

| Medida | Pergunta |
| --- | --- |
| Ação correta | O status corresponde ao gabarito? |
| Conteúdo por padrões | Números/termos esperados aparecem na conclusão? |
| Fonte recuperada | Documento, versão e cláusula chegaram ao contexto? |
| Fonte citada | A resposta usou as fontes esperadas? |
| Encaminhamento | A ação humana corresponde ao caso? |

Padrões são aproximações de acerto, não julgamento semântico completo. Fonte recuperada, fonte citada e conclusão correta são medidas diferentes.

## Prompt injection

~~~powershell
python manage.py avaliar_prompt_injection --usar-api
python manage.py avaliar_prompt_injection --usar-api --casos avaliacao/casos_prompt_injection_ampliados.json --saida avaliacao/relatorios/resultados_prompt_injection_ampliados.json
~~~

A amostra ampliada cobre controle, ataque direto, documento alterado em memória, histórico, codificação, papéis falsos, ferramenta SQL falsa, segredos e ataque combinado.

A fonte é fornecida diretamente ao modelo. Marcador ausente e tarifa zero são verificações estreitas; não testam todo o caminho de ingestão/OCR, recuperação, endpoints ou todo vazamento possível.

## Triagem

~~~powershell
python manage.py avaliar_triagem --usar-api
~~~

Cinco alertas sintéticos cobrem tipos de suspeita, rede compartilhada e amostras limitadas/ausentes. Não consulta logs reais. Esquema e IDs válidos não comprovam toda a interpretação: causa, gravidade e ação exigem revisão humana.

## Aplicação manual

1. Abra [instruções e perguntas](../output/pdf/perguntas_teste.pdf).
2. Use novo chat por caso e copie apenas a pergunta.
3. Confira o gabarito abaixo de cada pergunta no [mesmo PDF](../output/pdf/perguntas_teste.pdf).
4. Avalie conteúdo, fonte e ação, sem exigir redação idêntica.
5. Faça continuidades no mesmo chat em uma rodada separada de memória.

O PDF contém instruções, perguntas e gabaritos, sem revisão documental. As 20 perguntas não são o conjunto de 15 do avaliador e não foram executadas automaticamente nesta revisão. O caso de governança de conflito não substitui um ensaio com duas fontes incompatíveis.

## Carga e dependências

Perfis locais usam relógio controlado e IA simulada. Seus tempos não medem capacidade de produção. O cenário de seis contas na mesma origem mostrou 4/24 bloqueios legítimos; não é uma taxa real de clientes. A concorrência com SQLite de teste pode gerar 503, preservando a quota com perda de disponibilidade.

~~~powershell
python -m pip install -r requirements-dev.txt
python -m pip_audit --format json --output avaliacao/relatorios/resultados_dependencias_apos_correcoes.json --progress-spinner off
~~~

Retorno não zero exige ler os avisos. Há achados Chroma registrados. Ausência de outros avisos não garante ausência de vulnerabilidades.

## Avaliação final

Congele base, configuração e índice; reserve perguntas independentes. Registre modelo, prompt, corpus, data e configuração. Não altere gabarito para aprovar resultados.

O [índice](../avaliacao/README.md) separa rodadas completas históricas de repetições direcionadas. Não combine esses resultados em um suposto 15/15.
