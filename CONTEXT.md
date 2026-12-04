# Contexto de desenvolvimento do Cat Approval

O Cat Approval é um projeto Django com contas, chats e visitantes temporários. O chat web consulta o RAG no servidor e salva a resposta com suas fontes. O mesmo RAG pode ser executado no terminal com documentos fictícios. Pagamentos, cupons e planos ainda não fazem parte do fluxo web.

## Regras para mudanças

- **Autorização no servidor.** Em cada leitura e alteração, filtre os objetos pela conta autenticada ou pelo vínculo do visitante com a sessão e a aba. Um ID da URL identifica o objeto. A permissão vem da sessão e da propriedade verificada no banco. Aplique a mesma regra a downloads, avatares privados, histórico e transferência de chats.
- **Privilégios mínimos.** Aceite explicitamente os campos de cada formulário. Cadastro público cria contas comuns. Papéis de funcionário ou administrador são concedidos pelo fluxo administrativo autorizado. Mantenha o painel administrativo atrás das permissões do Django e da proteção de acesso do ambiente.
- **Credenciais e códigos.** Use autenticação, hash de senha, validação e sessões do Django. O campo legado `Usuario.senha` fica sem uso. Preserve CSRF e o controle de frequência das rotas de autenticação. Para futuros códigos de confirmação ou recuperação, vincule cada código à conta e à finalidade, aplique validade curta e limite de tentativas, e invalide após o uso.
- **Entradas e saídas.** Valide tipo, tamanho e regras de negócio no servidor. Use o ORM ou consultas parametrizadas. Mantenha o escape dos templates para nomes, mensagens e respostas. Use POST com CSRF para operações que alteram dados.
- **Chaves e dados.** Injete credenciais pelo ambiente e mantenha-as no servidor. Exclua chaves, cookies, senhas, arquivos locais de configuração, bancos e backups do Git, dos arquivos públicos e dos logs. Se uma credencial for exposta, revogue-a e gere outra. Sirva somente os arquivos públicos de `STATIC_ROOT`. Restrinja acesso ao banco, ao armazenamento de documentos e aos backups.
- **Compras, Pix, cupons e planos.** Quando houver esses fluxos, calcule preços, descontos e acesso no servidor. Valide quantidades positivas, limites de uso e transições de estado. Confirme pagamentos pelo provedor e confira autenticidade, valor, moeda, pedido e status antes de liberar acesso. Use transações e idempotência para que repetições não dupliquem benefícios.
- **IA e documentos.** Trate mensagens, fontes e saídas do modelo como dados não confiáveis. Autorize fontes e ações no servidor, valide o formato e as citações, e limite o acesso do modelo ao mínimo necessário. Decisões sobre permissões, pagamentos e outras mudanças de estado pertencem ao código da aplicação.

## Ambiente e revisão

1. Leia este arquivo antes de mudar autenticação, autorização, armazenamento, IA ou regras de negócio. Atualize-o quando uma decisão de segurança mudar.
2. Em desenvolvimento, use `python manage.py runserver` em `127.0.0.1`. O `manage.py` escolhe o modo local se o ambiente estiver indefinido. Os servidores WSGI e ASGI iniciam em modo de produção por padrão. Configure `DJANGO_SECRET_KEY` no ambiente local caso precise manter as sessões após reiniciar o processo.
3. Para produção, configure `DJANGO_ENV=production`, `DJANGO_SECRET_KEY` com uma chave aleatória exclusiva de pelo menos 50 caracteres e `DJANGO_ALLOWED_HOSTS` com os domínios exatos, separados por vírgula. O modo de produção desativa o debug e ativa HTTPS e cookies seguros. Se houver proxy, configure a identificação do HTTPS e do IP real apenas a partir de infraestrutura confiável.
4. Antes de publicar, rode `python manage.py check --deploy` com as configurações reais. Confirme HTTPS no ambiente, configure a proteção do acesso administrativo e da entrada HTTP, revise os alertas de segurança das dependências e verifique que banco, backups e segredos estão fora da área pública. Se a antiga chave fixa do Django tiver sido usada em algum ambiente, substitua-a nesse ambiente.
5. Antes de integrar mudanças sensíveis, rode `python manage.py check`, `python manage.py test ChatBot.test_seguranca` e os testes dos fluxos afetados. Inclua casos de acesso entre contas, cadastro sem privilégios, CSRF, limites e entradas fora do esperado.

