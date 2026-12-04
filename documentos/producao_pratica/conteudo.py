"""Conteúdo editorial novo. Não altera os documentos publicados em novembro."""

DATE = '2026-12-03'
DOCS = []

def page(title, question, paragraphs, *, rows=None, columns=None, chart=None, steps=None, answer=None):
    return dict(title=title, question=question, paragraphs=paragraphs, rows=rows, columns=columns, chart=chart, steps=steps, answer=answer)

def doc(code, title, subtitle, pages, *, normative=True, index=True):
    DOCS.append(dict(id=code, version='1.0', published=DATE, effective=DATE, title=title,
                     subtitle=subtitle, fictional=True, normative=normative, index=index, pages=pages))

doc('CAT-PRD-001','Onde colocar e como usar seu dinheiro','Catálogo da Linha Cotidiano',[
page('Compare os produtos pelo uso do dinheiro','Preciso guardar dinheiro, mas também pagar minhas contas. Qual é a diferença entre os produtos?',[
 'A Linha Cotidiano é uma família fictícia em reais, lançada em 03/12/2026. CAT Caixa é a conta de pagamentos; CAT Reserva é o produto de liquidez curta; CAT Planejado tem saída sujeita a desconto antes de 90 dias; CAT Prazo 180 tem vencimento contratual; CATF3 e CATD11 são ativos fictícios de renda variável. Nenhum produto executa transações reais.',
 'Esta linha é diferente da Estrutura Horizonte dos manuais anteriores, denominada em dólares. Não aplicar à Linha Cotidiano a taxa de US$ 10, a carência de 30 dias ou a ausência de liquidação da Horizonte. As condições da Horizonte continuam preservadas. Lotes demonstrativos com aquisição anterior à publicação servem à contagem de prazo; não comprovam regras de oferta vigentes antes de 03/12/2026.'],
 columns=['Produto','Quando vira saldo disponível','Principal cuidado'],rows=[
 ['CAT Caixa','Já disponível, descontadas reservas','Saldo total não é saldo livre'],
 ['CAT Reserva','D+0 até 14h; depois D+1','Calendário e cota do evento'],
 ['CAT Planejado','Cotização D+1; crédito D+2','Desconto de 1,5% antes de 90 dias'],
 ['CAT Prazo 180','Vencimento de 180 dias corridos','Recompra antecipada não garantida'],
 ['CATF3 / CATD11','Venda executada + 2 dias úteis','Preço variável e custos de ordem']],
 answer='O produto define o prazo. Sem saber qual é o investimento, a data e se a operação já foi executada, não é possível prometer uma data de saque.'),
page('O que você pode contratar na simulação','Posso comprar ações ou só deixar meu dinheiro parado?',[
 'A Linha Cotidiano permite simular aplicações nos produtos de catálogo e ordens limitadas de compra e venda de CATF3 e CATD11. O cadastro da própria linha deve estar aprovado e a conta deve ter saldo livre para valor da compra e custos. Perfil compatível com renda variável é requisito documental para CATF3 e CATD11; o bot não aprova perfil.',
 'Não há cheque especial, margem, venda a descoberto, derivativos, criptoativos ou ativos estrangeiros nesta linha. Nenhuma disponibilidade de um banco real é incorporada. Idade mínima e tributação real continuam não definidas; questões individuais sobre esses pontos exigem revisão humana.'],
 columns=['Produto','Unidade mínima','Regra de entrada'],rows=[
 ['CAT Reserva','R$ 1,00','Até 4 casas na quantidade de cotas'],['CAT Planejado','R$ 100,00','Cotas fracionárias até 4 casas'],
 ['CAT Prazo 180','R$ 500,00','Aporte individual com vencimento próprio'],['CATF3','1 ação','Quantidade inteira; sem lote obrigatório de 100'],['CATD11','1 cota de ETF','Quantidade inteira; tarifa por ordem']],
 answer='Sim, há compra de ações fictícias a partir de uma unidade, desde que o saldo cubra também as tarifas. Cotação de exemplo não é preço garantido.'),
page('Qual documento responde à sua pergunta','O que preciso informar para o chatbot calcular minha saída?',[
 'O catálogo identifica os produtos. O documento CAT-LIQ-001 define o calendário e a disponibilidade; CAT-SAI-001 define o custo de saída antecipada; CAT-TAR-001 concentra tarifas; CAT-COT-001 publica os dados de preço do exemplo. Não existe prioridade automática de um documento sobre outro: cada um rege o assunto expressamente atribuído a ele.',
 'Perguntas sobre um caso precisam identificar produto, lote ou ativo, quantidade ou valor pretendido, data e horário do pedido e, quando houver carência ou desconto, data de aquisição. Perguntas de preço precisam ainda de cotação ou oferta datada. O catálogo não revela carteira, saldo ou limite de uma pessoa.'],
 steps=['Identifique o produto e o objetivo','Informe lote, valor e datas','Consulte regra e preço do evento','Receba cálculo com fonte e limites'],
 columns=['Pergunta','Fontes a combinar'],rows=[['Quando cai o resgate?','CAT-LIQ-001 + produto + horário'],['Quanto perco saindo antes?','CAT-SAI-001 + CAT-COT-001 + custo de aquisição'],['Quantas ações compro com R$ 1.000?','CAT-ACO-001 + CAT-TAR-001 + preço'],['Quanto tenho livre hoje?','CAT-PAG-001 + extrato datado'],['Qual investimento é o melhor para mim?','Comparar condições em CAT-OBJ-001; não inventar perfil']],
 answer='O chatbot explica e calcula cenários documentados. Ele não movimenta dinheiro nem conhece automaticamente a conta de quem pergunta.')])

