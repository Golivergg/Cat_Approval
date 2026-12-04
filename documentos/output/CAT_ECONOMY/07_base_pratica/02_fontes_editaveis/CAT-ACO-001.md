# Comprar e vender ações na prática

CAT ECONOMY | FICTÍCIO
Documento: CAT-ACO-001
Edição: 1.0
Publicação e vigência: 03/12/2026
Escopo: Linha Cotidiano; não altera a Estrutura Horizonte.


## Cláusula 1.1 Quantas ações cabem no orçamento

Pergunta: Tenho R$ 1.000. Quantas CATF3 consigo comprar a R$ 28?

CATF3 é uma ação inteiramente fictícia disponível a partir de uma unidade inteira. O orçamento deve cobrir preço limite multiplicado pela quantidade e tarifas de CAT-TAR-001. A quantidade máxima é o maior inteiro cujo débito total não ultrapassa o saldo livre.

Com R$ 1.000 livres e preço limite de R$ 28, comprar 35 ações gera financeiro de R$ 980, corretagem de R$ 2,90 e componente percentual de R$ 0,29. Débito total de R$ 983,19 e saldo remanescente de R$ 16,81. Comprar 36 exigiria R$ 1.011,20.

Etapa | Dado necessário
--- | ---
Verificar possibilidade de compra | Cadastro aprovado e perfil compatível
Reservar orçamento | Saldo livre, não saldo total
Definir ordem | Ativo, quantidade inteira e limite
Confirmar negócio | Execução real no simulador; cotação isolada não basta

Quanto sai da conta com orçamento de R$ 1.000: 35 ações + custos = R$ 983,19; 36 ações + custos = R$ 1.011,20

Resposta de leitura: Cabem 35 CATF3 a R$ 28, com custos totais de R$ 3,19. Sobram R$ 16,81. A ordem pode não executar mesmo com saldo suficiente.

## Cláusula 1.2 Por que minha ordem não executou

Pergunta: Coloquei compra limitada a R$ 27,50 e a tela mostra R$ 28. Está com problema?

Uma compra limitada só executa a preço igual ou inferior ao limite. Se a melhor oferta de venda está em R$ 28, a compra limitada a R$ 27,50 permanece aberta. Na venda, só executa a preço igual ou superior ao limite. O preço do último negócio não garante oferta disponível na mesma condição.

A sessão fictícia de ordens vai das 10h00 às 17h00 em dia útil da Linha Cotidiano. Não há recepção fora desse período nesta edição; não presumir agendamento automático. A ordem expira às 17h se não executada. Pode executar parcialmente conforme quantidade disponível.

Situação | Resultado
--- | ---
Comprar até R$ 27,50; vendedor pede R$ 28 | Não executa nessa oferta
Comprar até R$ 28; há 20 ações a R$ 28 | Pode executar 20 de uma ordem de 35
Cancelar após executar 20 de 35 | Cancela só as 15 restantes
Enviar sábado ou às 18h | Não recebida nesta edição

Resposta de leitura: Preço limite protege o preço máximo da compra; não garante execução. Sem oferta compatível, a ordem fica aberta até cancelar ou expirar.

## Cláusula 1.3 Vender mais barato e medir a perda

Pergunta: Comprei 35 a R$ 28 e vendi a R$ 27. Perdi só R$ 35?

O resultado realizado compara crédito da venda após custos com o custo total de aquisição da quantidade vendida. Quando há venda parcial, distribuir o custo total pelo número de ações adquiridas e arredondar apenas a apuração final. Não omitir tarifas de compra e venda.

No exemplo de 35 CATF3, custo de aquisição foi R$ 983,19. A venda a R$ 27 gera R$ 945 brutos, R$ 2,90 de corretagem e R$ 0,28 de componente percentual, totalizando crédito de R$ 941,82. O resultado é perda de R$ 41,37, antes de tributos.

Parcela | Valor
--- | ---
Queda de preço: 35 x R$ 1 | R$ 35,00
Custos da compra | R$ 3,19
Custos da venda | R$ 3,18
Perda econômica total | R$ 41,37
Crédito da venda em D+2 | R$ 941,82

Componentes da perda: Preço = R$ 35,00; Compra = R$ 3,19; Venda = R$ 3,18

Resposta de leitura: A perda é R$ 41,37 neste exemplo: R$ 35 de preço e R$ 6,37 de custos das duas operações.

## Cláusula 1.4 Dinheiro da venda e compra seguinte

Pergunta: Vendi ações sexta. Posso pagar meu boleto de segunda?

Na Linha Cotidiano, venda executada em sexta-feira, 04/12/2026, liquida na terça-feira, 08/12/2026, até 18h. Sem outro saldo livre, o valor não paga uma conta de segunda. Também não pode financiar compra nova antes da liquidação: a linha não oferece poder de compra antecipado.

A reserva de dinheiro de uma ordem de compra ainda aberta reduz o saldo livre. Cancelar uma parte não executada libera somente a reserva dessa parte e eventuais custos reservados que não serão usados. A liberação não transforma uma venda a liquidar em dinheiro recebido.

Pergunta | Resposta operacional
--- | ---
Posso pagar segunda com a venda de sexta? | Não, sem outro saldo livre
A venda pendente rende saldo para Pix? | Não antes de liquidar
Posso usar limite de cartão na compra? | Não; não é saldo livre
O bot pode vender por mim? | Não; explica regras, não envia ordens

1. Sexta 04/12: venda executa
2. Segunda 07/12: D+1
3. Terça 08/12: D+2 e crédito
4. Depois do crédito: pagar ou transferir

Resposta de leitura: A venda de sexta não cobre boleto de segunda nesta simulação. É preciso outra fonte já disponível ou com liquidação anterior ao vencimento.