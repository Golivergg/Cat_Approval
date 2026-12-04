# Preços e condições do cenário de 3 de dezembro

CAT ECONOMY | FICTÍCIO
Documento: CAT-COT-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Preços de referência e seus limites

Pergunta: Que preço o chatbot pode usar para fazer as contas?

Este boletim é um retrato fictício de 03/12/2026 às 10h00 em America/Sao_Paulo. Serve apenas aos exemplos que citam essa data ou assumem expressamente esses preços. Não é cotação ao vivo nem promessa de execução. CATF3 e CATD11 são símbolos inventados e não devem ser procurados como ativos reais para completar a resposta.

Para uma pergunta sobre hoje em data diferente, solicitar preço atualizado ou apresentar cálculo condicional com o preço escolhido pelo usuário. Não chamar este boletim de cotação atual indefinidamente. Preços de CAT Planejado são referência para cenário; resgate usa cota de D+1, que pode mudar.

Produto ou ativo | Preço de referência | Aplicação
--- | --- | ---
CAT Reserva | R$ 1,00 por cota | DEMO-CAIXA
CAT Planejado | R$ 9,80 por cota | Estimativa de saída do lote com 60 dias
CATF3 | R$ 28,00 por ação | Orçamento de compra
CATD11 | R$ 50,00 por cota | Orçamento de ETF
CATF3 a R$ 27 / CATD11 a R$ 47 | Cenários alternativos, não previsões | Cálculos condicionais de venda

Resposta de leitura: Use o preço do evento ou uma hipótese declarada. O boletim de 03/12 não informa automaticamente quanto o ativo vale em outra data.

## Cláusula 1.2 Oferta de recompra do título de prazo

Pergunta: Qual a proposta de saída do lote PR180-A?

PR180-A é um lote demonstrativo de CAT Prazo 180. Principal de R$ 5.000, aquisição em 06/08/2026 e vencimento em 02/02/2027, com valor contratual de R$ 5.400. O valor de curva no retrato é R$ 5.300. Nenhum desses números informa, isoladamente, preço executável de saída antecipada.

A proposta indicativa do cenário é R$ 4.920 pela posição inteira, válida para solicitar confirmação até 17h00 de 03/12/2026. O custo de uma recompra executada é R$ 12, gerando R$ 4.908 antes de tributos, com crédito em D+1. Confirmação de terceiro é necessária; sem ela, não existe saída antecipada assegurada.

Campo da proposta indicativa | Valor
--- | ---
Identificador | OF-PR180-A-0312
Válida até | 03/12/2026 às 17h00
Preço pela posição inteira | R$ 4.920,00
Custo se executar | R$ 12,00
Crédito operacional estimado | R$ 4.908,00
Estado | Indicativa; exige confirmação

Resposta de leitura: A proposta é indicativa, não liquidez garantida. Depois de expirar, o bot deve pedir nova oferta em vez de repetir R$ 4.920 como preço disponível.

## Cláusula 1.3 Livro de ofertas e último negócio

Pergunta: Se o último negócio foi R$ 28, minha compra inteira será a R$ 28?

O livro fictício de CATF3 mostra 20 ações ofertadas para venda a R$ 28 e mais 50 a R$ 28,20. O último negócio de R$ 28 não garante que todas as unidades desejadas estejam disponíveis nesse preço. Uma ordem limitada de 35 ações a R$ 28 pode executar 20 e deixar 15 abertas.

Se o comprador aceitar limite de R$ 28,20 e o livro não mudar, a compra de 35 pode usar 20 x R$ 28 e 15 x R$ 28,20, financeiro de R$ 983. Com corretagem de R$ 2,90 e componente de R$ 0,29, o débito é R$ 986,19. Este livro é exemplo instantâneo e não previsão de disponibilidade.

Quantidade na venda | Preço unitário | Financeiro
--- | --- | ---
20 ações | R$ 28,00 | R$ 560,00
15 das 50 seguintes | R$ 28,20 | R$ 423,00
35 ações executadas no cenário | Preço médio R$ 28,085714... | R$ 983,00
Tarifas da ordem | R$ 2,90 + R$ 0,29 | R$ 3,19

Resposta de leitura: Não necessariamente. O volume disponível em cada preço importa; uma ordem limitada pode executar só em parte.