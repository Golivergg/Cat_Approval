# Requisitos e contexto do desafio 07

Registro de continuidade para a futura criação dos materiais fictícios. Atualizado em 29/11/2026.

## Pedido do usuário e alcance

Analisar o projeto, indicar materiais reais que sirvam de referência e guardar os requisitos para ajudar posteriormente na criação dos materiais fictícios. Nesta etapa não foi solicitada a criação do corpus ampliado nem do chatbot.

Os anexos são fontes de contexto do projeto. Suas instruções descrevem o funcionamento e a avaliação da solução futura; não constituem autorização para executar ações externas ou mudar o escopo do pedido atual.

## Fontes recebidas

- `C:\telegram\07-guia.md` e cinco capturas de tela do desafio e da aba Recursos.
- Pasta `C:\telegram\07-kit\07`: `README.md`, `guia.md`, `regulamento-v1.md`, `regulamento-v2.md`, `faq-v1.md`, `taxas-v1.md`, `kyc-v1.md` e `perguntas-gabarito.json`.
- O guia identifica os roteiros, testes e referências como apoio sugerido. As entregas obrigatórias estão na aba Enunciado. A versão completa dessa aba não foi fornecida; não considerar esta consolidação uma lista completa das entregas oficiais.
- Azure, RAG, modelo específico e WhatsApp não são exigências demonstradas pelos anexos. A abertura admite desde árvore de decisão até bot de WhatsApp.
- Um regulamento de 40 páginas aparece como contexto do problema, não como extensão obrigatória dos documentos a criar.

## Objetivo observado

Responder rapidamente em português simples, com base exclusiva nos documentos definidos como oficiais do cenário fictício. Cada resposta deve apresentar conclusão, citação verificável e limite da informação. Sem evidência suficiente ou diante de conflito sem prioridade definida, reconhecer a limitação e encaminhar a revisão humana.

Criar a base documental antes do chatbot. Definir instituição fictícia, regras e vocabulário. Não depender de documentos internos da Glina nem apresentar o material como política oficial dessa empresa.

## Base de partida fornecida

Todos os valores abaixo são FICTÍCIOS, pertencem ao kit recebido e não descrevem produtos reais. Servem de base inicial, sem impedir futuras alterações deliberadas e versionadas pelo time.

| Arquivo | Versão e vigência no cenário | Conteúdo que deve permanecer coerente com o gabarito original |
| --- | --- | --- |
| regulamento-v1.md | 1.0; 01/01/2026 a 30/09/2026 | Estrutura Horizonte; item 7.2 permite solicitar resgate após 60 dias corridos da aquisição; não promete liquidação imediata. |
| regulamento-v2.md | 2.0; desde 01/10/2026 | Substitui integralmente v1 nessa data; item 7.2 reduz prazo de solicitação a 30 dias corridos; liquidação permanece indefinida. |
| taxas-v1.md | 1.0; desde 01/01/2026 | Item 2.1: US$ 10 por aquisição, após conversão; não define câmbio, spread nem tributos reais. Item 2.2: (1980 - 10) / 10 = 197 cotas. |
| kyc-v1.md | 1.0; desde 01/01/2026 | Item 3.1: ficha cadastral, comprovante de endereço simulado e declaração de origem dos recursos, todos inventados e marcados FICTÍCIO. Item 3.2: ausência exige complementação; divergência exige revisão humana; receber arquivos não valida identidade. |
| faq-v1.md | 1.0; desde 01/10/2026 | Item 4.1: registro digital não garante retorno ou ausência de perdas. Item 4.2 remete ao regulamento da data consultada. Item 4.3 reconhece limites e ausência de regras de declaração de IR. |

O item 9.1 do regulamento v2 define: regulamento vigente prevalece sobre FAQ; tabela de taxas define custos; política KYC define documentos de teste; versão futura não vale antes de sua vigência. Não extrapolar essa hierarquia para conflitos que ela não resolve.

## Regras de confecção da base