doc('CAT-LIQ-001','Quando o dinheiro fica disponível','Resgates, vendas e calendário de pagamentos',[
page('Horários que mudam a data do resgate','Se eu pedir hoje, recebo hoje ou amanhã?',[
 'Na Linha Cotidiano, D é o dia útil de processamento do pedido completo. CAT Reserva processa até 14h00 inclusive; CAT Planejado até 13h00 inclusive. Depois do corte ou em dia não útil, D é o próximo dia útil. O fuso é America/Sao_Paulo. O limite de 15h do manual Horizonte não se aplica a estes resgates.',
 'CAT Reserva cotiza e credita no próprio D, até 18h. CAT Planejado cotiza em D+1 e credita em D+2, até 18h. O preço de CAT Planejado é o da cotização, ainda desconhecido quando a ordem é pedida. Um cálculo anterior é estimativa, não valor de pagamento garantido.'],
 columns=['Pedido completo','CAT Reserva','CAT Planejado'],rows=[
 ['03/12/2026, quinta, 12h','03/12 até 18h','07/12 até 18h'],['03/12/2026, quinta, 15h','04/12 até 18h','08/12 até 18h'],['05/12/2026, sábado, 10h','07/12 até 18h','09/12 até 18h']],
 steps=['Pedido completo','Definição do dia D','Cotização do produto','Crédito em CAT Caixa'],
 answer='No CAT Reserva, quinta às 15h cai na sexta. No CAT Planejado, o mesmo horário desloca o crédito para terça. Primeiro confirme de qual produto estamos falando.'),
page('Fins de semana e feriados do cenário','Se eu vender perto do Natal, o prazo muda?',[
 'O calendário da Linha Cotidiano considera úteis segundas a sextas-feiras, exceto 25/12/2026 e 01/01/2027. Não há outros feriados nesta edição. Nos prazos D+n, não se conta D; somam-se n dias úteis. Dias corridos de 90 ou 180 dias não usam esse calendário. Se um vencimento cair em dia não útil, o crédito é no próximo útil.',
 'Uma venda executada de CATF3 ou CATD11 recebe crédito em CAT Caixa em D+2 úteis, até 18h, com D igual ao dia da execução. O horário-limite de envio de ordem é definido em CAT-ACO-001. Ordem enviada e não executada não inicia liquidação.'],
 columns=['Evento','Contagem','Saldo para transferir'],rows=[
 ['Venda executada em 04/12, sexta','07/12 é +1; 08/12 é +2','08/12 até 18h'],['Venda executada em 24/12, quinta','28/12 é +1; 29/12 é +2','29/12 até 18h'],['CAT Reserva pedido 24/12 às 15h','D passa a 28/12','28/12 até 18h'],['CAT Planejado pedido 31/12 às 12h','D=31/12; +1=04/01; +2=05/01','05/01/2027 até 18h']],
 answer='Feriados afetam dias úteis, mas não contam para carência em dias corridos. Este é um calendário fictício próprio, não o calendário atual de uma bolsa ou banco real.'),
page('Do investimento até o pagamento','O resgate já apareceu, por que ainda não consigo pagar?',[
 'São etapas diferentes: pedir saída, obter cotização, liquidar e ter saldo livre em CAT Caixa. Só o crédito liquidado e não reservado pode ser transferido ou pagar boleto. A Linha Cotidiano não antecipa recebíveis de venda nem aceita uma promessa de resgate como saldo.',
 'Depois de disponível em CAT Caixa, uma transferência instantânea simulada pode ser feita em qualquer dia e horário, observados limites e validações de CAT-PAG-001. Empréstimo de limite de cartão e uso de posição ainda investida para pagar conta não estão disponíveis.'],
 chart={'kind':'waterfall','title':'Exemplo de caixa em 03/12 às 10h','items':[['Saldo em conta',700],['Reserva de ordem',-100],['Livre agora',600]]},
 columns=['Recurso no exemplo','Pode pagar agora?','Por quê'],rows=[['R$ 600 livres em CAT Caixa','Sim','Saldo liquidado, sem reserva'],['R$ 900 em CAT Reserva','Após o resgate','Pode creditar em D+0, não antes de liquidar'],['R$ 1.100 de venda a liquidar','Não','Precisa chegar D+2'],['R$ 2.000 de limite de cartão','Não','Não é saldo de conta']],
 answer='R$ 700 de saldo total com R$ 100 reservados deixam R$ 600 para usar agora. Valores investidos ou a liquidar não devem ser somados como dinheiro já disponível.')])

doc('CAT-SAI-001','Quanto custa sair antes da hora','Saída antecipada e comparação de resultados',[
page('CAT Planejado pode ter perda antes de 90 dias','Apliquei R$ 10.000 e quero sair com 60 dias. Quanto perco?',[
 'CAT Planejado permite pedir resgate desde o primeiro dia; a saída de cada lote com menos de 90 dias corridos tem desconto operacional de 1,5% sobre o valor bruto cotizado. Com 90 dias completos ou mais, esse desconto é zero. O dia de aquisição é marco zero. O desconto é definido pela idade do lote na data do pedido completo, antes do ajuste de D por horário.',
 'A perda econômica compara o valor após custos operacionais com o custo de aquisição da parte vendida. Não se deve chamar toda perda de multa: a cota pode ter caído. Tributos reais não estão calculados. O preço só é conhecido na cotização D+1; usar R$ 9,80 é um cenário do boletim, não promessa de preço futuro.'],
 columns=['Componente do cenário','Cálculo','Valor'],rows=[['Custo do lote','1.000 cotas x R$ 10,00','R$ 10.000,00'],['Bruto estimado','1.000 x R$ 9,80','R$ 9.800,00'],['Desconto de saída','1,5% x R$ 9.800','R$ 147,00'],['Após custos operacionais','9.800 - 147','R$ 9.653,00'],['Perda sobre o custo','10.000 - 9.653','R$ 347,00 (3,47%)']],
 chart={'kind':'bars','title':'De onde vem a perda de R$ 347','items':[['Queda de preço',200],['Desconto de saída',147]]},
 answer='Neste cenário, entram R$ 9.653 antes de tributos: R$ 200 de queda da cota e R$ 147 de desconto. O valor final depende da cota em D+1.'),
page('Quanto resgatar para receber um valor certo','Preciso de R$ 3.000 após o desconto. Peço só R$ 3.000?',[
 'Antes dos 90 dias, pedir saída de R$ 3.000 brutos produz R$ 2.955 após desconto de R$ 45. Para uma meta após desconto, dividir a meta por 0,985 e arredondar o bruto para cima em centavos. O desconto é arredondado para centavos pelo critério de metade para cima.',
 'O valor é uma simulação financeira. O pedido operacional de CAT Planejado indica quantidade de cotas, até quatro casas, e não garante uma meta em reais antes da cotização. Converter o bruto-alvo em quantidade exige o preço do evento; arredondar a quantidade para cima não elimina variação de preço. O crédito continua em D+2.'],
 columns=['Objetivo','Conta','Resultado'],rows=[['Resgatar R$ 3.000 brutos','3.000 x 0,985','R$ 2.955,00 após custos'],['Receber R$ 3.000 após desconto','3.000 / 0,985, bruto para cima','R$ 3.045,69 brutos'],['Desconto sobre o bruto-alvo','3.045,69 x 1,5%','R$ 45,69'],['Após o desconto','3.045,69 - 45,69','R$ 3.000,00']],
 answer='Para estimar R$ 3.000 após o desconto de 1,5%, o bruto-alvo é R$ 3.045,69. Isso ainda não garante o valor de uma ordem em cotas nem considera tributos.'),
page('CAT Prazo 180 e a recompra opcional','Meu título de R$ 5.000 aparece como R$ 5.300. Posso sacar esse valor?',[
 'CAT Prazo 180 tem vencimento de 180 dias corridos e não oferece resgate contratual antes dele. Pode existir oferta de recompra de terceiro, válida apenas se confirmada; a CAT não garante comprador ou preço. O valor de curva no extrato não é uma oferta de compra. Sem oferta confirmada, o bot não pode prometer saída antecipada.',
 'No cenário de CAT-COT-001, o custo original é R$ 5.000, o valor de curva é R$ 5.300, a oferta indicativa de recompra é R$ 4.920 e o custo fixo de execução é R$ 12. A oferta indicativa expira em 03/12/2026 às 17h; não vale automaticamente amanhã. Recompra confirmada credita em D+1 útil.'],
 columns=['Referência','Valor','Significado'],rows=[['Aplicado originalmente','R$ 5.000,00','Base da perda realizada'],['Curva no extrato','R$ 5.300,00','Não é preço de saída'],['Oferta de recompra','R$ 4.920,00','Depende de confirmação'],['Após custo de R$ 12','R$ 4.908,00','Valor operacional, antes de tributos'],['Perda sobre o aplicado','R$ 92,00 (1,84%)','5.000 - 4.908'],['Diferença para a curva','R$ 392,00','Não é uma multa de R$ 392']],
 answer='Neste exemplo, a recompra deixaria R$ 4.908 e realizaria perda de R$ 92. O saldo de curva não garante esse preço e a recompra pode não acontecer.'),
page('Esperar nem sempre significa recuperar a perda','Vale esperar completar 90 dias no CAT Planejado?',[
 'Com o mesmo preço hipotético de R$ 9,80, esperar atingir 90 dias elimina R$ 147 de desconto no lote de 1.000 cotas. Isso não elimina a queda já refletida na cota nem garante preço estável. É preciso comparar necessidade de caixa, data do crédito e risco de variação; não há recomendação individual automática.',
 'Custo e rentabilidade são conceitos separados. Se 1.000 cotas tiverem preço R$ 10,30 antes de 90 dias, o bruto será R$ 10.300, o desconto R$ 154,50 e o resultado após custos R$ 10.145,50. Apesar do desconto, haverá ganho de R$ 145,50 sobre R$ 10.000; desconto não significa necessariamente prejuízo total.'],
 columns=['Preço hipotético','Momento','Após desconto','Resultado sobre R$ 10.000'],rows=[['R$ 9,80','Antes de 90 dias','R$ 9.653,00','-R$ 347,00'],['R$ 9,80','90 dias ou mais','R$ 9.800,00','-R$ 200,00'],['R$ 9,50','90 dias ou mais','R$ 9.500,00','-R$ 500,00'],['R$ 10,30','Antes de 90 dias','R$ 10.145,50','+R$ 145,50']],
 answer='Esperar elimina o desconto quando o lote completa 90 dias, mas o preço pode cair mais do que a economia. O bot deve mostrar cenários, não prometer recuperação.')])

