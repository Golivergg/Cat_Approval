# Quando o dinheiro fica disponível

CAT ECONOMY | FICTÍCIO
Documento: CAT-LIQ-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Horários que mudam a data do resgate

Pergunta: Se eu pedir hoje, recebo hoje ou amanhã?

Na Linha Cotidiano, D é o dia útil de processamento do pedido completo. CAT Reserva processa até 14h00 inclusive; CAT Planejado até 13h00 inclusive. Depois do corte ou em dia não útil, D é o próximo dia útil. O fuso é America/Sao_Paulo. O limite de 15h do manual Horizonte não se aplica a estes resgates.

CAT Reserva cotiza e credita no próprio D, até 18h. CAT Planejado cotiza em D+1 e credita em D+2, até 18h. O preço de CAT Planejado é o da cotização, ainda desconhecido quando a ordem é pedida. Um cálculo anterior é estimativa, não valor de pagamento garantido.

Pedido completo | CAT Reserva | CAT Planejado
--- | --- | ---
03/12/2026, quinta, 12h | 03/12 até 18h | 07/12 até 18h
03/12/2026, quinta, 15h | 04/12 até 18h | 08/12 até 18h
05/12/2026, sábado, 10h | 07/12 até 18h | 09/12 até 18h

1. Pedido completo
2. Definição do dia D
3. Cotização do produto
4. Crédito em CAT Caixa

Resposta de leitura: No CAT Reserva, quinta às 15h cai na sexta. No CAT Planejado, o mesmo horário desloca o crédito para terça. Primeiro confirme de qual produto estamos falando.

## Cláusula 1.2 Fins de semana e feriados do cenário

Pergunta: Se eu vender perto do Natal, o prazo muda?

O calendário da Linha Cotidiano considera úteis segundas a sextas-feiras, exceto 25/12/2026 e 01/01/2027. Não há outros feriados nesta edição. Nos prazos D+n, não se conta D; somam-se n dias úteis. Dias corridos de 90 ou 180 dias não usam esse calendário. Se um vencimento cair em dia não útil, o crédito é no próximo útil.

Uma venda executada de CATF3 ou CATD11 recebe crédito em CAT Caixa em D+2 úteis, até 18h, com D igual ao dia da execução. O horário-limite de envio de ordem é definido em CAT-ACO-001. Ordem enviada e não executada não inicia liquidação.

Evento | Contagem | Saldo para transferir
--- | --- | ---
Venda executada em 04/12, sexta | 07/12 é +1; 08/12 é +2 | 08/12 até 18h
Venda executada em 24/12, quinta | 28/12 é +1; 29/12 é +2 | 29/12 até 18h
CAT Reserva pedido 24/12 às 15h | D passa a 28/12 | 28/12 até 18h
CAT Planejado pedido 31/12 às 12h | D=31/12; +1=04/01; +2=05/01 | 05/01/2027 até 18h

Resposta de leitura: Feriados afetam dias úteis, mas não contam para carência em dias corridos. Este é um calendário fictício próprio, não o calendário atual de uma bolsa ou banco real.

## Cláusula 1.3 Do investimento até o pagamento

Pergunta: O resgate já apareceu, por que ainda não consigo pagar?

São etapas diferentes: pedir saída, obter cotização, liquidar e ter saldo livre em CAT Caixa. Só o crédito liquidado e não reservado pode ser transferido ou pagar boleto. A Linha Cotidiano não antecipa recebíveis de venda nem aceita uma promessa de resgate como saldo.

Depois de disponível em CAT Caixa, uma transferência instantânea simulada pode ser feita em qualquer dia e horário, observados limites e validações de CAT-PAG-001. Empréstimo de limite de cartão e uso de posição ainda investida para pagar conta não estão disponíveis.

Recurso no exemplo | Pode pagar agora? | Por quê
--- | --- | ---
R$ 600 livres em CAT Caixa | Sim | Saldo liquidado, sem reserva
R$ 900 em CAT Reserva | Após o resgate | Pode creditar em D+0, não antes de liquidar
R$ 1.100 de venda a liquidar | Não | Precisa chegar D+2
R$ 2.000 de limite de cartão | Não | Não é saldo de conta

Exemplo de caixa em 03/12 às 10h: Saldo em conta = R$ 700,00; Reserva de ordem = R$ -100,00; Livre agora = R$ 600,00

Resposta de leitura: R$ 700 de saldo total com R$ 100 reservados deixam R$ 600 para usar agora. Valores investidos ou a liquidar não devem ser somados como dinheiro já disponível.