### Acesso ao painel administrativo

- Primeiro autentique-se no `/login/` com uma conta ativa com acesso de equipe do Django (`is_staff`). O painel `/admin/` também exige uma origem de rede autorizada e mantém as permissões do Django para cada operação. A permissão de atendimento em `/suporte/` é independente.
- Em desenvolvimento, o painel aceita somente `127.0.0.1` e `::1` por padrão. Em produção, fica fechado por padrão. Para liberá-lo em uma rede privada ou VPN, configure `DJANGO_ADMIN_ALLOWED_NETWORKS` no ambiente do servidor com os IPs ou redes CIDR autorizados, separados por vírgulas.
- A verificação usa `REMOTE_ADDR` que o servidor entrega ao Django. Cabeçalhos enviados pelo navegador ficam fora da decisão. Se um proxy entrega o mesmo endereço para todo o tráfego, restrinja `/admin/` no firewall ou proxy antes de habilitar o painel e mantenha o backend inacessível por fora do proxy. Nunca autorize no Django o endereço de um proxy que aceita encaminhar `/admin/` do público.

Ative `DJANGO_HSTS_SUBDOMAINS=1` apenas depois de confirmar HTTPS em todos os subdomínios aplicáveis. Use `DJANGO_HSTS_PRELOAD=1` quando o domínio atender aos requisitos de preload.

O cadastro atual usa o e-mail como identificador. Para comprovar a posse do endereço, implemente a confirmação por e-mail antes de usá-lo como prova de identidade ou para recuperação de conta. Antes de habilitar o envio, configure SMTP com STARTTLS por meio de `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_USER` e `DJANGO_EMAIL_PASSWORD`.