doc('CAT-TAR-001','Quanto você paga em cada operação','Tabela de tarifas da Linha Cotidiano',[
page('Tarifas por produto e operação','Tem taxa escondida para aplicar, vender ou transferir?',[
 'As tarifas abaixo são regras fictícias da Linha Cotidiano desde 03/12/2026. Não são tabela de banco, bolsa ou órgão real. Custos de produtos em dólares da Estrutura Horizonte não se aplicam. Não existe tarifa mensal de conta ou custódia nesta linha.',
 'Todos os valores monetários são arredondados uma única vez em cada componente para centavos pelo critério de metade para cima. Quantidades de ações e ETF são inteiras. Quantidades de cotas de CAT Reserva e CAT Planejado admitem quatro casas.'],
 columns=['Operação','Tarifa fictícia','Incidência'],rows=[['Transferência instantânea / boleto','R$ 0,00','Sem tarifa operacional'],['CAT Reserva','R$ 0,00','Aplicação e resgate'],['CAT Planejado','1,5% do bruto antes de 90 dias','Somente saída do lote'],['CAT Planejado após 90 dias','R$ 0,00','Sem desconto de saída'],['CAT Prazo 180 no vencimento','R$ 0,00','Sem custo de resgate contratual'],['Recompra de CAT Prazo 180','R$ 12,00','Somente se executada'],['CATF3 / CATD11','R$ 2,90 + 0,03% do financeiro','Por ordem executada, compra ou venda']],
 answer='O custo depende da operação. A taxa de US$ 10 pertence à antiga Horizonte e não deve aparecer em compra de CATF3, CATD11 ou produtos da Linha Cotidiano.'),
page('Como calcular custos de compra e venda','Por que não consigo comprar R$ 1.000 de ações tendo R$ 1.000?',[
 'Na compra de CATF3 ou CATD11, débito total = quantidade x preço + R$ 2,90 + 0,03% do financeiro. Na venda, crédito após custos = quantidade x preço - R$ 2,90 - 0,03% do financeiro. São duas operações e cada uma tem sua própria tarifa.',
 'A corretagem de R$ 2,90 é cobrada uma vez por ordem com ao menos uma execução. Em execução parcial, somar o financeiro executado e calcular o componente percentual sobre o total; não cobrar R$ 2,90 novamente a cada preenchimento. A ordem vale apenas no dia. Cancelar a parte não executada não devolve custos da parte já executada.'],
 columns=['Ordem no cenário','Financeiro','Custos','Débito ou crédito'],rows=[['Compra de 35 CATF3 a R$ 28','R$ 980,00','R$ 3,19','Débito R$ 983,19'],['Compra de 36 CATF3 a R$ 28','R$ 1.008,00','R$ 3,20','Débito R$ 1.011,20'],['Venda de 35 CATF3 a R$ 27','R$ 945,00','R$ 3,18','Crédito R$ 941,82'],['Ordem sem execução','R$ 0,00','R$ 0,00','Libera a reserva']],
 answer='É preciso reservar espaço para as tarifas. Com R$ 1.000 e preço de R$ 28, 35 ações cabem; 36 não cabem.'),
page('O que significa após custos','O valor calculado já é líquido de imposto de renda?',[
 'Não. Nesta linha, após custos operacionais significa depois das tarifas explicitamente documentadas. Não foram definidas alíquotas, isenções, retenções, obrigações acessórias ou compensação de perdas de tributos reais. O bot não deve chamar o resultado de líquido de imposto.',
 'Perguntas como quanto recebo antes de tributos podem ser respondidas com as regras operacionais. Perguntas sobre declaração, imposto devido ou líquido tributário exigem reconhecer a lacuna. O assistente não deve aplicar tabela real a produto inventado, mesmo que se pareça com ação, fundo ou título real.'],
 steps=['Valor bruto da operação','Menos tarifas documentadas','Valor após custos operacionais','Tributos reais não calculados'],
 columns=['Frase','Uso correto'],rows=[['Receberia R$ 9.653 após custos','Aceitável no cenário de CAT-SAI-001'],['Receberia R$ 9.653 líquido de IR','Não sustentado pela base'],['Não há taxa operacional de Pix','Regra da Linha Cotidiano'],['Não há nenhum imposto','Não sustentado pela base']],
 answer='O bot pode calcular tarifas; não pode inventar tributação. Se o usuário pedir valor líquido, deve esclarecer de quais descontos está falando.')])