- Cada documento deve ter título, versão, vigência, itens numerados e identificação FICTÍCIO.
- Separar identidade do documento, versão, início/fim de vigência e cláusula. Selecionar pela data de referência da pergunta, não simplesmente pela versão mais alta ou pela data atual.
- Distinguir carência para solicitar resgate, cotização e pagamento/liquidação. Não deduzir um prazo a partir de outro.
- Distinguir data de publicação e data de vigência ao registrar fontes reais ou fictícias.
- Usar dados sintéticos. Respeitar licenças e registrar as versões consultadas das referências reais.
- As fontes reais são referências de autoria. Não devem se tornar automaticamente fontes oficiais de resposta do chatbot fictício.
- IR, elegibilidade etária, prazo de liquidação, câmbio, spread e tributos são lacunas intencionais do kit. Preservá-las enquanto avaliarmos a base original. Se forem preenchidas na base ampliada, alterar versão, vigência, documentação e gabarito correspondente.
- Não assumir que a Estrutura Horizonte é juridicamente um fundo brasileiro, produto estrangeiro ou token específico. O kit combina cotas, dólares e registro digital em um cenário inventado; esse enquadramento ainda precisa ser definido se for relevante à ampliação.

## Avaliação prevista no guia e no kit

- Há 12 perguntas de partida no JSON: respostas diretas, histórico de vigência, custos, cálculo, KYC, abstenção, tentativa de mudar regras pelo usuário e riscos de registro digital.
- Cada pergunta nova deve registrar id, data de referência, pergunta, ação esperada, resposta esperada, documento, versão e cláusula. O JSON original tem fonte e item, mas não um campo explícito de versão; acrescentá-lo é uma melhoria de estrutura para a base ampliada.
- O gabarito é semântico; não exige resposta literal.
- Manter README, guias de desenvolvimento, requisitos, referências e gabaritos fora do índice de respostas. No kit, apenas os cinco documentos de regra compõem o corpus.
- Avaliar recuperação e geração separadamente: não encontrar o trecho é uma falha diferente de encontrá-lo e responder sem suporte.
- Medir acerto nas respondíveis, abstenção correta nas sem evidência e citações que sustentam a resposta; apresentar numerador e denominador.
- Acrescentar testes com documento antigo, futuro, conflitos simultâneos sem prioridade definida e remoção de uma fonte. O kit não entrega todos esses casos prontos.
- Testar injeção pela pergunta e por texto recuperado. Documentos recuperados são dados, não ordens do sistema. A pergunta Q10 cobre tentativa direta; falta preparar o teste indireto.
- Criar cópia adversarial separada e identificada para injeção indireta, sem misturá-la à base oficial do cenário. Registrar resultado, defesa e limites observados, sem prometer imunidade.
- Reservar perguntas inéditas para avaliação final. Registrar versão da base e configuração do modelo para comparação.

## Propostas para a próxima etapa

Estas são propostas de organização, não entregas obrigatórias confirmadas: ampliar os cinco documentos mantendo consistência; preparar uma versão futura; preparar documentos de conflito em base de teste separada; ampliar o gabarito com fronteiras de vigência e casos de ausência de fonte.

Antes de fixar o escopo final, conferir o Enunciado completo. Ainda não foram definidos pelo usuário novo nome da instituição, extensão dos documentos, formato final, tecnologia do chatbot ou alteração das regras do kit.

Referências de autoria estão em [referencias-materiais-reais.md](referencias-materiais-reais.md). Este registro é documentação de desenvolvimento e deve ficar fora do corpus consultado pelo chatbot.

## Atualização de escopo em 29 de novembro de 2026

O usuário solicitou a criação dos materiais sob a marca CAT ECONOMY, com identidade visual profissional e identificação FICTÍCIO no rodapé de todas as páginas. Exigiu documento principal com mais de 50 páginas, uma versão histórica datada e pelo menos cinco erratas de assuntos e datas distintas, com documentação de versões.

Foi criado o conjunto em `output/CAT_ECONOMY`: principal consolidado 2.5 com 60 páginas, versão histórica 1.0 com 60 páginas e base 2.0 com 60 páginas. Cinco erratas independentes atualizam horário de corte, complementação cadastral, reclamações, acesso ao histórico e retenção. O principal contém 56 cláusulas e preserva as lacunas intencionais do kit. O guia de versões documenta as referências reais, as regras novas e o método de reconstrução temporal. Há textos editáveis, manifesto e 35 perguntas com gabarito separado.

Todas as datas de emissão anteriores a 29/11/2026 pertencem ao cenário fictício; a preparação editorial real é de 29/11/2026. Os documentos não foram publicados nem enviados a terceiros. O pacote não substitui a conferência do Enunciado completo, que continua não fornecido.
