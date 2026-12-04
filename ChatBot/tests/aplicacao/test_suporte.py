from datetime import UTC, datetime
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client, TestCase
from django.urls import reverse

from ChatBot.models import Chat, Conversas, MensagemConversas, Usuario, Visitante
from ChatBot.services.visitantes import transferir_chats


class SuporteTests(TestCase):
    def setUp(self):
        usuarios = get_user_model().objects
        self.usuario = usuarios.create_user(username='ana', first_name='Ana')
        self.outra = usuarios.create_user(username='bruno', first_name='Bruno')
        self.atendente = usuarios.create_user(username='suporte')
        self.atendente.user_permissions.add(Permission.objects.get(
            content_type__app_label='ChatBot', codename='atender_suporte',
        ))
        self.inicio = reverse('suporte')

    def abrir_atendimento(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(self.inicio, {
            'assunto': 'Título enviado fora do formulário',
            'mensagem': 'Podem confirmar o prazo de resgate?',
            'eh_do_usuario': False,
            'conta': self.outra.pk,
        })
        conversa = Conversas.objects.get()
        rota = reverse('conversa_suporte', args=[conversa.pk])
        self.assertRedirects(resposta, rota)
        return conversa, rota

    @patch('ChatBot.views.responder_pergunta')
    def test_usuario_e_atendente_trocam_mensagens_sem_consultar_o_bot(self, rag):
        conversa, rota = self.abrir_atendimento()
        pergunta = conversa.mensagemconversas_set.get()
        self.assertEqual(conversa.assunto, 'Podem confirmar o prazo de resgate?')
        self.assertEqual(pergunta.conta.usuario_django, self.usuario)
        self.assertTrue(pergunta.eh_do_usuario)
        self.assertContains(self.client.get(rota), 'Voltar aos chats')

        self.client.force_login(self.atendente)
        self.assertRedirects(self.client.get(reverse('index')), self.inicio)
        caixa = self.client.get(self.inicio)
        self.assertContains(caixa, '<h3>Ana</h3>', html=True)
        self.assertContains(caixa, 'Podem confirmar o prazo de resgate?')
        self.assertContains(self.client.get(rota), pergunta.conteudo)
        self.assertRedirects(self.client.post(rota, {
            'mensagem': 'Vou verificar. <script>teste</script>',
            'eh_do_usuario': True,
        }), rota)
        resposta = conversa.mensagemconversas_set.get(eh_do_usuario=False)
        self.assertEqual(resposta.conta.usuario_django, self.atendente)
        self.assertEqual(self.client.post(self.inicio, {'mensagem': 'Sem conversa'}).status_code, 400)

        self.client.force_login(self.usuario)
        pagina = self.client.get(rota)
        self.assertContains(pagina, '&lt;script&gt;teste&lt;/script&gt;')
        self.assertNotContains(pagina, '<script>teste</script>')
        rag.assert_not_called()

    @patch('ChatBot.views.responder_pergunta')
    def test_area_de_atendimento_substitui_chat_e_mantem_configuracoes(self, rag):
        conta = Usuario.objects.create(usuario_django=self.atendente, nome='Atendente')
        chat = reverse('chat', args=[Chat.objects.create(conta=conta).pk])
        self.client.force_login(self.atendente)

        pagina = self.client.get(reverse('index'), follow=True)
        self.assertContains(pagina, '<p class="rotulo-suporte">')
        self.assertContains(pagina, 'Gestão de salas')
        for texto in ('Novo atendimento', 'Voltar aos chats', 'id="enviar-mensagem"'):
            self.assertNotContains(pagina, texto)
        self.assertRedirects(self.client.get(chat), self.inicio)
        for rota in (reverse('index'), chat):
            self.assertEqual(self.client.post(rota, {'mensagem': 'Teste'}).status_code, 403)
        configuracoes = self.client.post(reverse('set_language'), {
            'language': 'en', 'next': reverse('configuracoes'),
        }, follow=True)
        self.assertContains(configuracoes, 'Room management')
        self.assertContains(configuracoes, 'Back to support')
        self.assertContains(configuracoes, 'id="formulario-idioma"')
        rag.assert_not_called()

    def test_equipe_so_atende_salas_de_clientes(self):
        grupo = Group.objects.create(name='Equipe de suporte')
        grupo.permissions.set(self.atendente.user_permissions.all())
        self.outra.groups.add(grupo)
        self.client.force_login(self.atendente)

        for usuario in (self.atendente, self.outra):
            conta = Usuario.objects.create(usuario_django=usuario, nome=usuario.username)
            conversa = Conversas.objects.create(conta=conta, assunto='Sala antiga de atendimento')
            rota = reverse('conversa_suporte', args=[conversa.pk])
            self.assertEqual(self.client.get(rota).status_code, 404)
            self.assertEqual(self.client.post(rota, {'mensagem': 'Teste'}).status_code, 404)

        self.assertNotContains(self.client.get(self.inicio), 'Sala antiga de atendimento')
        self.assertFalse(MensagemConversas.objects.exists())

    def test_usuario_comum_nao_acessa_conversa_alheia_mesmo_com_acesso_ao_painel(self):
        conversa, rota = self.abrir_atendimento()
        self.outra.is_staff = True
        self.outra.save(update_fields=['is_staff'])
        self.client.force_login(self.outra)
        self.assertNotContains(self.client.get(self.inicio), conversa.assunto)
        self.assertEqual(self.client.get(rota).status_code, 404)
        self.assertEqual(self.client.post(rota, {'mensagem': 'Teste'}).status_code, 404)
        self.assertEqual(MensagemConversas.objects.count(), 1)

    def test_abertura_valida_mensagem_e_exige_csrf(self):
        self.client.force_login(self.usuario)
        self.assertNotContains(self.client.get(self.inicio), 'name="assunto"')
        self.assertContains(self.client.post(self.inicio, {
            'mensagem': 'x' * 8001,
        }), 'Digite uma mensagem', status_code=400)
        self.assertContains(self.client.post(self.inicio, {
            'mensagem': ' ',
        }), 'Digite uma mensagem', status_code=400)
        navegador = Client(enforce_csrf_checks=True)
        navegador.force_login(self.usuario)
        self.assertEqual(navegador.post(self.inicio, {
            'mensagem': 'Dúvida',
        }).status_code, 403)
        self.assertFalse(Conversas.objects.exists())

    def test_titulo_resume_primeira_mensagem_e_permanece_nas_respostas(self):
        self.client.force_login(self.usuario)
        texto = 'Falha no acesso\n\n' + 'Detalhes do erro ' * 6
        resposta = self.client.post(self.inicio, {'mensagem': texto})
        conversa = Conversas.objects.get()
        titulo = conversa.assunto
        self.assertTrue(titulo.startswith('Falha no acesso Detalhes'))
        self.assertTrue(titulo.endswith('…'))
        self.assertLessEqual(len(titulo), 72)
        self.assertEqual(conversa.mensagemconversas_set.get().conteudo, texto.strip())
        self.client.post(resposta.url, {'mensagem': 'Encontrei mais informações.'})
        conversa.refresh_from_db()
        self.assertEqual(conversa.assunto, titulo)

    def abrir_como_visitante(self):
        aba = uuid4()
        inicio = reverse('suporte', query={'aba': aba})
        self.client.get(inicio)
        resposta = self.client.post(inicio, {'mensagem': 'Preciso de ajuda'})
        visitante = Visitante.objects.get(aba=aba)
        conversa = Conversas.objects.get(conta=visitante.conta)
        self.assertRedirects(resposta, reverse('conversa_suporte', args=[conversa.pk], query={'aba': aba}))
        return visitante, conversa, resposta.url

    def test_visitante_e_isolado_por_aba_e_atendimento_e_apagado_com_a_conta(self):
        visitante, conversa, rota = self.abrir_como_visitante()
        rota_outra_aba = reverse('conversa_suporte', args=[conversa.pk], query={'aba': uuid4()})
        self.assertEqual(self.client.get(rota_outra_aba).status_code, 404)
        self.assertEqual(Client().get(rota).status_code, 404)

        self.client.force_login(self.atendente)
        self.assertContains(self.client.get(self.inicio), 'Visitante anônimo')
        self.client.post(rota, {'mensagem': 'Olá, como podemos ajudar?'})
        self.assertEqual(conversa.mensagemconversas_set.count(), 2)
        visitante.conta.delete()
        self.assertFalse(Conversas.objects.exists())
        self.assertFalse(MensagemConversas.objects.exists())

    def test_atendimento_de_visitante_passa_para_conta_ao_autenticar(self):
        visitante, conversa, _ = self.abrir_como_visitante()
        conta = Usuario.objects.create(usuario_django=self.usuario, nome='Ana')
        transferir_chats(visitante, conta)
        conversa.refresh_from_db()
        self.assertEqual(conversa.conta, conta)
        self.assertEqual(conversa.mensagemconversas_set.get().conta, conta)
        self.assertFalse(Visitante.objects.filter(pk=visitante.pk).exists())

    def test_atualizacao_entrega_resposta_e_nao_renova_visitante(self):
        visitante, conversa, rota = self.abrir_como_visitante()
        visitante.refresh_from_db()
        atendente = Client()
        atendente.force_login(self.atendente)
        caixa = atendente.get(self.inicio, HTTP_ACCEPT='application/json')
        self.assertIn('Visitante anônimo', caixa.json()['atendimentos'])
        resposta = atendente.post(rota, {'mensagem': 'Dúvida recebida.'}, HTTP_ACCEPT='application/json')
        self.assertEqual(resposta.status_code, 200)
        self.assertIn('Dúvida recebida.', resposta.json()['mensagens'])

        consulta = self.client.get(rota, HTTP_ACCEPT='application/json')
        self.assertIn('Dúvida recebida.', consulta.json()['mensagens'])
        pagina, expira_em = visitante.pagina, visitante.expira_em
        visitante.refresh_from_db()
        self.assertEqual((visitante.pagina, visitante.expira_em), (pagina, expira_em))
        self.assertEqual(conversa.mensagemconversas_set.count(), 2)
        self.assertEqual(Client().get(rota, HTTP_ACCEPT='application/json').status_code, 410)
        outro = Client()
        outro.force_login(self.outra)
        self.assertEqual(outro.get(rota, HTTP_ACCEPT='application/json').status_code, 404)

    def test_conversa_exibe_datas_tambem_nas_atualizacoes_automaticas(self):
        conversa, rota = self.abrir_atendimento()
        conversa.mensagemconversas_set.update(criada_em=datetime(2026, 12, 3, 20, tzinfo=UTC))
        agora = datetime(2026, 12, 4, 12, tzinfo=UTC)
        texto = 'Outra mensagem no dia seguinte.'
        self.client.post(rota, {'mensagem': texto})
        conversa.mensagemconversas_set.filter(conteudo=texto).update(criada_em=agora)
        with patch("django.utils.timezone.now", return_value=agora):
            pagina = self.client.get(rota)
            atualizacao = self.client.get(rota, HTTP_ACCEPT='application/json')
        self.assertNotContains(pagina, f'<h1>{conversa.assunto}</h1>', html=True)
        self.assertNotContains(pagina, 'Atualizar conversa')
        self.assertIn('datetime="2026-12-03">Ontem</time>', atualizacao.json()['mensagens'])
        self.assertIn('datetime="2026-12-04">Hoje</time>', atualizacao.json()['mensagens'])

    @patch('ChatBot.views.responder_pergunta')
    def test_ajuda_e_abstencao_oferecem_o_suporte(self, rag):
        self.client.force_login(self.usuario)
        pagina = self.client.get(reverse('index'))
        self.assertContains(pagina, f'href="{self.inicio}" data-navegacao-chat>Falar com o suporte')
        rag.return_value = {'status': 'abstencao', 'conclusao': 'Sem evidências.', 'encaminhar_humano': True}
        pagina = self.client.post(reverse('index'), {'mensagem': 'Dúvida'}, follow=True)
        self.assertContains(pagina, f'href="{self.inicio}" data-navegacao-chat>Entre em contato')
        rag.return_value = {'status': 'conflito', 'conclusao': 'Há divergência.', 'encaminhar_humano': True}
        pagina = self.client.post(reverse('index'), {'mensagem': 'Outra dúvida'}, follow=True)
        self.assertNotContains(pagina, 'Entre em contato com o nosso suporte')
        self.assertFalse(Conversas.objects.exists())