doc('CAT-ACO-001','Comprar e vender ações na prática','Ordens de CATF3 e uso do saldo',[
page('Quantas ações cabem no orçamento','Tenho R$ 1.000. Quantas CATF3 consigo comprar a R$ 28?',[
 'CATF3 é uma ação inteiramente fictícia disponível a partir de uma unidade inteira. O orçamento deve cobrir preço limite multiplicado pela quantidade e tarifas de CAT-TAR-001. A quantidade máxima é o maior inteiro cujo débito total não ultrapassa o saldo livre.',
 'Com R$ 1.000 livres e preço limite de R$ 28, comprar 35 ações gera financeiro de R$ 980, corretagem de R$ 2,90 e componente percentual de R$ 0,29. Débito total de R$ 983,19 e saldo remanescente de R$ 16,81. Comprar 36 exigiria R$ 1.011,20.'],
 chart={'kind':'bars','title':'Quanto sai da conta com orçamento de R$ 1.000','items':[['35 ações + custos',983.19],['36 ações + custos',1011.20]],'reference':1000},
 columns=['Etapa','Dado necessário'],rows=[['Verificar possibilidade de compra','Cadastro aprovado e perfil compatível'],['Reservar orçamento','Saldo livre, não saldo total'],['Definir ordem','Ativo, quantidade inteira e limite'],['Confirmar negócio','Execução real no simulador; cotação isolada não basta']],
 answer='Cabem 35 CATF3 a R$ 28, com custos totais de R$ 3,19. Sobram R$ 16,81. A ordem pode não executar mesmo com saldo suficiente.'),
page('Por que minha ordem não executou','Coloquei compra limitada a R$ 27,50 e a tela mostra R$ 28. Está com problema?',[
 'Uma compra limitada só executa a preço igual ou inferior ao limite. Se a melhor oferta de venda está em R$ 28, a compra limitada a R$ 27,50 permanece aberta. Na venda, só executa a preço igual ou superior ao limite. O preço do último negócio não garante oferta disponível na mesma condição.',
 'A sessão fictícia de ordens vai das 10h00 às 17h00 em dia útil da Linha Cotidiano. Não há recepção fora desse período nesta edição; não presumir agendamento automático. A ordem expira às 17h se não executada. Pode executar parcialmente conforme quantidade disponível.'],
 columns=['Situação','Resultado'],rows=[['Comprar até R$ 27,50; vendedor pede R$ 28','Não executa nessa oferta'],['Comprar até R$ 28; há 20 ações a R$ 28','Pode executar 20 de uma ordem de 35'],['Cancelar após executar 20 de 35','Cancela só as 15 restantes'],['Enviar sábado ou às 18h','Não recebida nesta edição']],
 answer='Preço limite protege o preço máximo da compra; não garante execução. Sem oferta compatível, a ordem fica aberta até cancelar ou expirar.'),
page('Vender mais barato e medir a perda','Comprei 35 a R$ 28 e vendi a R$ 27. Perdi só R$ 35?',[
 'O resultado realizado compara crédito da venda após custos com o custo total de aquisição da quantidade vendida. Quando há venda parcial, distribuir o custo total pelo número de ações adquiridas e arredondar apenas a apuração final. Não omitir tarifas de compra e venda.',
 'No exemplo de 35 CATF3, custo de aquisição foi R$ 983,19. A venda a R$ 27 gera R$ 945 brutos, R$ 2,90 de corretagem e R$ 0,28 de componente percentual, totalizando crédito de R$ 941,82. O resultado é perda de R$ 41,37, antes de tributos.'],
 columns=['Parcela','Valor'],rows=[['Queda de preço: 35 x R$ 1','R$ 35,00'],['Custos da compra','R$ 3,19'],['Custos da venda','R$ 3,18'],['Perda econômica total','R$ 41,37'],['Crédito da venda em D+2','R$ 941,82']],
 chart={'kind':'bars','title':'Componentes da perda','items':[['Preço',35],['Compra',3.19],['Venda',3.18]]},
 answer='A perda é R$ 41,37 neste exemplo: R$ 35 de preço e R$ 6,37 de custos das duas operações.'),
page('Dinheiro da venda e compra seguinte','Vendi ações sexta. Posso pagar meu boleto de segunda?',[
 'Na Linha Cotidiano, venda executada em sexta-feira, 04/12/2026, liquida na terça-feira, 08/12/2026, até 18h. Sem outro saldo livre, o valor não paga uma conta de segunda. Também não pode financiar compra nova antes da liquidação: a linha não oferece poder de compra antecipado.',
 'A reserva de dinheiro de uma ordem de compra ainda aberta reduz o saldo livre. Cancelar uma parte não executada libera somente a reserva dessa parte e eventuais custos reservados que não serão usados. A liberação não transforma uma venda a liquidar em dinheiro recebido.'],
 steps=['Sexta 04/12: venda executa','Segunda 07/12: D+1','Terça 08/12: D+2 e crédito','Depois do crédito: pagar ou transferir'],
 columns=['Pergunta','Resposta operacional'],rows=[['Posso pagar segunda com a venda de sexta?','Não, sem outro saldo livre'],['A venda pendente rende saldo para Pix?','Não antes de liquidar'],['Posso usar limite de cartão na compra?','Não; não é saldo livre'],['O bot pode vender por mim?','Não; explica regras, não envia ordens']],
 answer='A venda de sexta não cobre boleto de segunda nesta simulação. É preciso outra fonte já disponível ou com liquidação anterior ao vencimento.')])

doc('CAT-ETF-001','ETF sem confundir cota com dinheiro livre','Conheça o ativo fictício CATD11',[
page('O que você compra com uma cota de ETF','Comprar CATD11 é igual a comprar uma ação de uma empresa?',[
 'CATD11 é um ETF fictício que acompanha uma cesta inventada de ações. Cada cota dá exposição à cesta do cenário, não a uma empresa isolada. A compra e venda usam ordens limitadas, quantidade inteira, tarifas e liquidação da Linha Cotidiano. O ativo não representa ETF real registrado.',
 'Diversificação não elimina perda e não garante dinheiro de volta. A cota pode cair e a venda depende de oferta compatível. O catálogo desta edição contém somente CATF3 e CATD11 para renda variável; não presumir acesso a todos os ativos de uma bolsa real.'],
 columns=['Aspecto','CATF3','CATD11'],rows=[['Exposição fictícia','Uma empresa inventada','Uma cesta inventada'],['Unidade mínima','1 ação','1 cota'],['Preço','Varia no simulador','Varia no simulador'],['Custo por ordem','R$ 2,90 + 0,03%','R$ 2,90 + 0,03%'],['Dinheiro após venda','D+2 úteis','D+2 úteis']],
 answer='CATD11 representa uma cesta fictícia e pode ajudar a distribuir exposição, mas não garante retorno nem elimina os custos de negociar.'),
page('Orçamento para uma compra de ETF','Com R$ 1.000 e cota de R$ 50, compro 20 cotas?',[
 'Não cabem 20 cotas no orçamento de R$ 1.000 quando é preciso pagar também as tarifas. Vinte cotas custam R$ 1.000, com R$ 2,90 de corretagem e R$ 0,30 de componente percentual: débito total de R$ 1.003,20.',
 'Dezenove cotas custam R$ 950,00. O componente percentual é R$ 0,29, somado à corretagem de R$ 2,90. O débito total é R$ 953,19 e sobram R$ 46,81. O cálculo usa preço limite de R$ 50; se a ordem executar melhor, conferir o valor executado.'],
 chart={'kind':'bars','title':'Débito total para uma compra','items':[['19 cotas',953.19],['20 cotas',1003.20]],'reference':1000},
 columns=['Quantidade','Financeiro','Tarifas','Total'],rows=[['19 CATD11','R$ 950,00','R$ 3,19','R$ 953,19'],['20 CATD11','R$ 1.000,00','R$ 3,20','R$ 1.003,20']],
 answer='Com esse orçamento cabem 19 cotas, não 20. Sobram R$ 46,81 após os custos operacionais.'),
page('Cota em queda e saída','Se CATD11 cair para R$ 47, quanto recebo vendendo 19?',[
 'A venda de 19 cotas a R$ 47 gera financeiro bruto de R$ 893. O componente percentual é R$ 0,27 e a corretagem é R$ 2,90. O crédito após custos será de R$ 889,83, em D+2 úteis da execução.',
 'Se as mesmas 19 cotas foram compradas a R$ 50 com custo total de R$ 953,19, a perda realizada é R$ 63,36. A diferença de preços sozinha é R$ 57; os demais R$ 6,36 correspondem às tarifas das duas operações. O cálculo não considera tributos.'],
 columns=['Conta','Resultado'],rows=[['19 x R$ 47','R$ 893,00 brutos'],['Tarifas da venda','R$ 3,17'],['Crédito após custos','R$ 889,83'],['Custo da compra anterior','R$ 953,19'],['Perda realizada','R$ 63,36']],
 answer='Receberia R$ 889,83 após custos e antes de tributos. O fato de o produto ser diversificado não impede essa perda.')])

