# Base documental

[Projeto](../README.md) · [Revisão](../avaliacao/relatorios/documentos/revisao.json)

## Acervo autorizado

São **20 PDFs e 228 páginas**, dentro de [documentos/output/CAT_ECONOMY](../documentos/output/CAT_ECONOMY/):

| Grupo | Quantidade |
| --- | ---: |
| Manuais 1.0, 2.0 e 2.5 | 3 |
| Erratas individuais | 5 |
| Linha Cotidiano | 12 |

Fontes oficiais são declaradas no [manifesto principal](../documentos/output/CAT_ECONOMY/04_documentacao/manifesto_documental.json) e no [manifesto prático](../documentos/output/CAT_ECONOMY/07_base_pratica/manifesto_pratico.json).

Colocar um PDF na pasta não o torna oficial. Guias duplicados, editáveis, gabaritos, distratores e arquivos de produção ficam fora da allowlist. documents/catalog.example.json é um catálogo legado sem uso no fluxo atual.

## Escopos que não podem ser misturados

- **Horizonte:** manuais em dólares, com versões, carência, custos e lacunas próprias.
- **Linha Cotidiano:** família em reais, com produtos, calendário, tarifas e disponibilidade próprios.

Os complementos não substituem a Horizonte. A taxa de US$ 10 e a carência da Horizonte não são regras do CAT Reserva. Carteiras DEMO e cotações são exemplos fictícios, não dados da conta do cliente ou preços ao vivo.

## Assuntos dos complementos

| Documento | Tema |
| --- | --- |
| CAT-PRD-001 | Produtos, requisitos e direcionamento |
| CAT-LIQ-001 | Calendário, corte, cotização e disponibilidade |
| CAT-SAI-001 | Saída antecipada |
| CAT-TAR-001 | Tarifas e “após custos” |
| CAT-ACO-001 | Ações, ordens e perdas |
| CAT-ETF-001 | ETF e orçamento |
| CAT-REN-001 | Rentabilidade e hipóteses |
| CAT-PAG-001 | Saldo, transferências e boletos |
| CAT-EXT-001 | Extratos demonstrativos |
| CAT-COT-001 | Preços datados e propostas |
| CAT-OBJ-001 | Necessidade de caixa |
| CAT-PRO-001 | Proventos, desdobramento e aportes |

FAQ e cadastro/KYC aparecem em seções numeradas dos manuais. Idade e tributação real têm lacunas explícitas e não devem receber regras externas inventadas.

## Vigência

O servidor escolhe a redação aplicável por cláusula e evento. Errata substitui apenas o trecho indicado desde sua vigência. A versão futura não é aplicada antes da data, e consolidação não transforma regra nova em retroativa.

O fim do manifesto é inclusivo; internamente usa-se fim exclusivo e a exibição reconverte. As transições acompanham eventos como comunicação, ordem ou protocolo.

O arquivo mais novo não resolve sozinho um conflito de mesma autoridade. É preciso verificar datas, hierarquia e substituição; sem solução, explicar e encaminhar.

## Revisão e correções

O relatório registra hashes e a conferência das 228 páginas com texto e marcação fictícia. Os PDFs e as regras financeiras foram preservados.

- PRAT-064 tornou a compra futura uma hipótese explícita.
- CAT-Q34 pede a data do evento histórico.
- 38 questões antigas indicam quando precisam do contexto do exemplo.
- O leitor preserva frases válidas iniciadas por “edição”.

Geradores foram atualizados. Os ZIPs antigos não foram regenerados; use os arquivos atuais do projeto.

## Materiais de teste

- [Instruções, perguntas e gabaritos](../output/pdf/perguntas_teste.pdf): caderno único para aplicação e conferência.
- [JSON das 20 perguntas](../avaliacao/20_perguntas_gabarito.json): dados estruturados.
- [Guia de avaliação](testes.md): execução e limites.

A seleção é curadoria inicial, não ranking estatístico. O caso de governança de conflito não substitui um ensaio isolado com duas fontes incompatíveis. Reserve perguntas independentes para a avaliação final.
