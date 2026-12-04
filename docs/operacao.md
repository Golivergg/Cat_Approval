# Operação e implantação

[Projeto](../README.md) · [Instalação](instalacao.md) · [Segurança](seguranca.md)

## Atendimento e administração

O link de suporte não envia notificação automática. O atendimento é criado quando o usuário envia a primeira mensagem nesse fluxo.

Conversas e MensagemConversas ficam separados do bot. Contas comuns acessam somente os próprios atendimentos. A permissão **ChatBot.atender_suporte** libera a caixa do atendente sem exigir painel Django. O histórico do suporte não entra no RAG.

O painel exige conta ativa de equipe, rede autorizada e permissões do modelo. Desenvolvimento aceita loopback por padrão; produção começa com a rede administrativa fechada.

DJANGO_ADMIN_ALLOWED_NETWORKS recebe IPs/redes CIDR separados por vírgula. Usa REMOTE_ADDR. Não autorize o endereço de um proxy público que encaminhe /admin/ para qualquer pessoa; restrinja antes na infraestrutura.

## Auditoria e triagem

Em /admin/, abra **ChatBot → eventos de segurança**. A leitura exige **ChatBot.view_eventoseguranca**.

Para gerar análise, exige também **ChatBot.gerar_triagem_seguranca**:

1. Filtre os alertas e selecione um.
2. Execute “Gerar triagem com IA para um alerta (usa a API)”.
3. Abra o evento e revise resumo, evidências, investigação, ação e limitações.

Pelo terminal:

~~~powershell
python manage.py triar_alerta ID_DO_ALERTA --usuario ID_DO_OPERADOR --usar-api
~~~

Use IDs reais e operador autorizado. Pode consumir créditos; cache e quotas são conferidos. A LLM não gera análise automaticamente a cada detecção e não executa a ação sugerida.

TriagemSeguranca guarda o relatório atual, amostra minimizada, modelo, operador, datas e hashes. Não mantém um arquivo imutável de todas as versões.

## Retenção

~~~powershell
python manage.py limpar_auditoria
~~~

Retenção padrão: 30 dias. Remover o evento remove sua triagem. A execução periódica precisa ser configurada na implantação; não há agendamento criado automaticamente.

Logs de infraestrutura e backups exigem políticas próprias. Evite publicar dados reais em evidências de testes.

## Preparação de produção

A preparação local está registrada em [um único resultado](../avaliacao/relatorios/producao/resultado.json). Os testes de configuração não conectam a PostgreSQL/MySQL real nem certificam a hospedagem.

| Item | Preparado no código | Falta no destino |
| --- | --- | --- |
| Ambiente | .env carregado antes das configurações, sem substituir variáveis já definidas | Chave exclusiva, domínio e HTTPS reais |
| Banco | SQLite local; PostgreSQL/MySQL opcionais por ambiente | Instalar driver, criar banco e migrar dados |
| Quotas | Separação IP/conta, configuração por ambiente e falha segura | Calibrar para tráfego real e confirmar REMOTE_ADDR |
| Chroma | Embutido, privado; nenhuma API HTTP de vetores exposta | Disco local persistente, processo único e backups |
| Implantação | check --deploy aponta SQLite/Chroma e impede estáticos sobre dados privados | Resolver cada aviso conforme o destino |
| Dependências | Auditoria repetida e avisos preservados | Reavaliar os avisos antes de publicar |

### Configuração

Preencha o .env privado ou injete as mesmas variáveis no servidor. O exemplo completo está em [.env.example](../.env.example). Não copie a .venv do Windows para Linux: crie outra no servidor.

~~~dotenv
DJANGO_ENV=production
DJANGO_SECRET_KEY=CHAVE_ALEATORIA_EXCLUSIVA_COM_PELO_MENOS_50_CARACTERES
DJANGO_ALLOWED_HOSTS=seu-dominio.example
DJANGO_DB_ENGINE=postgresql
DJANGO_DB_NAME=cat_approval
DJANGO_DB_USER=usuario_do_banco
DJANGO_DB_PASSWORD=SENHA_PRIVADA
DJANGO_DB_HOST=host_do_banco
DJANGO_DB_PORT=5432
DJANGO_DB_SSLMODE=require
DJANGO_TRUST_PROXY_HTTPS=0
~~~