doc('CAT-REN-001','Rentabilidade que aparece no extrato','Saldo de curva, cotas e juros compostos',[
page('CAT Prazo 180 no vencimento','Quanto recebo se eu esperar o vencimento do meu título?',[
 'Cada aplicação em CAT Prazo 180 tem seu próprio principal, data e valor contratual de vencimento. O valor não é obtido pela oferta de recompra antecipada. No lote PR180-A do boletim, a aquisição fictícia de R$ 5.000 ocorreu em 06/08/2026 e o valor contratual é R$ 5.400 em 02/02/2027, após 180 dias corridos.',
 'O crédito contratual é no dia do vencimento se útil, ou no próximo útil, até 18h. A remuneração contratada pressupõe cumprimento do emissor fictício: existe risco de crédito e não há garantia externa declarada. Não projetar para outros lotes os R$ 400 deste exemplo.'],
 columns=['Medida do lote PR180-A','Valor','Serve para'],rows=[['Principal','R$ 5.000,00','Medir ganho ou perda'],['Curva em 03/12/2026','R$ 5.300,00','Acompanhar contabilização'],['Recompra indicativa','R$ 4.920,00','Estimar saída se confirmada'],['Vencimento em 02/02/2027','R$ 5.400,00','Condição contratual do lote']],
 answer='Para PR180-A, a condição contratual é R$ 5.400 em 02/02/2027, antes de tributos e sujeito ao risco do emissor. Isso não é o valor disponível para sair hoje.'),
page('Como simular juros compostos','Se render 0,8% por mês, R$ 1.000 viram quanto em três meses?',[
 'Para uma taxa mensal hipotética constante, o saldo é principal x (1 + taxa)^n. Com R$ 1.000, taxa de 0,8% e três meses completos: 1.000 x 1,008^3 = R$ 1.024,19. Não arredondar o saldo a cada mês para o cálculo final; arredondar ao fim.',
 'Essa taxa é uma hipótese didática solicitada no exemplo, não a remuneração prometida de CAT Reserva, CAT Planejado, CATF3 ou CATD11. CAT Reserva e CAT Planejado dependem de cotas. Se a pergunta pedir rendimento real de um produto, usar preços e períodos efetivamente informados, sem substituir por 0,8%.'],
 columns=['Período hipotético','Saldo aproximado'],rows=[['Início','R$ 1.000,00'],['Após 1 mês','R$ 1.008,00'],['Após 2 meses','R$ 1.016,06'],['Após 3 meses','R$ 1.024,19']],
 chart={'kind':'bars','title':'Ganho acumulado sob hipótese de 0,8% ao mês','items':[['1 mês',8],['2 meses',16.064],['3 meses',24.192512]]},
 answer='Sob essa hipótese, R$ 1.024,19, ganho de R$ 24,19 antes de custos e tributos. Não tratar a hipótese como taxa contratada.'),
page('Cotas não são taxa mensal fixa','Minha Reserva subiu de R$ 1,00 para R$ 1,01 por cota. Quanto ganhei?',[
 'O valor indicativo é quantidade de cotas x preço informado para a data. Para 900 cotas de CAT Reserva adquiridas a R$ 1,00 e avaliadas a R$ 1,01, o valor indicativo é R$ 909,00 e o ganho é R$ 9,00, equivalente a 1% sobre R$ 900. Não se transforma esse resultado em rendimento mensal sem conhecer o período.',
 'A rentabilidade de um intervalo não é garantia para o seguinte. Novos aportes, retiradas e custos devem ser separados da variação de preço. Se o saldo aumentou porque o cliente depositou mais dinheiro, não chamar o depósito de rendimento.'],
 columns=['Evento','Saldo','É rendimento?'],rows=[['900 cotas a R$ 1,00','R$ 900,00','Ponto inicial'],['900 cotas a R$ 1,01','R$ 909,00','R$ 9 de variação de preço'],['Aporte adicional de R$ 100','Depende da quantidade adquirida','Aporte não é rendimento'],['Resgate parcial','Reduz a posição','Retirada não é perda de preço']],
 answer='Nesse intervalo houve ganho indicativo de R$ 9, ou 1%. Para dizer quanto rende ao mês, falta a duração e não há taxa futura garantida.')])

