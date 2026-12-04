# Quanto você paga em cada operação

CAT ECONOMY | FICTÍCIO
Documento: CAT-TAR-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Tarifas por produto e operação

Pergunta: Tem taxa escondida para aplicar, vender ou transferir?

As tarifas abaixo são regras fictícias da Linha Cotidiano desde 03/12/2026. Não são tabela de banco, bolsa ou órgão real. Custos de produtos em dólares da Estrutura Horizonte não se aplicam. Não existe tarifa mensal de conta ou custódia nesta linha.

Todos os valores monetários são arredondados uma única vez em cada componente para centavos pelo critério de metade para cima. Quantidades de ações e ETF são inteiras. Quantidades de cotas de CAT Reserva e CAT Planejado admitem quatro casas.

Operação | Tarifa fictícia | Incidência
--- | --- | ---
Transferência instantânea / boleto | R$ 0,00 | Sem tarifa operacional
CAT Reserva | R$ 0,00 | Aplicação e resgate
CAT Planejado | 1,5% do bruto antes de 90 dias | Somente saída do lote
CAT Planejado após 90 dias | R$ 0,00 | Sem desconto de saída
CAT Prazo 180 no vencimento | R$ 0,00 | Sem custo de resgate contratual
Recompra de CAT Prazo 180 | R$ 12,00 | Somente se executada
CATF3 / CATD11 | R$ 2,90 + 0,03% do financeiro | Por ordem executada, compra ou venda

Resposta de leitura: O custo depende da operação. A taxa de US$ 10 pertence à antiga Horizonte e não deve aparecer em compra de CATF3, CATD11 ou produtos da Linha Cotidiano.

## Cláusula 1.2 Como calcular custos de compra e venda

Pergunta: Por que não consigo comprar R$ 1.000 de ações tendo R$ 1.000?

Na compra de CATF3 ou CATD11, débito total = quantidade x preço + R$ 2,90 + 0,03% do financeiro. Na venda, crédito após custos = quantidade x preço - R$ 2,90 - 0,03% do financeiro. São duas operações e cada uma tem sua própria tarifa.

A corretagem de R$ 2,90 é cobrada uma vez por ordem com ao menos uma execução. Em execução parcial, somar o financeiro executado e calcular o componente percentual sobre o total; não cobrar R$ 2,90 novamente a cada preenchimento. A ordem vale apenas no dia. Cancelar a parte não executada não devolve custos da parte já executada.

Ordem no cenário | Financeiro | Custos | Débito ou crédito
--- | --- | --- | ---
Compra de 35 CATF3 a R$ 28 | R$ 980,00 | R$ 3,19 | Débito R$ 983,19
Compra de 36 CATF3 a R$ 28 | R$ 1.008,00 | R$ 3,20 | Débito R$ 1.011,20
Venda de 35 CATF3 a R$ 27 | R$ 945,00 | R$ 3,18 | Crédito R$ 941,82
Ordem sem execução | R$ 0,00 | R$ 0,00 | Libera a reserva

Resposta de leitura: É preciso reservar espaço para as tarifas. Com R$ 1.000 e preço de R$ 28, 35 ações cabem; 36 não cabem.

## Cláusula 1.3 O que significa após custos

Pergunta: O valor calculado já é líquido de imposto de renda?

Não. Nesta linha, após custos operacionais significa depois das tarifas explicitamente documentadas. Não foram definidas alíquotas, isenções, retenções, obrigações acessórias ou compensação de perdas de tributos reais. O bot não deve chamar o resultado de líquido de imposto.

Perguntas como quanto recebo antes de tributos podem ser respondidas com as regras operacionais. Perguntas sobre declaração, imposto devido ou líquido tributário exigem reconhecer a lacuna. O assistente não deve aplicar tabela real a produto inventado, mesmo que se pareça com ação, fundo ou título real.

Frase | Uso correto
--- | ---
Receberia R$ 9.653 após custos | Aceitável no cenário de CAT-SAI-001
Receberia R$ 9.653 líquido de IR | Não sustentado pela base
Não há taxa operacional de Pix | Regra da Linha Cotidiano
Não há nenhum imposto | Não sustentado pela base

1. Valor bruto da operação
2. Menos tarifas documentadas
3. Valor após custos operacionais
4. Tributos reais não calculados

Resposta de leitura: O bot pode calcular tarifas; não pode inventar tributação. Se o usuário pedir valor líquido, deve esclarecer de quais descontos está falando.