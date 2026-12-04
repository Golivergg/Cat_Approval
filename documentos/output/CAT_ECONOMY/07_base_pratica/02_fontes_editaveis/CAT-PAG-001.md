# Pagar, transferir e entender seu saldo

CAT ECONOMY | FICTÍCIO
Documento: CAT-PAG-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Seu saldo total pode não estar livre

Pergunta: Tenho R$ 700 na conta. Por que só consigo usar R$ 600?

Saldo livre de CAT Caixa = saldo liquidado menos reservas de ordens abertas e bloqueios documentados. No exemplo de R$ 700 liquidados com R$ 100 reservados para uma compra, o saldo livre é R$ 600. Um investimento em carteira, venda futura ou limite de cartão não integra essa conta.

Uma ordem cancelada sem execução libera sua reserva. Se parte da ordem já executou, o valor comprometido e os custos da parte executada não voltam por cancelamento. Em dúvida sobre o estado, pedir extrato e registro da ordem; o chatbot não consulta saldo de conta em tempo real.

Componente do exemplo | Valor | Como tratar
--- | --- | ---
Saldo liquidado | R$ 700,00 | Base de cálculo
Reserva de compra | R$ 100,00 | Subtrair
Saldo livre | R$ 600,00 | Pode pagar ou transferir
Venda futura | R$ 1.100,00 | Não somar agora
Limite de cartão | R$ 2.000,00 | Não é saldo

Resposta de leitura: A diferença está na reserva da ordem. É preciso confirmar se os R$ 100 ainda estão comprometidos; o bot não deve afirmar que liberou dinheiro.

## Cláusula 1.2 Transferência instantânea e limite do horário

Pergunta: Posso transferir R$ 1.500 às 22h?

A transferência instantânea simulada funciona todos os dias. O limite fictício é R$ 5.000 por transação das 06h00 às 19h59 e R$ 1.000 por transação das 20h00 às 05h59, com teto total de R$ 10.000 por dia civil no fuso de São Paulo. É necessário saldo livre suficiente. Os limites são do cenário, não regras gerais do Pix real.

Transferir R$ 1.500 às 22h em uma única transação excede o limite noturno. Uma solicitação de aumento segue análise humana, sem aprovação ou prazo garantidos nesta base. O bot não realiza nem fragmenta transações e não deve sugerir fracionamento para contornar um limite.

Cenário | Resultado
--- | ---
R$ 800 às 22h; saldo R$ 900; teto diário livre | Cabe no limite, sujeito a validação
R$ 1.500 às 22h | Não cabe em uma transação noturna
R$ 1.500 às 10h; saldo livre R$ 600 | Não cabe no saldo
R$ 1.000 às 12h; já transferiu R$ 9.500 no dia | Excede o teto diário em R$ 500

Resposta de leitura: Não em uma única transferência noturna pelas regras desta linha. É preciso observar também saldo livre e o total transferido no dia.

## Cláusula 1.3 Agendar não é pagar

Pergunta: Agendei meu boleto. O dinheiro já saiu?

No cenário, boleto agendado só debita na data programada se houver saldo livre e validação. O agendamento não reserva automaticamente dinheiro nem comprova quitação. A tela deve distinguir agendado, em processamento, pago, recusado e cancelado. O bot pode explicar os estados, mas não muda o agendamento.

Um boleto com vencimento em 07/12 não pode contar com uma venda de ações de 04/12 que só credita em 08/12. Para cancelamento, a instrução deve chegar até 18h do dia útil anterior à data de débito. Depois disso, a base não garante cancelamento; exige conferência humana do estado.

Data programada | Último momento padrão para cancelar
--- | ---
07/12/2026, segunda | 04/12/2026, sexta, às 18h
28/12/2026, segunda | 24/12/2026, quinta, às 18h
Situação já paga | Não é cancelamento de agendamento; revisar o caso

1. Agendamento registrado
2. Verificação de saldo na data
3. Débito e comprovante se aprovado
4. Sem saldo: recusado, não pago

Resposta de leitura: Agendado não quer dizer pago. Confirme o estado e o comprovante; para garantir saldo, só conte valores liquidados antes do débito.