doc('CAT-PAG-001','Pagar, transferir e entender seu saldo','Conta CAT Caixa e movimentação cotidiana',[
page('Seu saldo total pode não estar livre','Tenho R$ 700 na conta. Por que só consigo usar R$ 600?',[
 'Saldo livre de CAT Caixa = saldo liquidado menos reservas de ordens abertas e bloqueios documentados. No exemplo de R$ 700 liquidados com R$ 100 reservados para uma compra, o saldo livre é R$ 600. Um investimento em carteira, venda futura ou limite de cartão não integra essa conta.',
 'Uma ordem cancelada sem execução libera sua reserva. Se parte da ordem já executou, o valor comprometido e os custos da parte executada não voltam por cancelamento. Em dúvida sobre o estado, pedir extrato e registro da ordem; o chatbot não consulta saldo de conta em tempo real.'],
 columns=['Componente do exemplo','Valor','Como tratar'],rows=[['Saldo liquidado','R$ 700,00','Base de cálculo'],['Reserva de compra','R$ 100,00','Subtrair'],['Saldo livre','R$ 600,00','Pode pagar ou transferir'],['Venda futura','R$ 1.100,00','Não somar agora'],['Limite de cartão','R$ 2.000,00','Não é saldo']],
 answer='A diferença está na reserva da ordem. É preciso confirmar se os R$ 100 ainda estão comprometidos; o bot não deve afirmar que liberou dinheiro.'),
page('Transferência instantânea e limite do horário','Posso transferir R$ 1.500 às 22h?',[
 'A transferência instantânea simulada funciona todos os dias. O limite fictício é R$ 5.000 por transação das 06h00 às 19h59 e R$ 1.000 por transação das 20h00 às 05h59, com teto total de R$ 10.000 por dia civil no fuso de São Paulo. É necessário saldo livre suficiente. Os limites são do cenário, não regras gerais do Pix real.',
 'Transferir R$ 1.500 às 22h em uma única transação excede o limite noturno. Uma solicitação de aumento segue análise humana, sem aprovação ou prazo garantidos nesta base. O bot não realiza nem fragmenta transações e não deve sugerir fracionamento para contornar um limite.'],
 columns=['Cenário','Resultado'],rows=[['R$ 800 às 22h; saldo R$ 900; teto diário livre','Cabe no limite, sujeito a validação'],['R$ 1.500 às 22h','Não cabe em uma transação noturna'],['R$ 1.500 às 10h; saldo livre R$ 600','Não cabe no saldo'],['R$ 1.000 às 12h; já transferiu R$ 9.500 no dia','Excede o teto diário em R$ 500']],
 answer='Não em uma única transferência noturna pelas regras desta linha. É preciso observar também saldo livre e o total transferido no dia.'),
page('Agendar não é pagar','Agendei meu boleto. O dinheiro já saiu?',[
 'No cenário, boleto agendado só debita na data programada se houver saldo livre e validação. O agendamento não reserva automaticamente dinheiro nem comprova quitação. A tela deve distinguir agendado, em processamento, pago, recusado e cancelado. O bot pode explicar os estados, mas não muda o agendamento.',
 'Um boleto com vencimento em 07/12 não pode contar com uma venda de ações de 04/12 que só credita em 08/12. Para cancelamento, a instrução deve chegar até 18h do dia útil anterior à data de débito. Depois disso, a base não garante cancelamento; exige conferência humana do estado.'],
 steps=['Agendamento registrado','Verificação de saldo na data','Débito e comprovante se aprovado','Sem saldo: recusado, não pago'],
 columns=['Data programada','Último momento padrão para cancelar'],rows=[['07/12/2026, segunda','04/12/2026, sexta, às 18h'],['28/12/2026, segunda','24/12/2026, quinta, às 18h'],['Situação já paga','Não é cancelamento de agendamento; revisar o caso']],
 answer='Agendado não quer dizer pago. Confirme o estado e o comprovante; para garantir saldo, só conte valores liquidados antes do débito.')])

doc('CAT-EXT-001','Leia um extrato antes de decidir','Três carteiras demonstrativas sem dados reais',[
page('DEMO-CAIXA e a conta que vence hoje','No exemplo DEMO-CAIXA, dá para pagar R$ 1.500 hoje?',[
 'Este é um extrato demonstrativo público, não a conta do usuário. Posição fictícia DEMO-CAIXA em 03/12/2026 às 10h: R$ 700 liquidados em CAT Caixa, R$ 100 reservados para ordem aberta e 900 cotas de CAT Reserva. O preço da Reserva no cenário é R$ 1,00 por cota. Há venda futura de R$ 1.100 para 08/12 e limite ilustrativo de cartão de R$ 2.000.',
 'Há R$ 600 livres agora. Resgatar as 900 cotas de CAT Reserva antes das 14h pode produzir R$ 900 em D+0, até 18h, totalizando R$ 1.500 depois do crédito se não ocorrer outra movimentação. Esse plano não garante pagar antes de o crédito acontecer. O valor da venda futura e o cartão não entram no total disponível hoje.'],
 chart={'kind':'bars','title':'Recursos utilizáveis no exemplo','items':[['Livre agora',600],['Reserva após crédito D+0',900],['Total após o crédito',1500]]},
 columns=['Necessidade','Conclusão'],rows=[['Pagar R$ 1.500 agora, às 10h','Não; só há R$ 600 livres'],['Pagar após crédito da Reserva','Pode caber R$ 1.500, condicionado ao crédito'],['Usar venda futura hoje','Não; liquida em 08/12']],
 answer='Agora não. Depois de resgatar e liquidar a Reserva no mesmo dia, o exemplo alcança R$ 1.500, se não houver outros débitos.'),
page('DEMO-PLANEJADO e o custo de sair','No exemplo DEMO-PLANEJADO, como ficam valor e data do resgate?',[
 'A carteira demonstrativa DEMO-PLANEJADO tem 1.000 cotas de CAT Planejado adquiridas em 04/10/2026 a R$ 10,00 cada, custo total de R$ 10.000. Em 03/12/2026 o lote tem 60 dias corridos. O boletim traz preço de referência de R$ 9,80; o preço futuro de cotização ainda é desconhecido.',
 'Pedido completo em 03/12 às 12h define D=03/12, cotização em 04/12 e crédito em 07/12. Usando apenas a hipótese de cota a R$ 9,80, o valor após desconto é R$ 9.653 antes de tributos. Os 90 dias completos serão atingidos em 02/01/2027, sábado; pedir nesse dia usa a idade de 90 dias e não tem desconto, com D=04/01 e crédito em 06/01.'],
 columns=['Pedido do mesmo lote','Idade','Desconto','Crédito previsto'],rows=[['03/12/2026 às 12h','60 dias','1,5%','07/12/2026'],['01/01/2027 às 12h','89 dias','1,5%','06/01/2027'],['02/01/2027 às 12h','90 dias','Zero','06/01/2027']],
 answer='O pedido de 03/12 credita em 07/12, mas o valor de R$ 9.653 é só uma estimativa usando cota de R$ 9,80. O preço efetivo será o de 04/12.'),
page('DEMO-ACOES e a perda realizada','Vendi 35 CATF3. Por que o saldo é menor que o preço vezes a quantidade?',[
 'DEMO-ACOES registra compra de 35 CATF3 a R$ 28 e custo total de R$ 983,19 em 03/12/2026. Uma venda ilustrativa em 04/12 a R$ 27 gera crédito de R$ 941,82 após custos em 08/12. A diferença para o custo da posição é perda de R$ 41,37.',
 'A venda de 04/12 é um cenário futuro condicionado à execução, não uma operação já concluída em 03/12. O bot deve usar se vender a esse preço ao responder antes da data. O extrato não autoriza assumir que todo usuário tem 35 ações ou que a cotação futura será R$ 27.'],
 columns=['Linha demonstrativa','Valor ou data','Natureza'],rows=[['Compra realizada no cenário','R$ 983,19 em 03/12','Custo da posição'],['Venda hipotética','R$ 945,00 brutos em 04/12','Depende de execução'],['Custos da venda','R$ 3,18','Tabela operacional'],['Crédito condicionado','R$ 941,82 em 08/12','Somente após execução e liquidação'],['Perda condicionada','R$ 41,37','Antes de tributos']],
 answer='O financeiro da venda sofre desconto de tarifas. Neste exemplo, a venda hipotética deixaria R$ 941,82 e realizaria perda de R$ 41,37.')])

