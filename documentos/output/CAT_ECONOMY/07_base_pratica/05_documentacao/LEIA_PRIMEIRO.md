# Linha Cotidiano CAT ECONOMY

Material FICTÍCIO criado em 03/12/2026 para tornar o chatbot útil em dúvidas sobre movimentação de dinheiro. Os documentos anteriores da Estrutura Horizonte foram preservados, inclusive suas regras e lacunas. Esta linha em reais é um conjunto de produtos diferente da Horizonte em dólares.

## O que há de novo

São 12 documentos financeiros, com 38 páginas, tabelas de decisão, linhas do tempo, cálculos e gráficos. Cada página é uma cláusula independente, com data, versão e identificação FICTÍCIO. O texto das tabelas e gráficos é pesquisável; os PDFs não são imagens de páginas.

| Documento | Pergunta prática que ajuda a responder |
| --- | --- |
| CAT-PRD-001 | Qual é meu produto e onde encontro as condições? |
| CAT-LIQ-001 | Quando o dinheiro estará disponível para pagar ou transferir? |
| CAT-SAI-001 | Quanto perco ou deixo de ganhar se sair antes? |
| CAT-TAR-001 | Quais custos entram na conta da compra e da venda? |
| CAT-ACO-001 | Quantas ações cabem no orçamento e quando entra a venda? |
| CAT-ETF-001 | Como comprar ETF e calcular uma eventual perda? |
| CAT-REN-001 | Quanto é rendimento e quanto é apenas saldo de curva? |
| CAT-PAG-001 | Qual saldo posso usar, qual limite vale e o boleto está pago? |
| CAT-EXT-001 | Como ler os exemplos de carteira e a necessidade de caixa? |
| CAT-COT-001 | Qual preço datado posso usar e até quando vale uma proposta? |
| CAT-OBJ-001 | Qual fonte de dinheiro atende uma despesa com data definida? |
| CAT-PRO-001 | Tenho direito ao provento e o desdobramento cria patrimônio? |

## Consulta e indexação

O novo `manifesto_pratico.json` autoriza somente os 12 PDFs financeiros de `01_documentos`. O carregador do projeto lê esse cadastro adicional junto do manifesto antigo. A primeira consulta posterior à implantação sincroniza os arquivos novos pelo fluxo de atualização existente; essa etapa usa a API de embeddings configurada no projeto. A produção de vetores com o provedor real não foi acionada durante a criação do material.

Não indexar o guia completo de leitura, fontes editáveis, gabarito, documentação ou arquivos de produção. São representações repetidas ou materiais de desenvolvimento. O guia completo em PDF reúne os 12 documentos para revisão humana; não é uma fonte adicional no índice.

Os dois distratores em `04_distratores_nao_indexar` foram criados deliberadamente com palavras parecidas em contextos sem relação com dinheiro. Não entram no índice padrão. Para um ensaio de relevância, montar um índice isolado e medir se o chatbot deixa de citá-los em perguntas financeiras. Não misturar esse ensaio com a base normal.

## Como a base evita falsas respostas

- A Horizonte conserva carência de 30 dias e ausência de liquidação documentada. Ela não herda D+0 do CAT Reserva.
- A Linha Cotidiano tem calendário, cortes, custos e liquidação próprios. Não herda a taxa de US$ 10 da Horizonte.
- Os valores das carteiras DEMO são exemplos públicos. Não são saldo nem investimentos da pessoa que conversa com o bot.
- Cotações são retratos datados, não preços ao vivo. Ofertas indicativas podem expirar e não garantem execução.
- “Após custos operacionais” não significa líquido de tributos. Tributação real, elegibilidade por idade e recomendação individual continuam fora da base.
- Lotes sintéticos com aquisição anterior à publicação permitem simular idade e vencimento. Não demonstram que esses termos estavam publicados naquela data.
- O sistema explica e calcula; não envia ordens, transfere dinheiro ou aprova cadastro.

O gabarito novo é separado do antigo e contém casos de leitura, cálculos, horários de fronteira, feriados, preços vencidos e ausência de dados. Esses casos são de desenvolvimento. A avaliação final deve incluir perguntas independentes não usadas para ajustar o sistema.

## Referências reais de autoria

Consultadas em 03/12/2026. Foram usadas para escolher temas e organizar explicações; todos os produtos, preços, prazos, tarifas e calendários acima foram inventados. Nenhuma taxa ou regra da CAT é apresentada como condição real de outra instituição.

- [CVM — ordens e livro de ofertas](https://www.gov.br/investidor/pt-br/investir/como-investir/como-funciona-a-bolsa/ordens-e-book-de-ofertas): estrutura de explicação sobre limite de preço, execução e quantidade disponível.
- [CVM — fundos de investimento](https://www.gov.br/investidor/pt-br/investir/tipos-de-investimentos/fundos-de-investimentos): distinção de datas de conversão e pagamento e leitura por características de produto.
- [Tesouro Direto — riscos do resgate antecipado](https://www.tesourodireto.com.br/b/riscos-do-resgate-antecipado): escolha do tema “valor no extrato não é necessariamente preço de saída” e comparação de horizontes, sem reproduzir taxa real.
- [Banco Central — perguntas sobre Pix](https://www.bcb.gov.br/meubc/faqs/s/pix): organização de perguntas de pagamentos, agendamento e limites; a abertura automatizada depende de JavaScript. Os limites numéricos da CAT são fictícios.
- [B3 — mercado fracionário](https://borainvestir.b3.com.br/tipos-de-investimentos/renda-variavel/acoes/o-que-e-o-mercado-fracionario-como-investir-nele/): escolha do exemplo de compra com orçamento pequeno. O catálogo CAT permanece inteiramente inventado.
