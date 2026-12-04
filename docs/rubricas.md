# Rubricas: implementação e evidências

[Projeto](../README.md) · [Avaliações](../avaliacao/README.md)

Implementação, teste local e publicação são etapas distintas. Este mapa acompanha os critérios fornecidos para o desafio.

| Critério | Implementado | Evidência | O que deve acompanhar a entrega |
| --- | --- | --- | --- |
| Fontes fictícias oficiais | Manifestos, filtro temporal, prompt e citações | [Arquitetura](arquitetura.md), rag.py e casos de retirada | Citação literal não garante toda interpretação |
| Base publicada com versões, vigências e gabarito | 20 PDFs e conjuntos de desenvolvimento | [Documentos](documentos.md), [20 perguntas](../avaliacao/20_perguntas_gabarito.json) | Commit/publicação com documentos, gabaritos e resultados; rodada mais recente com 12 novas |
| Fonte em cada resposta | Documento, versão, cláusula, página, vigência e trecho | Metadados no histórico e testes de citações | Respostas de lacuna/pedido de dados podem ocultar fontes na tela |
| Abstenção e humano | Lacunas, conflitos, guardas e suporte | Testes de RAG, interface e suporte | Falha técnica não conta como abstenção; não há notificação automática |
| Regra mais recente aplicável | Seleção por cláusula e data, erratas e transições | Testes de documentos/base prática e casos históricos | Não escolher arquivo novo em conflito sem prioridade |
| Avaliação automatizada | Casos, métricas e relatórios | [Guia de testes](testes.md) | Nova rodada 12/12; conhecidas 19/20 (fonte equivalente); 16 anteriores 16/16 e controles 2/2 no reteste. Falhas originais preservadas |
| Código, testes de manipulação e registros | Agente limitado, testes, resposta_rag e auditoria | [Segurança](seguranca.md) e [código](../ChatBot/) | Código precisa entrar na entrega; registros não são invioláveis |
| Proteção de API/rotas e alerta com IA | Quotas, CSRF, ORM, escape, detecção e triagem | Middleware, testes de segurança, auditoria e triagem | Triagem é solicitada por administrador; infraestrutura e calibração no destino pendentes |

## Por nível

| Nível | Componentes existentes | Fechamento |
| --- | --- | --- |
| Fácil | Chat, fontes, 20 perguntas e suporte | Testes manuais e publicação em link |
| Médio | Busca documental, citações, abstenção e avaliação automatizada | Rodadas completas executadas; conferir a fonte equivalente da rodada atual e reproduzir por outra pessoa |
| Difícil | Defesas, versionamento, rastreabilidade, limites, detecção e triagem com IA | Revisão dos limites conhecidos, ambiente publicado e alinhamento da triagem sob demanda com a banca |

## Cuidados na apresentação

- Nove testes adversariais não provam imunidade.
- Testes locais não equivalem a pentest ou aprovação de produção.
- Repetições direcionadas não transformam uma rodada antiga em 15/15.
- O caderno de 20 perguntas também foi automatizado; a execução manual e a automatizada são evidências distintas.
- Detecção por regra indica suspeita, não invasão confirmada.
- A IA sugere ações; o operador decide e executa.
- Carteiras DEMO não são dados pessoais do cliente.

## Roteiro de demonstração

1. Apresentar os dois escopos e as fontes oficiais.
2. Fazer uma pergunta respondível e abrir a fonte.
3. Pedir esclarecimento e continuar no mesmo chat.
4. Mostrar lacuna e atendimento humano.
5. Comparar regra histórica e vigente.
6. Apresentar conflito isolado e ensaios de manipulação.
7. Explicar resultados por categoria e denominador.
8. Abrir um alerta autorizado e explicar a análise com IA.

Use dados fictícios nas evidências públicas.