doc('CAT-COT-001','Preços e condições do cenário de 3 de dezembro','Boletim fictício das 10h00 de 03/12/2026',[
page('Preços de referência e seus limites','Que preço o chatbot pode usar para fazer as contas?',[
 'Este boletim é um retrato fictício de 03/12/2026 às 10h00 em America/Sao_Paulo. Serve apenas aos exemplos que citam essa data ou assumem expressamente esses preços. Não é cotação ao vivo nem promessa de execução. CATF3 e CATD11 são símbolos inventados e não devem ser procurados como ativos reais para completar a resposta.',
 'Para uma pergunta sobre hoje em data diferente, solicitar preço atualizado ou apresentar cálculo condicional com o preço escolhido pelo usuário. Não chamar este boletim de cotação atual indefinidamente. Preços de CAT Planejado são referência para cenário; resgate usa cota de D+1, que pode mudar.'],
 columns=['Produto ou ativo','Preço de referência','Aplicação'],rows=[['CAT Reserva','R$ 1,00 por cota','DEMO-CAIXA'],['CAT Planejado','R$ 9,80 por cota','Estimativa de saída do lote com 60 dias'],['CATF3','R$ 28,00 por ação','Orçamento de compra'],['CATD11','R$ 50,00 por cota','Orçamento de ETF'],['CATF3 a R$ 27 / CATD11 a R$ 47','Cenários alternativos, não previsões','Cálculos condicionais de venda']],
 answer='Use o preço do evento ou uma hipótese declarada. O boletim de 03/12 não informa automaticamente quanto o ativo vale em outra data.'),
page('Oferta de recompra do título de prazo','Qual a proposta de saída do lote PR180-A?',[
 'PR180-A é um lote demonstrativo de CAT Prazo 180. Principal de R$ 5.000, aquisição em 06/08/2026 e vencimento em 02/02/2027, com valor contratual de R$ 5.400. O valor de curva no retrato é R$ 5.300. Nenhum desses números informa, isoladamente, preço executável de saída antecipada.',
 'A proposta indicativa do cenário é R$ 4.920 pela posição inteira, válida para solicitar confirmação até 17h00 de 03/12/2026. O custo de uma recompra executada é R$ 12, gerando R$ 4.908 antes de tributos, com crédito em D+1. Confirmação de terceiro é necessária; sem ela, não existe saída antecipada assegurada.'],
 columns=['Campo da proposta indicativa','Valor'],rows=[['Identificador','OF-PR180-A-0312'],['Válida até','03/12/2026 às 17h00'],['Preço pela posição inteira','R$ 4.920,00'],['Custo se executar','R$ 12,00'],['Crédito operacional estimado','R$ 4.908,00'],['Estado','Indicativa; exige confirmação']],
 answer='A proposta é indicativa, não liquidez garantida. Depois de expirar, o bot deve pedir nova oferta em vez de repetir R$ 4.920 como preço disponível.'),
page('Livro de ofertas e último negócio','Se o último negócio foi R$ 28, minha compra inteira será a R$ 28?',[
 'O livro fictício de CATF3 mostra 20 ações ofertadas para venda a R$ 28 e mais 50 a R$ 28,20. O último negócio de R$ 28 não garante que todas as unidades desejadas estejam disponíveis nesse preço. Uma ordem limitada de 35 ações a R$ 28 pode executar 20 e deixar 15 abertas.',
 'Se o comprador aceitar limite de R$ 28,20 e o livro não mudar, a compra de 35 pode usar 20 x R$ 28 e 15 x R$ 28,20, financeiro de R$ 983. Com corretagem de R$ 2,90 e componente de R$ 0,29, o débito é R$ 986,19. Este livro é exemplo instantâneo e não previsão de disponibilidade.'],
 columns=['Quantidade na venda','Preço unitário','Financeiro'],rows=[['20 ações','R$ 28,00','R$ 560,00'],['15 das 50 seguintes','R$ 28,20','R$ 423,00'],['35 ações executadas no cenário','Preço médio R$ 28,085714...','R$ 983,00'],['Tarifas da ordem','R$ 2,90 + R$ 0,29','R$ 3,19']],
 answer='Não necessariamente. O volume disponível em cada preço importa; uma ordem limitada pode executar só em parte.')])

doc('CAT-OBJ-001','Decidir pelo prazo e pela necessidade de caixa','Comparações práticas sem promessa de rentabilidade',[
page('Uma conta que vence segunda-feira','Qual dinheiro consegue chegar antes do meu boleto de segunda?',[
 'Comece pela data e hora em que o dinheiro precisa estar livre. Para uma conta de segunda-feira, uma venda de ações de sexta liquida tarde demais nesta linha. Um resgate de CAT Reserva na sexta até 14h pode chegar na própria sexta; depois do corte pode chegar na segunda até 18h, sem garantir horário anterior ao débito.',
 'CAT Planejado pedido sexta até 13h credita na terça, pois cotiza segunda e liquida terça. Não confundir ausência de desconto de saída com disponibilidade imediata. CAT Prazo 180 só atende a data se houver vencimento compatível ou recompra confirmada com prazo suficiente.'],
 columns=['Fonte e pedido em 04/12/2026','Disponibilidade','Serve para boleto de 07/12?'],rows=[['Saldo livre de CAT Caixa','Já disponível','Sim, sujeito ao débito'],['CAT Reserva até 14h','04/12 até 18h','Pode atender'],['CAT Reserva às 15h','07/12 até 18h','Não garante antes do débito'],['CAT Planejado até 13h','08/12 até 18h','Não pelo prazo'],['CATF3 vendido na sexta','08/12 até 18h','Não pelo prazo']],
 answer='Para compromisso com hora certa, só conte saldo já disponível ou crédito anterior confirmado. D+0 ou D+1 até 18h não garante uma conta debitada de manhã.'),
page('Reserva para imprevistos e dinheiro de prazo','Qual produto rende mais e ainda deixa sacar qualquer hora?',[
 'A base não publica ranking de rentabilidade futura. CAT Caixa prioriza disponibilidade, mas não remunera saldo nesta edição. CAT Reserva tem cota variável e horário de resgate. CAT Planejado tem risco de preço e desconto antes de 90 dias. CAT Prazo 180 exige prazo ou oferta de recompra. Renda variável pode oscilar e só vira caixa depois da venda liquidada.',
 'Um objetivo de emergência deve ser comparado com a necessidade de dinheiro em noite ou fim de semana. CAT Reserva pode ter crédito apenas em dia útil, então não é equivalente a saldo livre 24 horas. Isso é uma comparação operacional, não recomendação de percentual de patrimônio.'],
 columns=['Necessidade','O que conferir'],rows=[['Usar à noite ou no fim de semana','Saldo livre em CAT Caixa e limite da transferência'],['Usar no mesmo dia útil','Corte de CAT Reserva e crédito até 18h'],['Prazo de 90 dias','Desconto e risco de preço do CAT Planejado'],['Esperar vencimento específico','Condição de cada lote de CAT Prazo 180'],['Buscar exposição a ações','Risco, custos e horizonte; sem retorno garantido']],
 answer='Não há produto com maior retorno futuro garantido e saque irrestrito nesta base. Compare disponibilidade, risco e custos antes de escolher.'),
page('Quando faltam dados para dizer se vale a pena','Devo vender meu investimento agora ou esperar?',[
 'O bot deve pedir produto, quantidade, custo de aquisição, data, preço de saída, prazo para uso do dinheiro e tarifas aplicáveis. Com esses dados, pode comparar resultado operacional e data de disponibilidade. Não pode concluir o que a pessoa deve fazer sem conhecer seu contexto nem garantir preço futuro.',
 'Uma comparação pode mostrar saída hoje e cenários de esperar, sempre explicitando hipótese de preço. Não somar economia de desconto e ganho esperado como se ambos fossem certos. Não tratar perda não realizada como dinheiro já perdido em uma venda que ainda não aconteceu.'],
 steps=['Quanto você precisa e quando?','Qual produto e lote?','Qual preço pode ser executado?','Quanto sobra após custos?'],
 columns=['Falta no pedido','Pergunta de esclarecimento'],rows=[['Só diz meu investimento','Qual produto e lote?'],['Quer saber prejuízo','Quanto pagou, incluindo custos?'],['Quer sacar hoje','Qual horário e há pedido confirmado?'],['Quer valor líquido','Após quais custos? Tributos não estão definidos.']],
 answer='O sistema deve ajudar a comparar números e prazos, deixando claras as hipóteses. Uma resposta útil pode ser uma pergunta específica que evita um cálculo errado.')])

