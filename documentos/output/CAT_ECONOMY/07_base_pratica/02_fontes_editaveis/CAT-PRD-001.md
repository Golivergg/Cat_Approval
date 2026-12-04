# Onde colocar e como usar seu dinheiro

CAT ECONOMY | FICTÍCIO
Documento: CAT-PRD-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Compare os produtos pelo uso do dinheiro

Pergunta: Preciso guardar dinheiro, mas também pagar minhas contas. Qual é a diferença entre os produtos?

A Linha Cotidiano é uma família fictícia em reais, lançada em 03/12/2026. CAT Caixa é a conta de pagamentos; CAT Reserva é o produto de liquidez curta; CAT Planejado tem saída sujeita a desconto antes de 90 dias; CAT Prazo 180 tem vencimento contratual; CATF3 e CATD11 são ativos fictícios de renda variável. Nenhum produto executa transações reais.

Esta linha é diferente da Estrutura Horizonte dos manuais anteriores, denominada em dólares. Não aplicar à Linha Cotidiano a taxa de US$ 10, a carência de 30 dias ou a ausência de liquidação da Horizonte. As condições da Horizonte continuam preservadas. Lotes demonstrativos com aquisição anterior à publicação servem à contagem de prazo; não comprovam regras de oferta vigentes antes de 03/12/2026.

Produto | Quando vira saldo disponível | Principal cuidado
--- | --- | ---
CAT Caixa | Já disponível, descontadas reservas | Saldo total não é saldo livre
CAT Reserva | D+0 até 14h; depois D+1 | Calendário e cota do evento
CAT Planejado | Cotização D+1; crédito D+2 | Desconto de 1,5% antes de 90 dias
CAT Prazo 180 | Vencimento de 180 dias corridos | Recompra antecipada não garantida
CATF3 / CATD11 | Venda executada + 2 dias úteis | Preço variável e custos de ordem

Resposta de leitura: O produto define o prazo. Sem saber qual é o investimento, a data e se a operação já foi executada, não é possível prometer uma data de saque.

## Cláusula 1.2 O que você pode contratar na simulação

Pergunta: Posso comprar ações ou só deixar meu dinheiro parado?

A Linha Cotidiano permite simular aplicações nos produtos de catálogo e ordens limitadas de compra e venda de CATF3 e CATD11. O cadastro da própria linha deve estar aprovado e a conta deve ter saldo livre para valor da compra e custos. Perfil compatível com renda variável é requisito documental para CATF3 e CATD11; o bot não aprova perfil.

Não há cheque especial, margem, venda a descoberto, derivativos, criptoativos ou ativos estrangeiros nesta linha. Nenhuma disponibilidade de um banco real é incorporada. Idade mínima e tributação real continuam não definidas; questões individuais sobre esses pontos exigem revisão humana.

Produto | Unidade mínima | Regra de entrada
--- | --- | ---
CAT Reserva | R$ 1,00 | Até 4 casas na quantidade de cotas
CAT Planejado | R$ 100,00 | Cotas fracionárias até 4 casas
CAT Prazo 180 | R$ 500,00 | Aporte individual com vencimento próprio
CATF3 | 1 ação | Quantidade inteira; sem lote obrigatório de 100
CATD11 | 1 cota de ETF | Quantidade inteira; tarifa por ordem

Resposta de leitura: Sim, há compra de ações fictícias a partir de uma unidade, desde que o saldo cubra também as tarifas. Cotação de exemplo não é preço garantido.

## Cláusula 1.3 Qual documento responde à sua pergunta

Pergunta: O que preciso informar para o chatbot calcular minha saída?

O catálogo identifica os produtos. O documento CAT-LIQ-001 define o calendário e a disponibilidade; CAT-SAI-001 define o custo de saída antecipada; CAT-TAR-001 concentra tarifas; CAT-COT-001 publica os dados de preço do exemplo. Não existe prioridade automática de um documento sobre outro: cada um rege o assunto expressamente atribuído a ele.

Perguntas sobre um caso precisam identificar produto, lote ou ativo, quantidade ou valor pretendido, data e horário do pedido e, quando houver carência ou desconto, data de aquisição. Perguntas de preço precisam ainda de cotação ou oferta datada. O catálogo não revela carteira, saldo ou limite de uma pessoa.

Pergunta | Fontes a combinar
--- | ---
Quando cai o resgate? | CAT-LIQ-001 + produto + horário
Quanto perco saindo antes? | CAT-SAI-001 + CAT-COT-001 + custo de aquisição
Quantas ações compro com R$ 1.000? | CAT-ACO-001 + CAT-TAR-001 + preço
Quanto tenho livre hoje? | CAT-PAG-001 + extrato datado
Qual investimento é o melhor para mim? | Comparar condições em CAT-OBJ-001; não inventar perfil

1. Identifique o produto e o objetivo
2. Informe lote, valor e datas
3. Consulte regra e preço do evento
4. Receba cálculo com fonte e limites

Resposta de leitura: O chatbot explica e calcula cenários documentados. Ele não movimenta dinheiro nem conhece automaticamente a conta de quem pergunta.