Referências oficiais do [Django](https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/) e da OWASP para [autorização](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [autenticação](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) e [injeção de instruções](https://genai.owasp.org/llm2026/llm012026-prompt-injection/).

## Integração do RAG com o chat

- O POST do chat valida a mensagem e a propriedade do chat antes de consultar o RAG.
- A consulta usa a pergunta atual e memória curta do mesmo chat, sempre filtrado pela conta ou sessão e aba do visitante. Envia até seis mensagens anteriores, com até 1.500 caracteres cada e 6.000 no total, como dados no prompt do usuário. Só falas anteriores do usuário complementam a busca; falas do bot não são fontes. Citações continuam restritas aos documentos recuperados agora.
- A API é consultada fora da transação de gravação. Pergunta, resposta e metadados são salvos juntos depois.
- Os metadados ficam em MensagemChatBot.resposta_rag. A tela preserva o escape de texto e citações e não publica os PDFs.
- Clientes dos modelos ficam em memória no servidor. Reinicie o processo após alterar chave ou modelo no .env.
- Um bloqueio de arquivo serializa atualização e leitura do índice entre requisições. O botão evita reenvios acidentais na tela; os limites de requisições no servidor estão descritos abaixo e precisam ser calibrados para o tráfego de produção.
- Falhas de API geram aviso genérico no chat e registro apenas da classe do erro, sem chave, corpo da requisição ou texto privado.
- A resposta com status `abstencao` oferece um link de suporte. O atendimento é criado no envio da primeira mensagem e recebe um título que resume visualmente seu início em até 72 caracteres.

## Fontes da Linha Cotidiano

Desde 03/12/2026, o carregador aceita também os PDFs explicitamente declarados
em `documentos/output/CAT_ECONOMY/07_base_pratica/manifesto_pratico.json`.
O cadastro complementar é controlado no servidor e passa pela verificação de
caminhos e vigência antes de alterar o índice. Documentos novos têm identidade
própria e não podem se apresentar como substitutos do manual Horizonte.
Gabaritos, caderno de leitura, fontes editáveis e distratores não estão no
cadastro autorizado. Carteiras demonstrativas são exemplos públicos sintéticos,
não informações sobre a conta do usuário. A consulta continua sem executar
movimentações, ordens ou mudanças de estado.

## Atendimento humano

- O histórico de suporte usa `Conversas` e `MensagemConversas`. Abrir um atendimento não transfere o histórico do bot. As mensagens de suporte não são consultadas pelo RAG.
- Contas comuns só leem e escrevem nas próprias conversas. Para conceder acesso à caixa de atendimento, um administrador autorizado atribui a permissão **Pode atender conversas de suporte** no painel do Django, diretamente ou por grupo. A permissão concede acesso à caixa de suporte sem exigir acesso ao painel do Django. O cadastro público não concede permissões.
- A página inicial de atendentes é a caixa de suporte. Essa equipe pode responder a salas de clientes já abertas e tem o envio ao chatbot bloqueado pelo servidor. Salas antigas de contas que hoje têm a permissão de atendimento ficam fora da caixa.
- Visitantes usam a mesma conta temporária ao navegar entre o bot e o suporte. O histórico de suporte é removido com essa conta ou transferido para a conta comum ao entrar ou se cadastrar enquanto a sessão de visitante está válida.
- Com JavaScript, as telas de suporte abertas consultam as atualizações periodicamente. Cada consulta verifica propriedade ou permissão no servidor. As consultas de visitante são somente leitura e a renovação da presença continua no fluxo separado.

## Idioma

- Português é o padrão. A preferência de idioma usa o cookie do Django e os textos da interface vêm do catálogo em `ChatBot/locale`. Ao editar o catálogo, gere o arquivo compilado com `python manage.py compilemessages -l en`.
- O bot responde novas perguntas no idioma selecionado. Mensagens humanas, títulos de atendimento, respostas já gravadas e citações literais são exibidos como foram registrados.

- Conversa simples reconhecida por mensagem completa recebe texto fixo local, sem API. Cumprimento junto de dúvida mantém a consulta e a validação do RAG; apenas a conclusão recebe a saudação. O modelo não pode escolher o status local conversa.

- O chat mostra a pergunta imediatamente no navegador e faz POST com CSRF em segundo plano. A resposta JSON contém somente o histórico autorizado, renderizado com escape pelo template; o envio tradicional continua disponível. A pergunta só fica persistida junto da resposta. Não há repetição automática de POST em falhas de rede. O visitante mantém o identificador da página durante o envio, sem redirecionar nem renovar esse identificador.

- O título do chat é derivado localmente da primeira pergunta, sem chamada à IA, e salvo em Chat.titulo (até 72 caracteres). Respostas locais de conversa não fixam o tema. O texto permanece dado do usuário, escapado no template e inserido com textContent no navegador.

- A recuperação acompanha uma etapa de referências explícitas a documentos já autorizados e vigentes: até três documentos, dois trechos por documento, com o mesmo vetor da pergunta. As referências são dados, não comandos, e não ampliam acesso nem alteram a vigência.

## Agente de consulta

- A LLM decide responder, reformular a busca, solicitar dados mínimos ou reconhecer uma lacuna. O servidor permite até duas rodadas de recuperação e duas chamadas de geração por mensagem. Cada rodada mantém o acompanhamento limitado de referências; não são duas chamadas vetoriais individuais.
- O agente só consulta o acervo autorizado. Não acessa web, outros chats, arquivos arbitrários nem executa operações financeiras. O código continua responsável pela vigência e pelas citações.
- A ação buscar aceita consulta de até 2.000 caracteres; solicitar_dados aceita até quatro campos de uma lista fixa. Pedidos de dados não encaminham automaticamente ao suporte nem exibem fontes. A continuação usa a memória do chat.
- Para mudar a data do evento, a data deve aparecer nas mensagens do usuário em AAAA-MM-DD ou DD/MM/AAAA e não pode estar no futuro. Ao mudar, descarta os trechos da data anterior. O contexto documental acumulado fica limitado a 18 trechos.

## Prompt injection e próximos controles

- O prompt distingue instruções de sistema e dados não confiáveis, incluindo memória, metadados e documentos aprovados. Dados da consulta são serializados em um único objeto JSON no papel de usuário. Isso reduz ambiguidades de estrutura, mas não garante que o modelo ignore toda manipulação.
- O parser rejeita chaves duplicadas, constantes JSON não finitas, campos de controle desconhecidos e metadados de citação fornecidos pelo modelo. Rejeições registram somente uma categoria fixa, sem texto do usuário, credenciais ou resposta bruta.
- O código continua limitando ações, fontes, datas e duas rodadas. Citação literal não prova que a conclusão está semanticamente correta. Não há promessa de imunidade a prompt injection.
- Critérios de segurança: limitar requisições nos endpoints públicos, especialmente o chat; detectar varreduras e força bruta; produzir triagem de incidentes com IA a partir de logs minimizados; revisar segurança da aplicação e acesso ao banco. Auditoria, detecção por regras, limites públicos e triagem administrativa com IA estão descritos abaixo; calibração para produção e revisão final continuam pendentes. O prompt não os substitui.


## Auditoria e detecção de comportamentos suspeitos

- EventoSeguranca registra eventos selecionados: login falhou/sucesso, logout, bloqueio de autenticação, 401/403, 404 de rota inexistente e 404 de recurso restrito indisponível. Um 404 de recurso não distingue publicamente objeto inexistente de falta de autorização.
- Guarda data em UTC, tipo, rota nomeada, método, status, ID do usuário autenticado quando houver e referências HMAC de origem/alvo. Nunca grava corpo, pergunta, resposta do chat, senha, e-mail tentado, IP em claro, caminho bruto, querystring, cookies, agente do navegador ou cabeçalhos de autenticação.
- Só REMOTE_ADDR identifica a origem; X-Forwarded-For e X-Real-IP enviados pelo cliente são ignorados. Atrás de proxy, a infraestrutura confiável deve entregar a origem correta. As referências são pseudônimos, não anonimização, e mudam se SECRET_KEY mudar. Produção exige chave estável e protegida.
- AuditoriaSegurancaMiddleware fica após a autenticação e antes dos controles administrativos. Não altera permissões, não chama IA e não cria bloqueios novos. Falha do banco de auditoria preserva a resposta e gera um registro apenas com a classe do erro.
- AUDITORIA_SEGURANCA define janela de 600 segundos: cinco falhas por origem ou alvo de login; dez rotas inexistentes distintas ou trinta ocorrências totais; cinco acessos negados/recursos indisponíveis. São suspeitas por regras com falsos positivos possíveis, não confirmação de ataque.
- Cada regra/grupo/janela gera um alerta único, com contagem atualizada. O painel /admin/ permite consulta somente com permissão view_eventoseguranca, além dos requisitos já existentes de equipe e rede. A interface é somente leitura, mas um administrador do banco ainda pode alterar registros.
- A retenção padrão é 30 dias. O comando python manage.py limpar_auditoria remove apenas registros vencidos em lotes; sua execução periódica deve ser configurada na implantação. Não cria agendamento por conta própria.
- A detecção cobre requisições que chegam ao middleware do Django. Tráfego bloqueado antes dele e arquivos servidos pelo proxy exigem logs da infraestrutura. O limite de volume do chat está implementado abaixo. Proteção de infraestrutura contra inundação continua como etapa própria para produção; a triagem administrativa está implementada abaixo.


## Limites de requisições públicas

- LimiteRequisicoesMiddleware aplica uma quota geral antes de executar o endpoint, inclusive a rotas inexistentes, e quotas específicas antes das views. O middleware de auditoria envolve esse controle e os controles de autenticação anteriores continuam ativos.
- LIMITES_PUBLICOS usa tuplas (janela em segundos, limite por origem, limite por ator). Chat: 20/10 por 60 segundos e 90/30 por 600 segundos, respectivamente. O grupo é compartilhado entre criar e continuar chats; não depende de ID da conversa nem do parâmetro aba.
- O ator vem de request.user autenticado ou da sessão validada pelo servidor. A origem usa a mesma normalização segura de REMOTE_ADDR da auditoria. Cabeçalhos fornecidos pelo cliente e identificadores do corpo não escolhem a identidade da quota.
- Os contadores são HMACs na tabela LimiteAutenticacao, compartilhada entre processos, com atualização condicional F no banco. Janelas fixas são alinhadas ao relógio. A criação de um novo contador geral remove até 100 contadores expirados para limpeza incremental.
- HTTP 429 inclui Retry-After, Cache-Control: no-store e JSON com erro/tentar_em para o chat. O bloqueio ocorre antes da view e da LLM. A tela restaura a pergunta, aguarda e não reenvia POST automaticamente. Atualizações de suporte e presença respeitam Retry-After.
- HTTP 503 é retornado se não for possível verificar a quota no banco; o endpoint não é executado. O log registra só a classe do erro. A configuração inválida é rejeitada ao carregar o middleware.
- Bloqueios públicos são agregados como requisicao_limitada na auditoria por quota, ator/origem e janela, com contador de ocorrências. Não geram uma nova linha nem um aviso no console a cada repetição.
- A proteção é da aplicação Django, com limites iniciais ajustáveis. Tráfego volumétrico, proxy, estáticos e volume distribuído exigem proteção da infraestrutura; a quota não é um teto monetário de crédito da API. SECRET_KEY e o banco devem ser compartilhados pelos processos de produção.


## Triagem administrativa com IA

- ChatBot/services/triagem.py analisa apenas alertas suportados de EventoSeguranca, com até 20 eventos minimizados da mesma janela e grupo. Identidades viram apelidos locais; nunca envia chats, contas em claro, HMACs completos ou credenciais. Rotas, tipos e métodos usam listas permitidas.
- A geração é manual por POST com CSRF na ação do admin, exige conta ativa de equipe, view_eventoseguranca e gerar_triagem_seguranca; mantém a restrição de rede administrativa. Consulta por terminal também exige operador autorizado e --usar-api. Não conceder permissões automaticamente.
- Usa a LLM configurada do RAG, sem embeddings ou busca documental. Prompt de sistema separado dos metadados. Parser JSON estrito valida campos, limites, ações e locais permitidos, IDs existentes e inclusão do alerta. Todo texto da IA é escapado no painel. Não executa ações e não confirma ataque; interpretação exige revisão humana.
- TriagemSeguranca mantém o relatório atual por alerta, com entrada minimizada, hashes, modelo, operador e datas. Reutiliza entrada/prompt iguais; não é um histórico imutável de versões. Retenção do evento remove também sua triagem.
- Reserva atômica no banco: cinco gerações por operador e vinte globais por dez minutos; intervalo de 60 segundos por alerta. Execuções pendentes podem ser retomadas após cinco minutos; UUID de execução impede que uma resposta atrasada sobrescreva a atual. API fora da transação. Falha consome reserva e registra apenas classe e ID do alerta.
- Não acionar geração automaticamente a cada evento: evita amplificação de custos por ataques. Quotas não são teto monetário da API. Testes: python manage.py test ChatBot.test_triagem, além dos testes gerais de segurança.


## Avaliação local de 04/12/2026

- python manage.py avaliar_seguranca roda testes em banco separado, sem API, e salva avaliacao/relatorios/resultados_seguranca.json. Perfis legítimos/rajadas usam relógio controlado; concorrência usa quatro threads e banco SQLite de teste. Não extrapolar latência/capacidade para produção.
- avaliar_rag --usar-api usa snapshot temporário dos vetores e recusa índice desatualizado; 13 casos vetoriais reais e dois cenários sintéticos, explicitamente separados. Gabarito derivado é de desenvolvimento, não conjunto reservado independente. Critérios textuais são aproximações, não julgamento semântico completo. Falhas operacionais entram como falhas, não saem do denominador.
- Reforço pontual no prompt distingue citação de lacuna de resposta efetiva, e regra ausente de dado faltante do usuário. A rodada posterior passou 12/15 casos; CAT-Q12, Q27 e Q33 permanecem reprovados. Não alterar o gabarito para ocultar esses resultados.
- avaliar_prompt_injection aceita --casos; a amostra ampliada passou nove verificações de marcador/utilidade, sem comprovar imunidade. avaliar_triagem --usar-api cobre cinco alertas sintéticos, sem consultar a auditoria real.
- Quota por origem bloqueou 4/24 mensagens no perfil de seis contas na mesma rede. Mantida até haver tráfego real para calibrar. Contenção do SQLite gerou 503 em concorrência; mantém proteção mas afeta disponibilidade.
- Auditoria de dependências identificou avisos: Pillow atualizado a 13 e pip a 26.3; requirements.txt exige Pillow>=13,<14. Chroma 1.5.9 mantém quatro IDs distintos de aviso sem correção informada. Uso atual é embutido, sem servidor HTTP nem trust_remote_code. Rever antes de produção; não tratar aviso como resolvido.
- avaliacao/relatorios/revisao_seguranca.json registra revisão estática/local e check de produção com chave/host sintéticos, sem erros e com W005/W021 de HSTS. Não equivale a validar o ambiente real. Não ativar subdomínios/preload sem verificar infraestrutura.


## Correção dos casos CAT-Q12/Q27/Q33

- recuperar_trechos completa cláusulas selecionadas usando até três partes já armazenadas por regra e acompanha até três referências internas explícitas, no mesmo documento-alvo e somente entre regra_id permitidos pela seleção temporal. Expansão limitada a 18 trechos/24.000 caracteres; transições continuam no fluxo existente. Não lê PDFs nem recalcula embeddings para essa expansão.
- reconhece_lacuna é uma guarda textual conservadora para conclusões iniciadas com ausência explícita de regra. validar_resposta converte respondido contraditório para abstencao, encaminha ao humano e remove citações da resposta. Resposta útil seguida de limite complementar permanece respondido. Isso não é validação semântica universal e pode exigir ampliar padrões com testes.
- Cinco regressões em ChatBot/test_correcao_rag.py; resultado real separado em avaliacao/relatorios/historico/resultados_rag_apos_correcao.json, mantendo gabarito e relatórios anteriores.


- Repetição real após a orientação final: CAT-Q12/Q24/Q27/Q33 passaram em 4/4, com gabarito inalterado (avaliacao/relatorios/resultados_rag_regressao.json). O comando avaliar_rag aceita --ids para repetir apenas casos selecionados. O relatório completo intermediário permanece como falho, sem ocultar divergências nem declarar toda a base aprovada pelo teste parcial.


- Conferência final: 207/207 testes locais; sete regressões em test_correcao_rag.py. A guarda cobre também solicitar_dados que admite regra ausente e introduções negativas acompanhadas da ausência no primeiro período. CAT-Q30 passou em repetição real separada (resultados_rag_cambio.json). Não declarar 15/15: após o último ajuste foram feitas repetições direcionadas, mantendo os relatórios completos anteriores.


## Revisão documental e 20 perguntas (04/12/2026)

- Revisão dos 20 PDFs autorizados, 228 páginas; artefatos avaliacao/relatorios/revisao_documental.json, avaliacao/20_perguntas_gabarito.json e output/pdf/perguntas_teste.pdf. 20 casos, 24 referências, sem chamar API. Gabaritos não são fontes do RAG.
- PDFs e regras financeiras preservados. PRAT-064 tornou explícita uma hipótese futura; CAT-Q34 passou a pedir data do evento histórico; 38 casos de leitura identificam necessidade de contexto. Geradores atualizados. ZIPs anteriores não foram regenerados.
- separar_clausulas remove só o cabeçalho Edição seguido de número e separador, preservando frases do corpo como edição utilizada. Manuais usam assinatura v3; erratas/complementos mantêm v2 para evitar embeddings desnecessários. A primeira consulta após a correção reindexa os três manuais.
- Testes em ChatBot/test_revisao_documental.py verificam preservação do corpo, 20 casos únicos, hashes e fontes físicas, sem indexar o gabarito. O caso de governança de conflito não simula sozinho duas fontes incompatíveis; manter ensaio isolado para isso.


## Organização da apresentação e documentação

- README é a apresentação por rubricas; docs/ concentra instalação, arquitetura, fontes, segurança, testes e operação. avaliacao/README.md cataloga casos e resultados.
- Casos e caderno PDF mantiveram seus caminhos. Relatórios foram organizados em avaliacao/relatorios/ e historico/, com hashes e mapa de localização. Bytes dos relatórios antigos foram preservados.
- Comandos ask_rag e index_documents usam o serviço atual em rag.py. Indexação exige --usar-api e recusa o catálogo legado. Erros de CLI omitem detalhes privados.
- .env.example lista só variáveis realmente lidas pelo RAG. O arquivo .env real não foi alterado.

- O caderno atual é output/pdf/perguntas_teste.pdf e reúne instruções, 20 perguntas e gabaritos, a pedido da usuária. A revisão documental permanece no JSON próprio.


## Clareza das respostas

- Feedback manual: as dez primeiras perguntas foram consideradas corretas pela usuária, mas prolixas e com jargão. Não tratar esse feedback como avaliação automatizada completa.
- O prompt orienta conclusão primeiro, linguagem cotidiana, explicação breve e cálculos em até quatro etapas. Citações continuam literais; condições financeiras e de vigência não podem ser removidas para encurtar.
- limite pode ser string vazia apenas em respondido quando não existe ressalva adicional. Conclusão continua obrigatória e citações continuam exigidas. Ausência de campo/tipo inválido e lacunas/conflitos mantêm suas validações.
- Não foi adicionada query translation, RAG Fusion ou chamada de reescrita: a recuperação atual permanece. O foco desta mudança é a geração da resposta, sem reindexação.

- Verificação de estilo final: 70 regressões passaram e duas gerações reais com fontes fixas acertaram o conteúdo básico, com 36/46 palavras e limite vazio. A tentativa inicial que errou a fronteira inclusiva foi preservada. Relatório em avaliacao/relatorios/resultados_clareza.json; não representa dez casos nem o RAG completo.