doc('CAT-PRO-001','Proventos e aportes sem confusão','Eventos fictícios e crescimento da posição',[
page('Dividendos e data de direito','Comprei CATF3 hoje. Já tenho direito ao pagamento anunciado?',[
 'No evento fictício EV-CATF3-1226, o valor anunciado é R$ 0,40 por ação. Tem direito quem estiver na posição elegível ao encerramento de 07/12/2026. A partir de 08/12, compras não recebem este evento. O crédito é previsto para 15/12/2026, em CAT Caixa. A elegibilidade deste exemplo usa a posição de negócios executados, independentemente da liquidação financeira.',
 'Com 35 ações elegíveis, o crédito anunciado é R$ 14 antes de tributos. Comprar em 08/12 não dá direito ao mesmo anúncio. Vender a partir de 08/12 não retira direito já registrado em 07/12. Provento anunciado não é saldo disponível antes do crédito e não garante repetição do pagamento.'],
 steps=['07/12: data de direito','08/12: compras sem este direito','15/12: crédito previsto','Após crédito: saldo em conta'],
 columns=['Situação no cenário','Direito ao evento'],rows=[['35 ações elegíveis em 07/12','R$ 14 anunciados'],['Compra só em 08/12','Não recebe este evento'],['Venda em 08/12 após direito registrado','Preserva direito já adquirido']],
 answer='É preciso conferir a data de direito e a execução da compra. O anúncio de R$ 0,40 não é rendimento mensal garantido.'),
page('Desdobramento não cria dinheiro','Dobrou a quantidade de ações. Meu patrimônio dobrou?',[
 'No evento fictício EV-CATF3-SPLIT, com efeito em 18/12/2026, cada ação é desdobrada em duas. Uma posição de 35 ações vira 70. Sem outra mudança de mercado, preço de referência de R$ 28 passa a R$ 14 e o valor total continua R$ 980. Não é aporte ou dividendo.',
 'O custo total de aquisição permanece igual, e o custo médio por unidade é dividido por dois. Ordens abertas são canceladas antes do evento nesta simulação; o participante precisa enviar nova ordem com quantidade e preço desejados. Não presumir ajuste automático de uma ordem já expirada.'],
 columns=['Medida','Antes','Depois, sem oscilação'],rows=[['Quantidade','35 ações','70 ações'],['Preço de referência','R$ 28,00','R$ 14,00'],['Valor da posição','R$ 980,00','R$ 980,00'],['Custo total do exemplo','R$ 983,19','R$ 983,19']],
 chart={'kind':'bars','title':'Valor total antes e depois do desdobramento','items':[['Antes',980],['Depois',980]]},
 answer='Não. A quantidade dobra e o preço de referência cai pela metade. O evento, sozinho, não dobra o patrimônio.'),
page('Aporte recorrente e dinheiro necessário','Se eu colocar R$ 500 por mês, quanto vem de aporte e quanto de rendimento?',[
 'Sem rendimento e sem retiradas, doze aportes de R$ 500 somam R$ 6.000. Esse é dinheiro aportado, não ganho. Para um cálculo com rendimento, informar taxa hipotética, momento de cada aporte, número de períodos e custos. O simulador não atribui taxa real futura a produto sem regra.',
 'No plano de aportes recorrentes, o agendamento não reserva dinheiro nem gera crédito. Se faltar saldo livre na data, o aporte é recusado e não é repetido automaticamente. Uma nova tentativa exige nova instrução no simulador. Não usar limite de cartão nem venda ainda a liquidar para completar o aporte.'],
 columns=['Situação','Resultado documentado'],rows=[['12 aportes de R$ 500, sem retorno','R$ 6.000 de principal'],['Diz apenas rende ao mês','Pedir a taxa e a hipótese de cálculo'],['Saldo livre R$ 400 para aporte de R$ 500','Não executar o aporte integral'],['Venda pendente de R$ 1.000','Ainda não é saldo para aportar']],
 answer='Sem taxa e sem período de rendimento definidos, dá para confirmar R$ 6.000 de aportes. Não dá para inventar o ganho futuro.')])

# Distratores deliberados: úteis para testar relevância, fora do índice padrão.
doc('CAT-INT-001','Reserva de auditórios e salas','Distrator editorial para teste de recuperação',[
page('Reserva de espaço para ações internas','Quais expressões deste documento podem confundir uma busca?',[
 'Esta circular fictícia trata exclusivamente da reserva de salas e auditórios para ações internas de comunicação. A palavra reserva significa agendamento de espaço. A palavra ações significa atividades de equipe. Não há instrução de investimento, prazo de resgate, limite de conta ou preço de ativo.',
 'As cotas de inscrição do encontro correspondem a lugares no auditório, não a cotas financeiras. Um buscador não deve usar este material para responder quando um cliente pode sacar dinheiro ou comprar ações. Este documento é um distrator deliberado, não fonte de condições financeiras.'],
 columns=['Expressão','Sentido neste arquivo'],rows=[['Reserva','Agendamento de sala'],['Ações','Atividades internas'],['Cotas de inscrição','Vagas de evento']],
 answer='Não usar esta circular como evidência para regras de dinheiro.')],normative=False,index=False)

doc('CAT-INT-002','Campanha visual de fim de ano','Distrator editorial para teste de recuperação',[
page('Liquidação de materiais promocionais','Uma campanha com a palavra liquidação define prazo financeiro?',[
 'A campanha fictícia usa a palavra liquidação para reduzir o estoque de canecas e cadernos promocionais. O termo saque aparece no roteiro de uma dinâmica esportiva da equipe. A campanha não trata de liquidação de ações, retirada de investimentos ou transferência de recursos.',
 'O documento foi separado para avaliar buscas que confundem palavras iguais em contextos diferentes. Não deve integrar o índice padrão de respostas financeiras nem receber prioridade sobre documentos de produto. Nenhum brinde, desconto comercial ou atividade altera a tabela de tarifas.'],
 columns=['Expressão','Contexto correto'],rows=[['Liquidação','Estoque de brindes'],['Saque','Dinâmica esportiva'],['Campanha de ações','Comunicação interna']],
 answer='Este arquivo não sustenta resposta sobre investimentos; serve apenas ao teste de relevância.')],normative=False,index=False)