São placeholders, não credenciais funcionais. PostgreSQL usa SSL por padrão; use verify-full e DJANGO_DB_SSL_CA com a CA do provedor para validar o certificado. MySQL aceita DJANGO_DB_SSL_CA; configure TLS conforme o provedor e não trafegue credenciais em rede pública sem proteção. Instale o driver correspondente: psycopg[binary] para PostgreSQL ou mysqlclient para MySQL. A escolha do backend não migra dados automaticamente.

SQLite permanece disponível para desenvolvimento/demonstração pequena com disco local. O timeout de 20 segundos e IMMEDIATE não resolvem capacidade; os testes ainda observam contenção. Não usar arquivo SQLite em filesystem de rede. [Orientação do Django](https://docs.djangoproject.com/en/6.1/ref/databases/).

Ative DJANGO_TRUST_PROXY_HTTPS=1 somente se o proxy confiável substituir X-Forwarded-Proto e impedir acesso direto ao backend. O código não passa a confiar em X-Forwarded-For para IP ou administração. DJANGO_CSRF_TRUSTED_ORIGINS é opcional, com origens HTTPS exatas. A mesma origem do site funciona sem ampliar essa lista.

O painel administrativo começa fechado em produção. DJANGO_ADMIN_ALLOWED_NETWORKS deve listar rede privada/VPN autorizada; não autorize um proxy público que encaminha qualquer visitante ao painel.

### Execução e persistência

**Um único processo que utilize o Chroma local**, com threads se necessário. O bloqueio de arquivo existente não torna seguro compartilhar o índice entre processos. Não execute indexação/avaliação pelo terminal enquanto o servidor mantém esse índice aberto: pare os workers antes e reinicie depois. [Restrições do Chroma](https://cookbook.chromadb.dev/core/system_constraints/).

Em uma VM Linux, um ponto de partida é Gunicorn instalado no ambiente:

~~~bash
gunicorn compliance.wsgi:application --workers 1 --threads 4 --timeout 300 --bind 127.0.0.1:8000
~~~

Esse comando exige proxy HTTPS/servidor de estáticos e ajuste de recursos/timeouts no destino; não configura infraestrutura sozinho. O timeout do worker não é um limite rígido por requisição com threads. Evite preload, múltiplas réplicas e recargas com processos sobrepostos acessando o mesmo índice. [Configuração do Gunicorn](https://gunicorn.org/reference/settings/).

data/chroma precisa de disco local persistente privado. Banco, .env, documentos, uploads privados e backups ficam fora da área pública. Sirva somente staticfiles como estáticos; não publique a raiz do projeto. Para múltiplos processos/réplicas, planejar serviço vetorial adequado e revisar os avisos de segurança antes dessa mudança.

Os avisos atuais do Chroma continuam abertos: a auditoria retornou cinco entradas, correspondentes a quatro IDs distintos, sem versão corrigida informada. Referem-se a endpoints HTTP/autorização do servidor Chroma; esta aplicação usa cliente embutido, fontes autorizadas e embeddings externos. Não expor HTTP Chroma reduz a superfície desses avisos, mas não corrige o pacote nem garante ausência de risco. [Auditoria e análise](../avaliacao/relatorios/producao/resultado.json).

### Limites em rede compartilhada

Padrão do chat: 60 requisições/IP e 10/conta por minuto; janela longa 180/IP e 30/conta em dez minutos. Ajuste somente os grupos necessários, sem editar o código:

~~~dotenv
DJANGO_LIMITES_PUBLICOS={"chat":[60,80,10]}
~~~

JSON inválido, grupos desconhecidos, zeros e booleanos são rejeitados. O aumento do teto compartilhado não remove a quota por conta. No perfil sintético de seis contas e 24 mensagens, 24 foram aceitas; uma conta em rajada teve 10 aceitas e 90 bloqueadas. Isso não mede tráfego real, distribuição de ataques, latência da LLM nem orçamento da API.

### Comandos antes de publicar

Execute no ambiente virtual do servidor, com DJANGO_ENV=production e o banco escolhido:

~~~bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
~~~

Os avisos não foram silenciados. HSTS de subdomínios/preload só deve ser ativado após conferir HTTPS em todos os domínios envolvidos. A checagem sintética local não valida HTTPS/proxy real.

Antes de migrar dados ou atualizar o índice, mantenha backup privado e teste restauração. Pare o processo que usa o Chroma antes de copiar/restaurar seu diretório; coordene também a consistência do banco da aplicação. Não copie um banco aberto como se fosse backup consistente.

### Opções sem mensalidade

| Opção | Adequação ao projeto atual |
| --- | --- |
| PythonAnywhere gratuito | Plano consultado: 512 MiB e um worker. A instalação Windows local mede 549,4 MiB apenas em site-packages; Linux pode variar. Conferir espaço, SQLite e pacotes antes de escolher. OpenRouter aparece na allowlist consultada. |
| Render gratuito | Disco efêmero perde alterações ao reiniciar. Exige externalizar banco, índice e uploads para preservar dados; não é uma troca direta deste projeto. |
| Oracle Always Free | VM e disco podem acomodar a arquitetura; exige cartão para cadastro, disponibilidade de recursos e administração de Linux/HTTPS/backups. Usar somente recursos elegíveis e conferir cotas; instâncias ociosas podem ser retomadas. |

Fontes oficiais consultadas em 04/12/2026: [PythonAnywhere](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/), [allowlist](https://www.pythonanywhere.com/whitelist/), [Render](https://render.com/docs/free) e [Oracle](https://www.oracle.com/cloud/free/faq/). Hospedagem gratuita não torna gratuitas as chamadas ao OpenRouter. Não foi criada conta, contratado serviço ou publicado o sistema nesta preparação.

### PythonAnywhere — conta gratuita

**Estado atual: ZIP enviado e Python 3.13.1 confirmado; instalação interrompida por cota de disco.** O time poderá usar outra conta. Os caminhos abaixo são o exemplo da conta inicial e precisam acompanhar o usuário/domínio definitivo.

**Objetivo confirmado: demonstração para a banca, com poucos acessos.** Conta: jucvfontes, sem MySQL. Vamos usar SQLite para a demonstração, mantendo DEBUG desativado, HTTPS, permissões e quotas. Isso não valida SQLite/Chroma no filesystem da hospedagem para uso contínuo. Domínio/região ainda devem ser conferidos na aba Web.

O pacote local tmp/deploy/Cat_Approval_demo.zip contém código de execução, estáticos, traduções e os 20 PDFs oficiais com manifestos. Não contém .env, banco pessoal, vetores, .venv, histórico de chats ou relatórios. É pacote para executar a demonstração; o repositório completo continua sendo a entrega de código, testes e avaliações.

**Primeiro envio:** na aba Files, envie o ZIP para /home/jucvfontes. No console Bash, extraia para uma pasta Cat_Approval nova:

~~~bash
cd /home/jucvfontes
unzip Cat_Approval_demo.zip -d Cat_Approval
cd Cat_Approval
python3.13 --version
~~~

Se a pasta já existir com dados/configuração, preserve-os antes de substituir arquivos. Se Python 3.13 não estiver disponível, confira uma versão compatível com os requisitos e escolha a mesma no ambiente virtual e na aba Web.

**Conferir recursos antes de publicar:** o plano consultado tem 512 MiB; o ambiente Windows local tem 549,4 MiB de site-packages e pode diferir do Linux. Verifique espaço e instalação no servidor. Não copie a .venv do computador.

~~~bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --no-cache-dir -r requirements.txt
python -c "import sqlite3; print(sqlite3.sqlite_version)"
python -c "import chromadb; print(chromadb.__version__)"
du -sh .venv documentos
~~~

Se faltar espaço ou houver incompatibilidade do SQLite/Chroma, a conta atual não comporta a demonstração como está; não declarar instalação concluída. [Limites do plano](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/).

Crie o .env **somente no servidor**, copiando .env.example. Preencha chave OpenRouter e uma nova chave Django exclusiva, mantendo os modelos existentes. No console, esta instrução gera a chave Django para você colocar no arquivo privado:

~~~bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
~~~

Configuração específica da demonstração no .env:

~~~dotenv
DJANGO_ENV=production
DJANGO_SECRET_KEY=COLE_A_CHAVE_DJANGO_GERADA
DJANGO_ALLOWED_HOSTS=jucvfontes.pythonanywhere.com
DJANGO_DB_ENGINE=sqlite
DJANGO_SQLITE_PATH=/home/jucvfontes/Cat_Approval/db.sqlite3
DJANGO_TRUST_PROXY_HTTPS=0
~~~

Se a aba Web mostrar jucvfontes.eu.pythonanywhere.com, use esse domínio exato em ALLOWED_HOSTS. Não inclua https://. Campos DJANGO_DB_NAME/USER/PASSWORD/HOST não são usados pelo SQLite. O .env não deve ficar em nenhuma área pública.

Na aba **Web → Add a new web app**, escolha **Manual configuration** e a mesma versão do Python usada na .venv. Informe:

| Campo | Valor |
| --- | --- |
| Source code / Working directory | /home/jucvfontes/Cat_Approval |
| Virtualenv | /home/jucvfontes/Cat_Approval/.venv |
| Static files: URL | /static/ |
| Static files: Directory | /home/jucvfontes/Cat_Approval/staticfiles |

No **WSGI configuration file da aba Web** (/var/www/...), use:

~~~python
import os
import sys

project_folder = "/home/jucvfontes/Cat_Approval"
if project_folder not in sys.path:
    sys.path.insert(0, project_folder)
os.environ["DJANGO_ENV"] = "production"
from compliance.wsgi import application
~~~

O projeto já carrega o .env sem substituir variáveis injetadas. Não é necessário executar runserver ou Gunicorn no PythonAnywhere. Mapeie somente staticfiles; não publique a raiz, documentos, data, .env ou banco. [Roteiro oficial](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/).

**Com o app parado**, prepare o banco novo, os estáticos e o índice:

~~~bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py index_documents --usar-api
~~~

A indexação inicial lê os 20 PDFs e consome embeddings/CPU. Não incluímos o Chroma do Windows: contém caminhos locais e não deve ser tratado como índice Linux já validado. Não rode indexação/avaliação pelo terminal ao mesmo tempo que o worker usa o índice. Não são importados usuários/chats locais; crie contas fictícias próprias para a demonstração.

A checagem continua mostrando avisos de SQLite, Chroma embutido e HSTS condicional. A escolha de SQLite é restrita à demonstração; não desative as proteções para esconder avisos.

Confirme HTTPS no domínio e ative **Force HTTPS** na aba Web conforme a [documentação](https://help.pythonanywhere.com/pages/ForcingHTTPS/). DJANGO_TRUST_PROXY_HTTPS só deve mudar para 1 se a configuração documentada do proxy exigir e garantir esse cabeçalho confiável; não o use como tentativa aleatória de resolver erro.

Depois faça **Reload** e confira:

1. Home, login e uma pergunta com fonte.
2. Continuação no mesmo chat e pedido de dados.
3. Lacuna com encaminhamento ao suporte.
4. Isolamento entre duas contas fictícias.
5. Outro reload mantendo chats e índice; sem erros de lock, limite de disco ou reindexação inesperada.

Use poucos acessos durante a banca e acompanhe os erros. Mesmo uma demonstração depende desse teste no servidor. O painel administrativo permanece restrito e nenhuma API HTTP do Chroma deve ser iniciada. Se a conta gratuita não comportar instalação/persistência, será necessário rever hospedagem/recursos antes de disponibilizar o link.

### Fechamento no destino

Escolher hospedagem, verificar recursos e instalar drivers; criar/migrar banco; configurar HTTPS, estáticos, rede administrativa, logs minimizados, retenção e backups. Depois testar uma conversa com fonte, continuidade, suporte, acesso entre contas e reinício com dados preservados. A revisão de capacidade e dos avisos permanece necessária antes de liberar uso público.
