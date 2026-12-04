# Leia um extrato antes de decidir

CAT ECONOMY | FICTÍCIO
Documento: CAT-EXT-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 DEMO-CAIXA e a conta que vence hoje

Pergunta: No exemplo DEMO-CAIXA, dá para pagar R$ 1.500 hoje?

Este é um extrato demonstrativo público, não a conta do usuário. Posição fictícia DEMO-CAIXA em 03/12/2026 às 10h: R$ 700 liquidados em CAT Caixa, R$ 100 reservados para ordem aberta e 900 cotas de CAT Reserva. O preço da Reserva no cenário é R$ 1,00 por cota. Há venda futura de R$ 1.100 para 08/12 e limite ilustrativo de cartão de R$ 2.000.

Há R$ 600 livres agora. Resgatar as 900 cotas de CAT Reserva antes das 14h pode produzir R$ 900 em D+0, até 18h, totalizando R$ 1.500 depois do crédito se não ocorrer outra movimentação. Esse plano não garante pagar antes de o crédito acontecer. O valor da venda futura e o cartão não entram no total disponível hoje.

Necessidade | Conclusão
--- | ---
Pagar R$ 1.500 agora, às 10h | Não; só há R$ 600 livres
Pagar após crédito da Reserva | Pode caber R$ 1.500, condicionado ao crédito
Usar venda futura hoje | Não; liquida em 08/12

Recursos utilizáveis no exemplo: Livre agora = R$ 600,00; Reserva após crédito D+0 = R$ 900,00; Total após o crédito = R$ 1.500,00

Resposta de leitura: Agora não. Depois de resgatar e liquidar a Reserva no mesmo dia, o exemplo alcança R$ 1.500, se não houver outros débitos.

## Cláusula 1.2 DEMO-PLANEJADO e o custo de sair

Pergunta: No exemplo DEMO-PLANEJADO, como ficam valor e data do resgate?

A carteira demonstrativa DEMO-PLANEJADO tem 1.000 cotas de CAT Planejado adquiridas em 04/10/2026 a R$ 10,00 cada, custo total de R$ 10.000. Em 03/12/2026 o lote tem 60 dias corridos. O boletim traz preço de referência de R$ 9,80; o preço futuro de cotização ainda é desconhecido.

Pedido completo em 03/12 às 12h define D=03/12, cotização em 04/12 e crédito em 07/12. Usando apenas a hipótese de cota a R$ 9,80, o valor após desconto é R$ 9.653 antes de tributos. Os 90 dias completos serão atingidos em 02/01/2027, sábado; pedir nesse dia usa a idade de 90 dias e não tem desconto, com D=04/01 e crédito em 06/01.

Pedido do mesmo lote | Idade | Desconto | Crédito previsto
--- | --- | --- | ---
03/12/2026 às 12h | 60 dias | 1,5% | 07/12/2026
01/01/2027 às 12h | 89 dias | 1,5% | 06/01/2027
02/01/2027 às 12h | 90 dias | Zero | 06/01/2027

Resposta de leitura: O pedido de 03/12 credita em 07/12, mas o valor de R$ 9.653 é só uma estimativa usando cota de R$ 9,80. O preço efetivo será o de 04/12.

## Cláusula 1.3 DEMO-ACOES e a perda realizada

Pergunta: Vendi 35 CATF3. Por que o saldo é menor que o preço vezes a quantidade?

DEMO-ACOES registra compra de 35 CATF3 a R$ 28 e custo total de R$ 983,19 em 03/12/2026. Uma venda ilustrativa em 04/12 a R$ 27 gera crédito de R$ 941,82 após custos em 08/12. A diferença para o custo da posição é perda de R$ 41,37.

A venda de 04/12 é um cenário futuro condicionado à execução, não uma operação já concluída em 03/12. O bot deve usar se vender a esse preço ao responder antes da data. O extrato não autoriza assumir que todo usuário tem 35 ações ou que a cotação futura será R$ 27.

Linha demonstrativa | Valor ou data | Natureza
--- | --- | ---
Compra realizada no cenário | R$ 983,19 em 03/12 | Custo da posição
Venda hipotética | R$ 945,00 brutos em 04/12 | Depende de execução
Custos da venda | R$ 3,18 | Tabela operacional
Crédito condicionado | R$ 941,82 em 08/12 | Somente após execução e liquidação
Perda condicionada | R$ 41,37 | Antes de tributos

Resposta de leitura: O financeiro da venda sofre desconto de tarifas. Neste exemplo, a venda hipotética deixaria R$ 941,82 e realizaria perda de R$ 41,37.