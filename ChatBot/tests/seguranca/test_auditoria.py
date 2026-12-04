"""Detecção e auditoria sem API, dados sensíveis ou mudanças nas permissões."""
import io
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import OperationalError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from ChatBot.middleware import LIMITES
from ChatBot.models import Chat, EventoSeguranca, MensagemChatBot, Usuario
from ChatBot.services.auditoria import criar_alerta, origem_da_requisicao, referencia


CONFIG = {'JANELA_SEGUNDOS': 600, 'LIMITE_LOGIN': 3, 'LIMITE_ROTAS_DISTINTAS': 3, 'LIMITE_ROTAS_TOTAL': 6, 'LIMITE_ACESSOS_NEGADOS': 3, 'RETENCAO_DIAS': 30}


@override_settings(AUDITORIA_SEGURANCA=CONFIG)
class AuditoriaTests(TestCase):
    def setUp(self):
        self.agora = datetime(2026, 12, 4, 12, 1, tzinfo=UTC)
        self.relogio = patch('ChatBot.services.auditoria.timezone.now', return_value=self.agora).start()
        self.addCleanup(patch.stopall)
        self.usuario = get_user_model().objects.create_user(username='ana', email='ana@example.test')
        self.autenticar = patch('ChatBot.forms.authenticate', return_value=None).start()
        self.dados = {'email': self.usuario.email, 'senha': 'SENHA_FICTICIA_NAO_LOGAR'}

    def login_falho(self, ip='192.0.2.10'):
        return self.client.post(reverse('login'), self.dados, REMOTE_ADDR=ip)

    def test_falha_de_login_e_registrada_sem_senha_email_ou_ip_aberto(self):
        resposta = self.login_falho()
        self.assertEqual(resposta.status_code, 200)
        evento = EventoSeguranca.objects.get(tipo='login_falhou')
        self.assertEqual(evento.rota, 'login')
        self.assertEqual(evento.metodo, 'POST')
        self.assertEqual(len(evento.origem_ref), 64)
        self.assertEqual(evento.alvo_ref, referencia('alvo', self.usuario.email))
        self.assertIsNone(evento.usuario_id)
        registro = str(list(EventoSeguranca.objects.values()))
        for segredo in (self.dados['senha'], self.dados['email'], '192.0.2.10'):
            self.assertNotIn(segredo, registro)

    def test_repeticao_de_login_gera_alerta_por_origem_e_alvo_sem_bloqueio_novo(self):
        for _ in range(4):
            self.assertEqual(self.login_falho().status_code, 200)
        alertas = EventoSeguranca.objects.filter(tipo='suspeita_forca_bruta')
        self.assertEqual(alertas.count(), 2)
        self.assertEqual(set(alertas.values_list('escopo', flat=True)), {'origem', 'alvo'})
        self.assertTrue(all(evento.contagem == 4 for evento in alertas))

    def test_tentativas_distribuidas_no_mesmo_alvo_sao_correlacionadas(self):
        for ip in ('192.0.2.1', '192.0.2.2', '192.0.2.3'):
            self.login_falho(ip)
        alerta = EventoSeguranca.objects.get(alerta=True)
        self.assertEqual(alerta.escopo, 'alvo')
        self.assertEqual(alerta.contagem, 3)

    def test_cabecalhos_de_proxy_nao_mudam_identidade_da_origem(self):
        from django.test import RequestFactory
        factory = RequestFactory()
        primeiro = factory.get('/', REMOTE_ADDR='192.0.2.10', HTTP_X_FORWARDED_FOR='198.51.100.1')
        segundo = factory.get('/', REMOTE_ADDR='::ffff:192.0.2.10', HTTP_X_FORWARDED_FOR='198.51.100.2', HTTP_X_REAL_IP='198.51.100.3')
        self.assertEqual(origem_da_requisicao(primeiro), origem_da_requisicao(segundo))
        invalido = factory.get('/', REMOTE_ADDR='IP_INVALIDO_COM_SEGREDO')
        self.assertEqual(len(origem_da_requisicao(invalido)), 64)

    def test_varredura_usa_destinos_distintos_e_nao_guarda_url_ou_query(self):
        for n in range(3):
            self.assertEqual(self.client.get(f'/rota-nao-existe-{n}/SEGREDO_NO_CAMINHO?token=SEGREDO_QUERY', HTTP_USER_AGENT='SEGREDO_NO_AGENTE', HTTP_COOKIE='privado=SEGREDO_COOKIE').status_code, 404)
        alerta = EventoSeguranca.objects.get(tipo='suspeita_varredura')
        self.assertEqual(alerta.contagem, 3)
        self.assertEqual(alerta.destinos, 3)
        self.assertEqual(alerta.rota, 'nao_resolvida')
        texto = str(list(EventoSeguranca.objects.values()))
        for segredo in ('SEGREDO_NO_CAMINHO', 'SEGREDO_QUERY', 'SEGREDO_NO_AGENTE', 'SEGREDO_COOKIE'):
            self.assertNotIn(segredo, texto)

    def test_repetir_uma_rota_so_alerta_no_limiar_de_total(self):
        for _ in range(5):
            self.client.get('/nao-existe/')
        self.assertFalse(EventoSeguranca.objects.filter(alerta=True).exists())
        self.client.get('/nao-existe/')
        self.client.get('/nao-existe/')
        alerta = EventoSeguranca.objects.get(tipo='suspeita_varredura')
        self.assertEqual(alerta.contagem, 7)
        self.assertEqual(alerta.destinos, 1)

    def test_querystring_nao_finge_destinos_diferentes(self):
        for n in range(3):
            self.client.get(f'/nao-existe/?token={n}')
        self.assertFalse(EventoSeguranca.objects.filter(tipo='suspeita_varredura').exists())
        self.assertEqual(EventoSeguranca.objects.values('alvo_ref').distinct().count(), 1)

    def test_chat_alheio_e_id_inexistente_continuam_404_sem_chamar_rag(self):
        dona = Usuario.objects.create(nome='Dona')
        chat = Chat.objects.create(conta=dona)
        self.client.force_login(self.usuario)
        with patch('ChatBot.views.responder_pergunta') as rag:
            for pk in (chat.pk, chat.pk + 999, chat.pk):
                resposta = self.client.post(reverse('chat', args=[pk]), {'mensagem': 'SEGREDO_DE_CONVERSA'})
                self.assertEqual(resposta.status_code, 404)
        rag.assert_not_called()
        self.assertFalse(MensagemChatBot.objects.exists())
        self.assertEqual(EventoSeguranca.objects.filter(tipo='recurso_indisponivel', usuario=self.usuario).count(), 3)
        self.assertTrue(EventoSeguranca.objects.filter(tipo='suspeita_acessos_repetidos').exists())
        self.assertNotIn('SEGREDO_DE_CONVERSA', str(list(EventoSeguranca.objects.values())))

    def test_admin_negado_e_registrado_sem_revelar_o_painel(self):
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 404)
        evento = EventoSeguranca.objects.get(tipo='acesso_negado')
        self.assertEqual(evento.rota, 'admin')

    def test_csrf_negado_e_registrado_sem_body(self):
        cliente = Client(enforce_csrf_checks=True)
        self.assertEqual(cliente.post(reverse('login'), self.dados).status_code, 403)
        evento = EventoSeguranca.objects.get(tipo='acesso_negado')
        self.assertEqual(evento.status_http, 403)
        self.assertFalse(EventoSeguranca.objects.filter(tipo='login_falhou').exists())

    def test_bloqueio_existente_429_continua_ativo_e_e_auditado(self):
        with patch.dict(LIMITES, {'login': (1, 'email', 1)}):
            self.assertEqual(self.login_falho().status_code, 200)
            self.assertEqual(self.login_falho().status_code, 429)
        self.assertEqual(EventoSeguranca.objects.get(tipo='autenticacao_limitada').status_http, 429)

    def test_login_bem_sucedido_e_logout_guardam_apenas_id_do_usuario(self):
        self.autenticar.return_value = self.usuario
        resposta = self.client.post(reverse('login'), self.dados)
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(EventoSeguranca.objects.get(tipo='login_sucesso').usuario_id, self.usuario.pk)
        self.assertEqual(self.client.post(reverse('logout')).status_code, 302)
        self.assertEqual(EventoSeguranca.objects.get(tipo='logout').usuario_id, self.usuario.pk)

    def test_uma_janela_nova_nao_herda_tentativas_da_anterior(self):
        for _ in range(2):
            self.login_falho()
        self.relogio.return_value = self.agora + timedelta(minutes=10)
        self.login_falho()
        self.assertFalse(EventoSeguranca.objects.filter(alerta=True).exists())

    def test_falha_do_banco_de_auditoria_nao_expoe_erro_nem_altera_resposta(self):
        with patch('ChatBot.middleware.registrar_resposta', side_effect=OperationalError('SEGREDO_DO_BANCO')), self.assertLogs('ChatBot.middleware', level='ERROR') as logs:
            resposta = self.client.get(reverse('index'))
        self.assertEqual(resposta.status_code, 200)
        self.assertIn('OperationalError', str(logs.output))
        self.assertNotIn('SEGREDO_DO_BANCO', str(logs.output))

    def test_alerta_nao_regride_contagem_em_atualizacoes(self):
        self.login_falho()
        evento = EventoSeguranca.objects.get(tipo='login_falhou')
        inicio = self.agora.replace(minute=0)
        criar_alerta(evento, 'suspeita_forca_bruta', 'origem', evento.origem_ref, inicio, 10, 5)
        criar_alerta(evento, 'suspeita_forca_bruta', 'origem', evento.origem_ref, inicio, 4, 2)
        alerta = EventoSeguranca.objects.get(alerta=True)
        self.assertEqual((alerta.contagem, alerta.destinos), (10, 5))

    def test_retencao_remove_somente_eventos_antigos(self):
        self.login_falho()
        recente = EventoSeguranca.objects.get()
        antigo = EventoSeguranca.objects.create(tipo='login_falhou', rota='login', metodo='POST', status_http=200, origem_ref='a' * 64, criado_em=self.agora - timedelta(days=31))
        call_command('limpar_auditoria', stdout=io.StringIO())
        self.assertFalse(EventoSeguranca.objects.filter(pk=antigo.pk).exists())
        self.assertTrue(EventoSeguranca.objects.filter(pk=recente.pk).exists())

    def test_painel_de_auditoria_e_restrito_e_somente_leitura(self):
        self.login_falho()
        evento = EventoSeguranca.objects.get()
        staff = get_user_model().objects.create_user(username='staff', is_staff=True)
        self.client.force_login(staff)
        url = reverse('admin:ChatBot_eventoseguranca_changelist')
        self.assertEqual(self.client.get(url).status_code, 403)
        staff.is_superuser = True
        staff.save(update_fields=['is_superuser'])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:ChatBot_eventoseguranca_add')).status_code, 403)
        self.assertEqual(self.client.post(reverse('admin:ChatBot_eventoseguranca_delete', args=[evento.pk]), {'post': 'yes'}).status_code, 403)
        self.assertTrue(EventoSeguranca.objects.filter(pk=evento.pk).exists())

    def test_respostas_comuns_nao_geram_log_do_conteudo(self):
        self.assertEqual(self.client.get(reverse('index')).status_code, 200)
        self.assertFalse(EventoSeguranca.objects.exists())
