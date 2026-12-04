# Contexto de desenvolvimento do Cat Approval

O Cat Approval é um projeto Django com contas, chats e visitantes temporários. O chat web consulta o RAG no servidor e salva a resposta com suas fontes. O mesmo RAG pode ser executado no terminal com documentos fictícios. Pagamentos, cupons, planos e login com Google ainda não fazem parte do fluxo web.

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
- Um bloqueio de arquivo serializa atualização e leitura do índice entre requisições. O botão evita reenvios acidentais na tela; controle de volume global de consultas ainda precisa ser definido para produção.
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
- Visitantes usam a mesma conta temporária ao navegar entre o bot e o suporte. O histórico de suporte é removido com essa conta ou transferido para a conta autenticada ao entrar ou se cadastrar enquanto a sessão de visitante está válida.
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
