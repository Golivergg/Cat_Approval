from datetime import UTC, datetime, timedelta
from ipaddress import ip_network
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from ChatBot.middleware import LIMITES
from ChatBot.models import Chat, MensagemChatBot, Usuario
from ChatBot.views import LIMITE_MENSAGEM


class SegurancaTest(TestCase):
    def setUp(self):
        simulacao = patch("ChatBot.views.responder_pergunta", return_value={"status": "abstencao", "conclusao": "Resposta de teste.", "limite": "", "citacoes": [], "encaminhar_humano": True})
        self.rag = simulacao.start()
        self.addCleanup(simulacao.stop)

    def test_cadastro_publico_cria_conta_sem_privilegios(self):
        senha = 'Cadastro-teste-51!'
        resposta = self.client.post(reverse('registro'), {
            'nome': 'Usuário de teste',
            'email': 'cadastro@example.test',
            'password1': senha,
            'password2': senha,
            'is_staff': True,
            'is_superuser': True,
        })
        self.assertRedirects(resposta, reverse('index'))

        usuario = get_user_model().objects.get(email='cadastro@example.test')
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)
        self.assertTrue(usuario.check_password(senha))
        self.assertNotEqual(usuario.password, senha)
        self.assertEqual(Usuario.objects.get(usuario_django=usuario).senha, '')
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 404)

    def test_painel_exige_login_e_permissao_de_equipe(self):
        url = reverse('admin:index')
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(reverse('admin:login')).status_code, 404)
        equipe = get_user_model().objects.create_user(
            username='equipe', email='equipe@example.test', password='Equipe-teste!52', is_staff=True,
        )
        resposta = self.client.post(reverse('login'), {'email': equipe.email, 'senha': 'Equipe-teste!52'})
        self.assertRedirects(resposta, reverse('index'))
        self.assertEqual(self.client.get(url).status_code, 200)

    @override_settings(ADMIN_ALLOWED_NETWORKS=(ip_network('192.0.2.0/24'), ip_network('2001:db8::/64')))
    def test_painel_valida_origem_em_todos_os_caminhos(self):
        equipe = get_user_model().objects.create_user(username='equipe', is_staff=True)
        self.client.force_login(equipe)
        for caminho in (reverse('admin:index').rstrip('/'), reverse('admin:index'), reverse('admin:login')):
            with self.subTest(caminho=caminho):
                resposta = self.client.get(
                    caminho, REMOTE_ADDR='198.51.100.8',
                    HTTP_X_FORWARDED_FOR='192.0.2.10', HTTP_X_REAL_IP='192.0.2.10',
                )
                self.assertEqual(resposta.status_code, 404)
                self.assertEqual(resposta.headers['Cache-Control'], 'no-store')
        for ip in ('192.0.2.10', '::ffff:192.0.2.10', '2001:db8::10'):
            self.assertEqual(self.client.get(reverse('admin:index'), REMOTE_ADDR=ip).status_code, 200)
        self.assertEqual(self.client.get(reverse('index'), REMOTE_ADDR='198.51.100.8').status_code, 200)

    @override_settings(ADMIN_ALLOWED_NETWORKS=())
    def test_painel_fica_fechado_sem_rede_configurada(self):
        equipe = get_user_model().objects.create_user(username='equipe', is_staff=True)
        self.client.force_login(equipe)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 404)

    def test_chat_e_mensagens_so_sao_acessiveis_pela_conta_dona(self):
        dona = get_user_model().objects.create_user(username='dona')
        outra = get_user_model().objects.create_user(username='outra')
        conta = Usuario.objects.create(usuario_django=dona, nome='Dona')
        chat = Chat.objects.create(conta=conta)
        MensagemChatBot.objects.create(
            conta=conta, chat=chat, conteudo='Mensagem privada', eh_do_bot=False,
        )
        url = reverse('chat', args=[chat.pk])

        self.client.force_login(outra)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {'mensagem': 'Outra mensagem'}).status_code, 404)
        self.assertEqual(chat.mensagemchatbot_set.count(), 1)

        self.client.force_login(dona)
        self.assertContains(self.client.get(url), 'Mensagem privada')

    def test_mensagens_tem_csrf_limite_de_tamanho_e_escape(self):
        usuario = get_user_model().objects.create_user(username='autor')
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(usuario)
        inicio = reverse('index')
        cliente.get(inicio)
        self.assertEqual(cliente.post(inicio, {'mensagem': 'Teste'}).status_code, 403)

        csrf = {'HTTP_X_CSRFTOKEN': cliente.cookies['csrftoken'].value}
        resposta = cliente.post(inicio, {'mensagem': 'a' * (LIMITE_MENSAGEM + 1)}, **csrf)
        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(Chat.objects.exists())

        resposta = cliente.post(inicio, {'mensagem': '<b>Mensagem</b>'}, follow=True, **csrf)
        self.assertContains(resposta, '&lt;b&gt;Mensagem&lt;/b&gt;')
        self.assertNotContains(resposta, '<b>Mensagem</b>')

    def test_limita_tentativas_de_login_por_conta_e_por_ip(self):
        agora = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
        rota = reverse('login')
        dados = {'email': 'conta@example.test', 'senha': 'Senha de teste'}
        with patch.dict(LIMITES, {'login': (2, 'email', 1)}), patch(
            'ChatBot.middleware.timezone.now', return_value=agora,
        ) as relogio:
            self.assertEqual(self.client.post(rota, dados).status_code, 200)
            bloqueada = self.client.post(rota, dados, REMOTE_ADDR='192.0.2.10')
            self.assertEqual(bloqueada.status_code, 429)
            self.assertEqual(bloqueada.headers['Retry-After'], '600')
            self.assertEqual(self.client.post(rota, {'email': 'segunda@example.test'}).status_code, 200)
            self.assertEqual(self.client.post(rota, {'email': 'terceira@example.test'}).status_code, 429)

            relogio.return_value += timedelta(minutes=10)
            self.assertEqual(self.client.post(rota, dados).status_code, 200)

    def test_limita_registro_e_login_administrativo(self):
        agora = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
        with patch.dict(LIMITES, {
            'registro': (1, None, None),
            'admin:login': (1, 'username', 1),
        }), patch('ChatBot.middleware.timezone.now', return_value=agora):
            registro = reverse('registro')
            self.assertEqual(self.client.post(registro).status_code, 200)
            self.assertEqual(self.client.post(registro).status_code, 429)

            equipe = get_user_model().objects.create_user(username='equipe', is_staff=True)
            self.client.force_login(equipe)
            admin_login = reverse('admin:login')
            self.assertEqual(self.client.post(admin_login).status_code, 200)
            self.assertEqual(self.client.post(admin_login).status_code, 429)
