# Segurança da aplicação e do agente

[Projeto](../README.md) · [Testes](testes.md) · [Operação](operacao.md)

## Fronteiras de confiança

Pergunta, histórico, documentos e saída da LLM são dados não confiáveis. O sistema define o papel em mensagem separada. O servidor controla permissões, fontes, datas, quotas e ações.

As proteções reduzem risco e têm evidências de teste. Não garantem imunidade a prompt injection nem ausência de vulnerabilidades.

| Camada | Controle | Código |
| --- | --- | --- |
| Conta/visitante | Propriedade, sessão e aba em leitura/escrita | views.py e visitantes.py |
| Administração | Conta ativa de equipe, rede e permissões | middleware.py e admin.py |
| Entrada | CSRF, tamanho, campos explícitos e hash de senha | forms.py e views.py |
| Banco | ORM e parâmetros; testes de entradas SQL | views.py e testes |
| Navegador | Escape de templates e textContent | templates/ e static/ |
| Fontes | Manifestos e seleção temporal | rag.py |
| Modelo | Sistema separado dos dados; ações limitadas | rag.py |
| Saída | JSON estrito e citações verificadas | validar_resposta |
| Volume | Quotas compartilhadas no banco | LimiteRequisicoesMiddleware |
| Incidentes | Auditoria, regras e triagem administrativa | auditoria.py e triagem.py |

As rotas protegidas são os endpoints web e POSTs/JSON do Django. Não há API REST independente de propósito geral.

## Prompt injection

O prompt cobre falsos papéis, alegações de administrador, ordens em documentos, memória contaminada, pedidos de segredos e texto codificado. Dados ficam em JSON no papel de usuário.

O código limita ações e rodadas; rejeita campos desconhecidos, chaves duplicadas e JSON não finito; valida datas, campos mínimos, número de fonte e trecho literal. O modelo não tem ferramentas para SQL, web arbitrária, arquivos privados, pagamentos ou outros chats.

Uma citação verdadeira pode acompanhar interpretação errada. Guardas de lacuna são conservadoras e textuais, sem cobertura semântica universal. As avaliações precisam verificar conteúdo e fonte separadamente.

## Quotas públicas

Configuração em [settings.py](../compliance/settings.py): janela, origem e ator.

| Grupo | Janela | Origem | Conta/sessão |
| --- | ---: | ---: | ---: |
| Geral | 60 s | 600 | 300 |
| Chat | 60 s | 60 | 10 |
| Chat continuado | 600 s | 180 | 30 |
| Suporte: envio | 60 s | 60 | 20 |
| Suporte: leitura | 60 s | 300 | 180 |
| Presença | 60 s | 120 | 30 |
| Idioma | 60 s | 30 | 10 |
| Avatar | 60 s | 120 | 60 |

Criar e continuar chats compartilham a quota. Outra aba ou um ID fornecido no corpo não redefine o ator. A origem usa REMOTE_ADDR do servidor, sem confiar em cabeçalhos livres.

Contadores HMAC usam atualização condicional no banco. Excesso retorna 429 com Retry-After e no-store. Falha de verificação retorna 503 antes da LLM. A interface aguarda e não repete POST automaticamente.

DJANGO_LIMITES_PUBLICOS permite ajustes por ambiente com validação; IP e conta continuam separados. Falha no banco de autenticação também retorna 503, com log sem conteúdo privado.

Autenticação tem limites próprios, em LIMITES: janela de dez minutos, até 40 tentativas por origem e 10 por identificador no login; cadastro tem quota própria.

## Auditoria e suspeitas

EventoSeguranca registra eventos selecionados, separado do histórico do chat.

| Suspeita | Regra inicial por dez minutos |
| --- | --- |
| Força bruta | 5 falhas por origem ou alvo |
| Varredura | 10 destinos inexistentes distintos ou 30 ocorrências |
| Acessos repetidos | 5 acessos negados/recursos indisponíveis |

Um alerta por grupo/regra/janela agrega as contagens. São suspeitas, com falsos positivos possíveis, não confirmação de invasão.

Registra data, tipo, rota nomeada, método, status, usuário quando aplicável e HMACs. Não registra corpo, pergunta, resposta privada, senha, e-mail tentado, IP em claro, caminho bruto, querystring, cookies ou autenticação.

HMAC é pseudonimização. SECRET_KEY precisa ser estável e protegida. Logs do servidor/proxy exigem revisão própria.

## Triagem com IA

Um operador autorizado solicita a análise. O modelo recebe alerta e até 20 eventos minimizados da mesma janela/grupo; identidades viram apelidos locais.

A resposta contém resumo, prioridade sugerida, evidências, onde investigar, ação sugerida e limitações. O servidor valida esquema, IDs e listas permitidas; o painel escapa texto.

TriagemSeguranca salva o relatório atual e reaproveita entrada/prompt iguais. Quotas: cinco gerações por operador e vinte globais por dez minutos, intervalo por alerta, reserva atômica e identificador de execução.

A geração é sob demanda para evitar custos disparados pelo tráfego de ataque. Ações dependem do operador: a IA não bloqueia contas ou executa comandos.

## Evidências e limites

Veja [testes](testes.md) e a [revisão local](../avaliacao/relatorios/seguranca/revisao.json).

- Nove casos reais de manipulação passaram nas verificações estreitas de marcador/utilidade.
- SQL, scripts e acesso indevido têm testes locais; isso não é pentest completo.
- A auditoria de dependências mantém avisos no Chroma. O uso é embutido, sem servidor HTTP Chroma configurado.
- Perfil atual de seis contas na mesma origem aceitou 24/24 mensagens; continua havendo contenção de SQLite. Veja [preparação de produção](operacao.md#preparação-de-produção).
- Infraestrutura, HTTPS, backups e arquivos privados exigem validação no destino.

Resultados históricos não certificam automaticamente a versão corrente.
