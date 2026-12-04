"""Limites públicos com contadores compartilhados, sem API paga."""
from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from ChatBot.middleware import LIMITES, LimiteRequisicoesMiddleware, _registrar_tentativa
from ChatBot.models import Chat, EventoSeguranca, LimiteAutenticacao, Usuario


BASE = {nome: (60, 1000, 1000) for nome in settings.LIMITES_PUBLICOS}


@override_settings(LIMITES_PUBLICOS=BASE)
class LimitesRequisicoesTests(TestCase):
    def setUp(self):
        self.agora = datetime(2026, 12, 4, 12, 0, 20, tzinfo=UTC)
        self.relogio = patch('ChatBot.middleware.timezone.now', return_value=self.agora).start()
        self.addCleanup(patch.stopall)
        self.usuario = get_user_model().objects.create_user(username='ana')
        self.client.force_login(self.usuario)
        self.rag = patch('ChatBot.views.responder_pergunta', return_value={'status': 'respondido', 'conclusao': 'Resposta de teste.', 'limite': '', 'citacoes': [], 'encaminhar_humano': False}).start()

    def enviar(self, cliente=None, url=None, **extras):
        return (cliente or self.client).post(url or reverse('index'), {'mensagem': 'Pergunta de teste'}, HTTP_ACCEPT='application/json', **extras)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 2)})
    def test_chat_bloqueia_antes_da_llm_e_nao_salva_mensagem_recusada(self):
        self.assertEqual(self.enviar().status_code, 200)
        chat = Chat.objects.get()
        self.assertEqual(self.enviar(url=reverse('chat', args=[chat.pk])).status_code, 200)
        bloqueada = self.enviar()
        self.assertEqual(bloqueada.status_code, 429)
        self.assertEqual(bloqueada.json()['tentar_em'], 40)
        self.assertEqual(bloqueada.headers['Retry-After'], '40')
        self.assertEqual(bloqueada.headers['Cache-Control'], 'no-store')
        self.assertEqual(self.rag.call_count, 2)
        self.assertEqual(Chat.objects.count(), 1)
        self.assertEqual(chat.mensagemchatbot_set.count(), 4)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 2)})
    def test_conta_tem_limite_compartilhado_entre_ips_e_sessoes(self):
        outro_cliente = Client()
        outro_cliente.force_login(self.usuario)
        self.enviar(REMOTE_ADDR='192.0.2.1')
        self.enviar(outro_cliente, REMOTE_ADDR='192.0.2.2')
        self.assertEqual(self.enviar(REMOTE_ADDR='192.0.2.3').status_code, 429)
        self.assertEqual(self.rag.call_count, 2)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 2, 100)})
    def test_origem_tem_limite_compartilhado_entre_contas(self):
        self.enviar()
        outros = [get_user_model().objects.create_user(username=f'outra{n}') for n in range(2)]
        for n, usuario in enumerate(outros):
            cliente = Client()
            cliente.force_login(usuario)
            self.assertEqual(self.enviar(cliente).status_code, 200 if n == 0 else 429)
        self.assertEqual(self.rag.call_count, 2)
        evento = EventoSeguranca.objects.get(tipo='requisicao_limitada')
        self.assertEqual(evento.escopo, 'origem')
        self.assertIsNone(evento.usuario_id)
        self.assertEqual(evento.alvo_ref, '')

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 2, 100)})
    def test_cabecalhos_forjados_nao_reiniciam_quota_por_origem(self):
        self.enviar(HTTP_X_FORWARDED_FOR='192.0.2.1')
        self.enviar(HTTP_X_FORWARDED_FOR='192.0.2.2')
        self.assertEqual(self.enviar(HTTP_X_FORWARDED_FOR='192.0.2.3', HTTP_X_REAL_IP='192.0.2.4').status_code, 429)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 2)})
    def test_visitante_nao_contorna_quota_trocando_aba(self):
        cliente = Client()
        urls = [reverse('index', query={'aba': uuid4()}) for _ in range(2)]
        for url in urls:
            cliente.get(url)
            self.assertEqual(self.enviar(cliente, url).status_code, 200)
        self.assertEqual(self.enviar(cliente, urls[0]).status_code, 429)
        self.assertEqual(self.rag.call_count, 2)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat_continuo': (600, 100, 2)})
    def test_janela_maior_impede_rajadas_repetidas_a_cada_minuto(self):
        self.enviar()
        self.relogio.return_value += timedelta(minutes=1)
        self.enviar()
        self.relogio.return_value += timedelta(minutes=1)
        resposta = self.enviar()
        self.assertEqual(resposta.status_code, 429)
        self.assertEqual(int(resposta.headers['Retry-After']), 460)
        self.assertEqual(self.rag.call_count, 2)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 1)})
    def test_quota_se_renova_e_contadores_vencidos_sao_limpos(self):
        self.enviar()
        self.assertEqual(self.enviar().status_code, 429)
        self.relogio.return_value += timedelta(seconds=41)
        self.assertEqual(self.enviar().status_code, 200)
        self.assertFalse(LimiteAutenticacao.objects.filter(expira_em__lte=self.relogio.return_value).exists())

    @override_settings(LIMITES_PUBLICOS={**BASE, 'geral': (60, 2, 100)})
    def test_limite_geral_tambem_cobre_rotas_inexistentes(self):
        self.assertEqual(self.client.get('/inexistente-1/').status_code, 404)
        self.assertEqual(self.client.get('/inexistente-2/').status_code, 404)
        self.assertEqual(self.client.get('/inexistente-3/').status_code, 429)
        self.assertTrue(EventoSeguranca.objects.filter(tipo='requisicao_limitada', rota='nao_resolvida').exists())

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 1)})
    def test_bloqueios_repetidos_sao_agregados_na_auditoria_sem_conteudo(self):
        self.enviar()
        for _ in range(5):
            self.assertEqual(self.client.post(reverse('index'), {'mensagem': 'SEGREDO_MENSAGEM'}, HTTP_ACCEPT='application/json', HTTP_USER_AGENT='SEGREDO_AGENTE').status_code, 429)
        evento = EventoSeguranca.objects.get(tipo='requisicao_limitada')
        self.assertEqual(evento.contagem, 5)
        self.assertEqual(evento.usuario_id, self.usuario.pk)
        self.assertEqual(evento.escopo, 'ator')
        texto = str(list(EventoSeguranca.objects.values())) + str(list(LimiteAutenticacao.objects.values()))
        self.assertNotIn('SEGREDO', texto)
        self.assertNotIn('127.0.0.1', texto)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'suporte_envio': (60, 100, 1)})
    def test_envio_de_suporte_tambem_tem_limite(self):
        url = reverse('suporte')
        self.assertEqual(self.client.post(url, {'mensagem': 'Preciso de ajuda'}).status_code, 302)
        self.assertEqual(self.client.post(url, {'mensagem': 'Outra ajuda'}, HTTP_ACCEPT='application/json').status_code, 429)
        self.rag.assert_not_called()

    @override_settings(LIMITES_PUBLICOS={**BASE, 'suporte_leitura': (60, 100, 2)})
    def test_polling_de_suporte_tem_quota_propria_e_retry_after(self):
        for _ in range(2):
            self.assertEqual(self.client.get(reverse('suporte'), HTTP_ACCEPT='application/json').status_code, 200)
        resposta = self.client.get(reverse('suporte'), HTTP_ACCEPT='application/json')
        self.assertEqual(resposta.status_code, 429)
        self.assertEqual(resposta.headers['Retry-After'], '40')
        self.assertEqual(self.enviar().status_code, 200)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'presenca': (60, 100, 1)})
    def test_presenca_tem_limite_mesmo_com_entrada_invalida(self):
        url = reverse('atualizar_visitante')
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertEqual(self.client.post(url).status_code, 429)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'idioma': (60, 100, 1), 'avatar': (60, 100, 1)})
    def test_idioma_e_avatar_tem_limites(self):
        url = reverse('set_language')
        self.assertEqual(self.client.post(url, {'language': 'en'}).status_code, 302)
        self.assertEqual(self.client.post(url, {'language': 'pt-br'}).status_code, 429)
        self.assertEqual(self.client.get(reverse('avatar')).status_code, 200)
        self.assertEqual(self.client.get(reverse('avatar')).status_code, 429)

    def test_csrf_e_autorizacao_continuam_ativos(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario)
        self.assertEqual(self.enviar(cliente).status_code, 403)
        conta = Usuario.objects.create(nome='Outra pessoa')
        chat = Chat.objects.create(conta=conta)
        self.assertEqual(self.enviar(url=reverse('chat', args=[chat.pk])).status_code, 404)
        self.rag.assert_not_called()

    def test_limites_de_autenticacao_existentes_sao_preservados(self):
        with patch.dict(LIMITES, {'login': (1, 'email', 1)}):
            self.assertEqual(self.client.post(reverse('login')).status_code, 302)
        anonimo = Client()
        with patch.dict(LIMITES, {'login': (1, 'email', 1)}):
            self.assertEqual(anonimo.post(reverse('login')).status_code, 429)

    def test_quota_indisponivel_nao_libera_chamada_paga(self):
        with patch('ChatBot.middleware._registrar_tentativa', side_effect=OperationalError('SEGREDO_BACKEND')), self.assertLogs('ChatBot.middleware', level='ERROR') as logs:
            resposta = self.enviar()
        self.assertEqual(resposta.status_code, 503)
        self.assertEqual(resposta.headers['Retry-After'], '5')
        self.rag.assert_not_called()
        self.assertNotIn('SEGREDO_BACKEND', str(logs.output))

    def test_contador_respeita_limite_sem_aumentar_acima_dele(self):
        expira = self.agora + timedelta(minutes=1)
        resultados = [_registrar_tentativa('teste', 'ator', 'IDENTIFICADOR_PRIVADO', expira, 2) for _ in range(5)]
        self.assertEqual(resultados, [True, True, False, False, False])
        contador = LimiteAutenticacao.objects.get()
        self.assertEqual(contador.tentativas, 2)
        self.assertNotIn('IDENTIFICADOR_PRIVADO', contador.chave)

    def test_configuracao_invalida_e_rejeitada(self):
        for valor in ((0, 1, 1), (60, False, 1), (60, 1), (86401, 1, 1)):
            with override_settings(LIMITES_PUBLICOS={**BASE, 'chat': valor}):
                with self.assertRaises(ImproperlyConfigured):
                    LimiteRequisicoesMiddleware(lambda request: None)

    @override_settings(LIMITES_PUBLICOS={**BASE, 'chat': (60, 100, 1)})
    def test_resposta_tradicional_e_traducao_em_ingles(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = 'en'
        self.enviar()
        resposta = self.client.post(reverse('index'), {'mensagem': 'Outra pergunta'})
        self.assertEqual(resposta.status_code, 429)
        self.assertIn('40 s', resposta.content.decode())
        self.assertNotIn('Muitas tentativas', resposta.content.decode())
