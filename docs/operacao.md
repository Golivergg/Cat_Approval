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

## Produção

| Configuração | Exigência |
| --- | --- |
| DJANGO_ENV | production |
| DJANGO_SECRET_KEY | Aleatória, exclusiva, estável, com pelo menos 50 caracteres |
| DJANGO_ALLOWED_HOSTS | Domínios exatos, separados por vírgula |
| DJANGO_ADMIN_ALLOWED_NETWORKS | Rede restrita, se o painel for necessário |
| HTTPS/proxy | Origem confiável e backend protegido |
| Estáticos | Somente STATIC_ROOT; sem .env, banco, documentos ou data/ |
| SMTP, se usado | Credenciais privadas e transporte seguro |

Variáveis Django devem existir **antes** de carregar compliance.settings. O .env do RAG é lido ao criar modelos e não basta para inicializar o Django de produção.

Se a hospedagem carregar o .env no WSGI, isso precisa ocorrer antes de get_wsgi_application:

~~~python
import os
import sys
from dotenv import load_dotenv

project_folder = "/home/SEU_USUARIO/Cat_Approval"
sys.path.insert(0, project_folder)
load_dotenv(os.path.join(project_folder, ".env"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "compliance.settings")

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
~~~

Adapte o caminho. Não há segredos nesse exemplo. Disponibilize a mesma configuração aos comandos do servidor.

~~~bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
~~~

Não ative HSTS em subdomínios/preload sem verificar HTTPS nos domínios envolvidos. O check sintético registrado localmente não valida a hospedagem real.

## Fechamento da implantação

- Avaliar banco e disponibilidade sob concorrência.
- Calibrar quotas com tráfego representativo, inclusive redes compartilhadas.
- Resolver ou mitigar formalmente os avisos das dependências.
- Confirmar espaço, persistência do índice e compatibilidade dos pacotes.
- Validar domínio, HTTPS, proxy, arquivos privados, rede administrativa e backups.
- Publicar código e materiais atuais, incluindo gabarito e resultados.

Teste uma consulta completa após publicar, além de suporte e permissões. Instalar as dependências não prova que toda a aplicação está funcional.
