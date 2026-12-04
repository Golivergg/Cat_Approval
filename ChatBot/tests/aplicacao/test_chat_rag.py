"""Integracao do chat Django com o RAG, sem chamadas externas."""

from datetime import UTC, datetime
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client, TestCase
from django.urls import reverse

from ChatBot.models import Chat, MensagemChatBot, Usuario


class ChatRagTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(username="ana")
        self.conta = Usuario.objects.create(usuario_django=self.usuario, nome="Ana")
        self.client.force_login(self.usuario)
        self.resposta = {
            "status": "respondido",
            "conclusao": "O pedido de resgate exige 30 dias.",
            "limite": "Consulta geral; o pagamento nao tem prazo definido nesta base.",
            "encaminhar_humano": False,
            "data_referencia": "2026-12-03",
            "data_evento": None,
            "citacoes": [{
                "documento": "Manual CAT ECONOMY", "document_id": "CAT-MAN-001",
                "versao": "2.5", "clausula": "7.2", "pagina": 30,
                "arquivo": "CAT_ECONOMY_manual_v2_5_consolidado.pdf",
                "vigente_desde": "2026-11-20", "vigente_ate": "",
                "errata_origem": "", "trecho": "O prazo minimo para solicitar resgate e de 30 dias.",
            }],
        }
        simulacao = patch("ChatBot.views.responder_pergunta", return_value=self.resposta)
        self.rag = simulacao.start()
        self.addCleanup(simulacao.stop)

    def enviar(self, texto="Qual e o prazo para resgate?"):
        return self.client.post(reverse("index"), {"mensagem": texto}, follow=True)

    def test_pergunta_e_resposta_aparecem_na_tela_e_ficam_salvas(self):
        response = self.enviar()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Qual e o prazo para resgate?")
        self.assertContains(response, self.resposta["conclusao"])
        self.assertContains(response, "Fontes da resposta")
        self.assertContains(response, "Manual CAT ECONOMY")
        self.assertContains(response, "7.2")
        self.assertNotContains(response, "Data de referência:")
        self.assertNotContains(response, 'class="horario"')
        self.assertNotContains(response, "Espereeeee")
        mensagens = MensagemChatBot.objects.filter(conta=self.conta).order_by("pk")
        self.assertEqual(mensagens.count(), 2)
        self.assertFalse(mensagens[0].eh_do_bot)
        self.assertEqual(mensagens[0].resposta_rag, {})
        self.assertTrue(mensagens[1].eh_do_bot)
        self.assertEqual(mensagens[1].resposta_rag, self.resposta)

    def test_historico_exibe_uma_data_por_dia_no_fuso_de_sao_paulo(self):
        chat = Chat.objects.create(conta=self.conta)
        agora = datetime(2026, 12, 4, 4, tzinfo=UTC)
        for dia, hora in ((1, 12), (3, 12), (4, 2), (4, 4), (4, 7)):
            MensagemChatBot.objects.create(
                conta=self.conta, chat=chat, conteudo="Mensagem de teste",
                eh_do_bot=False, criada_em=datetime(2026, 12, dia, hora, tzinfo=UTC),
            )
        with patch("django.utils.timezone.now", return_value=agora):
            response = self.client.get(reverse("chat", args=[chat.pk]))
        for dia, rotulo in (("2026-12-01", "01/12/2026"), ("2026-12-03", "Ontem"), ("2026-12-04", "Hoje")):
            self.assertContains(
                response, f'<time class="dia-mensagens" data-dia="{dia}" datetime="{dia}">{rotulo}</time>',
                count=1, html=True,
            )

    def test_fontes_continuam_no_historico_depois_de_recarregar(self):
        self.enviar()
        chat = Chat.objects.get(conta=self.conta)
        self.rag.reset_mock()
        response = self.client.get(reverse("chat", args=[chat.pk]))
        self.assertContains(response, self.resposta["citacoes"][0]["trecho"])
        self.rag.assert_not_called()

    def test_visitante_abre_historico_do_chat_e_do_suporte(self):
        visitante = Client()
        query = {"aba": uuid4()}
        inicio = reverse("index", query=query)
        visitante.get(inicio)

        chat = visitante.post(inicio, {"mensagem": "Qual e o prazo para resgate?"})
        suporte = visitante.post(
            reverse("suporte", query=query), {"mensagem": "Preciso de ajuda"},
        )

        for conversa, mensagem in (
            (chat, self.resposta["conclusao"]),
            (suporte, "Preciso de ajuda"),
        ):
            self.assertEqual(conversa.status_code, 302)
            historico = visitante.get(conversa.url)
            self.assertContains(historico, mensagem)
            self.assertContains(historico, 'class="dia-mensagens"', count=1)

    def test_data_recebida_e_enviada_ao_rag_e_salva_na_pergunta(self):
        agora = datetime(2026, 12, 4, 2, 30, tzinfo=UTC)
        with patch("ChatBot.views.timezone.now", return_value=agora):
            self.enviar()
        self.assertEqual(self.rag.call_args.kwargs["recebida_em"], agora)
        pergunta = MensagemChatBot.objects.get(conta=self.conta, eh_do_bot=False)
        self.assertEqual(pergunta.criada_em, agora)

    def test_consulta_nao_abre_transacao_de_escrita_ao_chamar_api(self):
        profundidade = len(connection.atomic_blocks)
        def responder(*args, **kwargs):
            self.assertEqual(len(connection.atomic_blocks), profundidade)
            return self.resposta
        self.rag.side_effect = responder
        self.enviar()

    def test_conflito_e_revisao_humana_sao_mostrados_sem_promessa_de_envio(self):
        self.resposta.update(status="conflito", conclusao="As fontes divergem.", encaminhar_humano=True)
        response = self.enviar()
        self.assertContains(response, "Conflito entre as fontes")
        self.assertContains(response, "revisão de um responsável")
        self.assertNotContains(response, "atendimento foi acionado")

    def test_abstencao_nao_inventa_fontes(self):
        self.resposta.update(status="abstencao", conclusao="A base nao informa como declarar IR.", citacoes=[], encaminhar_humano=True)
        response = self.enviar("Como declaro IR?")
        self.assertContains(response, "A base nao informa")
        self.assertContains(response, "revisão de um responsável")
        self.assertNotContains(response, "Fontes da resposta")

    def test_falha_da_api_nao_expoe_credenciais_e_preserva_a_pergunta(self):
        segredo = "chave-privada-simulada"
        self.rag.side_effect = RuntimeError(segredo)
        with self.assertLogs("ChatBot.views", level="WARNING") as logs:
            response = self.enviar()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tente novamente")
        self.assertNotContains(response, segredo)
        self.assertNotIn(segredo, "\n".join(logs.output))
        self.assertEqual(MensagemChatBot.objects.filter(conta=self.conta).count(), 2)
        bot = MensagemChatBot.objects.get(conta=self.conta, eh_do_bot=True)
        self.assertEqual(bot.resposta_rag["status"], "erro")

    def test_saida_do_modelo_e_citacoes_sao_escapadas_no_html(self):
        self.resposta["conclusao"] = "<script>alert(1)</script>"
        self.resposta["citacoes"][0]["trecho"] = "<img src=x onerror=alert(1)>"
        response = self.enviar()
        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, "&lt;img")
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertNotContains(response, "<img src=x")

    def test_mensagem_vazia_ou_longa_nao_chama_rag(self):
        for texto in (" ", "a" * 8001):
            response = self.client.post(reverse("index"), {"mensagem": texto})
            self.assertEqual(response.status_code, 400)
        self.rag.assert_not_called()
        self.assertFalse(Chat.objects.filter(conta=self.conta).exists())

    def test_outra_conta_nao_pode_chamar_rag_no_chat_alheio(self):
        chat = Chat.objects.create(conta=self.conta)
        outro = get_user_model().objects.create_user(username="outro")
        self.client.force_login(outro)
        response = self.client.post(reverse("chat", args=[chat.pk]), {"mensagem": "Pergunta"})
        self.assertEqual(response.status_code, 404)
        self.rag.assert_not_called()
        self.assertFalse(MensagemChatBot.objects.filter(chat=chat).exists())

    def test_visitante_recebe_resposta_somente_no_seu_chat(self):
        cliente = Client()
        aba = uuid4()
        inicio = reverse("index") + f"?aba={aba}"
        cliente.get(inicio)
        response = cliente.post(inicio, {"mensagem": "Pergunta de visitante"}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.resposta["conclusao"])
        chat = Chat.objects.exclude(conta=self.conta).get()
        self.assertEqual(chat.mensagemchatbot_set.count(), 2)
        outro_cliente = Client()
        url = reverse("chat", args=[chat.pk]) + f"?aba={aba}"
        self.assertEqual(outro_cliente.get(url).status_code, 404)

    def test_campos_rag_enviados_pelo_usuario_sao_ignorados(self):
        response = self.client.post(reverse("index"), {"mensagem": "Pergunta", "eh_do_bot": True, "resposta_rag": '{"status":"respondido","citacoes":["falsa"]}'}, follow=True)
        self.assertEqual(response.status_code, 200)
        bot = MensagemChatBot.objects.get(conta=self.conta, eh_do_bot=True)
        self.assertEqual(bot.resposta_rag, self.resposta)


    def test_cumprimento_real_aparece_no_chat_sem_api_fontes_ou_revisao(self):
        from ChatBot.services import rag
        self.rag.side_effect = rag.responder_pergunta
        with patch.object(rag, "carregar_modelos") as modelos:
            response = self.enviar("Bom dia!")
        modelos.assert_not_called()
        self.assertContains(response, "Bom dia! Como posso ajudar?")
        self.assertNotContains(response, "Fontes da resposta")
        self.assertNotContains(response, "Data de referência:")
        bot = MensagemChatBot.objects.get(conta=self.conta, eh_do_bot=True)
        self.assertEqual(bot.resposta_rag["status"], "conversa")
        self.assertFalse(bot.resposta_rag["encaminhar_humano"])


    def test_envio_em_segundo_plano_devolve_historico_com_fontes_sem_redirecionar(self):
        response = self.client.post(reverse("index"), {"mensagem": "<script>alert(1)</script>"}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 200)
        dados = response.json()
        chat = Chat.objects.get(conta=self.conta)
        self.assertEqual(dados["url"], reverse("chat", args=[chat.pk]))
        self.assertEqual(dados["numero"], 1)
        self.assertEqual(dados["configuracoes_url"], reverse("configuracoes_chat", args=[chat.pk]))
        self.assertIn("Fontes da resposta", dados["mensagens"])
        self.assertIn(self.resposta["conclusao"], dados["mensagens"])
        self.assertIn("&lt;script&gt;", dados["mensagens"])
        self.assertNotIn("<script>", dados["mensagens"])
        self.assertEqual(chat.mensagemchatbot_set.count(), 2)

    def test_envio_em_segundo_plano_nao_acessa_chat_de_outra_conta(self):
        outro = Usuario.objects.create(nome="Outra conta")
        chat = Chat.objects.create(conta=outro)
        response = self.client.post(reverse("chat", args=[chat.pk]), {"mensagem": "Pergunta"}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 404)
        self.rag.assert_not_called()
        self.assertFalse(MensagemChatBot.objects.exists())

    def test_visitante_envia_sem_trocar_identificador_da_pagina(self):
        from ChatBot.models import Visitante
        cliente = Client()
        aba = uuid4()
        inicio = reverse("index") + f"?aba={aba}"
        cliente.get(inicio)
        visitante = Visitante.objects.get(aba=aba)
        pagina = visitante.pagina
        response = cliente.post(inicio, {"mensagem": "Pergunta"}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertIn(str(aba), response.json()["url"])
        visitante.refresh_from_db()
        self.assertEqual(visitante.pagina, pagina)

    def test_envio_em_segundo_plano_preserva_csrf_e_validacao(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario)
        response = cliente.post(reverse("index"), {"mensagem": "Pergunta"}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 403)
        response = self.client.post(reverse("index"), {"mensagem": " "}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 400)
        self.rag.assert_not_called()


    def test_titulo_da_primeira_pergunta_atualiza_barra_e_persiste(self):
        resposta = self.client.post(reverse('index'), {'mensagem': 'Bom dia! Qual é o prazo de resgate?', 'titulo': 'Título forjado'}, HTTP_ACCEPT='application/json')
        chat = Chat.objects.get(conta=self.conta)
        self.assertEqual(chat.titulo, 'Qual é o prazo de resgate?')
        self.assertEqual(resposta.json()['titulo'], chat.titulo)
        tela = self.client.get(resposta.json()['url'])
        self.assertContains(tela, chat.titulo)
        self.rag.assert_called_once()

    def test_outra_pergunta_nao_troca_titulo_da_primeira(self):
        self.enviar('Qual é o prazo de resgate?')
        chat = Chat.objects.get(conta=self.conta)
        resposta = self.client.post(reverse('chat', args=[chat.pk]), {'mensagem': 'E qual é a taxa?'}, HTTP_ACCEPT='application/json')
        chat.refresh_from_db()
        self.assertEqual(chat.titulo, 'Qual é o prazo de resgate?')
        self.assertEqual(resposta.json()['titulo'], chat.titulo)

    def test_cumprimento_aguarda_primeira_pergunta_para_definir_tema(self):
        self.rag.return_value = dict(self.resposta, status='conversa', citacoes=[])
        self.enviar('Olá!')
        chat = Chat.objects.get(conta=self.conta)
        self.assertEqual(chat.titulo, '')
        self.rag.return_value = self.resposta
        resposta = self.client.post(reverse('chat', args=[chat.pk]), {'mensagem': 'Quais são as taxas?'}, HTTP_ACCEPT='application/json')
        chat.refresh_from_db()
        self.assertEqual(chat.titulo, 'Quais são as taxas?')
        self.assertEqual(resposta.json()['titulo'], chat.titulo)

    def test_titulo_longo_limitado_e_html_escapado_na_barra(self):
        texto = '<script>alert(1)</script> ' + 'taxas ' * 40
        self.enviar(texto)
        chat = Chat.objects.get(conta=self.conta)
        self.assertLessEqual(len(chat.titulo), 72)
        self.assertTrue(chat.titulo.endswith('…'))
        tela = self.client.get(reverse('chat', args=[chat.pk]))
        self.assertContains(tela, '&lt;script&gt;')
        self.assertNotContains(tela, '<script>alert(1)</script>')

    def test_titulos_de_chats_anteriores_sao_preenchidos_pela_migracao(self):
        from importlib import import_module
        from django.apps import apps
        chat = Chat.objects.create(conta=self.conta)
        for texto, bot, dados in [('Oi', False, {}), ('Olá!', True, {'status': 'conversa'}), ('Bom dia, qual é a taxa?', False, {}), ('Resposta', True, {'status': 'respondido'})]:
            MensagemChatBot.objects.create(conta=self.conta, chat=chat, conteudo=texto, eh_do_bot=bot, resposta_rag=dados)
        import_module('ChatBot.migrations.0005_titulo_chat').preencher_titulos(apps, None)
        chat.refresh_from_db()
        self.assertEqual(chat.titulo, 'qual é a taxa?')


    def test_abstencao_oculta_fontes_mesmo_se_houver_citacoes_salvas(self):
        self.resposta.update(status='abstencao', conclusao='Não há informação suficiente.', encaminhar_humano=True)
        tela = self.enviar('Pergunta sem resposta')
        self.assertContains(tela, 'Não há informação suficiente.')
        self.assertContains(tela, 'revisão de um responsável')
        self.assertNotContains(tela, 'Fontes da resposta')
        self.assertTrue(MensagemChatBot.objects.get(conta=self.conta, eh_do_bot=True).resposta_rag['citacoes'])


    def test_continuacao_recebe_apenas_historico_do_mesmo_chat(self):
        self.enviar('Quero consultar o CAT Planejado.')
        chat = Chat.objects.get(conta=self.conta)
        outro = Chat.objects.create(conta=self.conta)
        MensagemChatBot.objects.create(conta=self.conta, chat=outro, conteudo='Segredo de outro chat', eh_do_bot=False)
        outra_conta = Usuario.objects.create(nome='Outra pessoa')
        chat_alheio = Chat.objects.create(conta=outra_conta)
        MensagemChatBot.objects.create(conta=outra_conta, chat=chat_alheio, conteudo='Segredo de outra conta', eh_do_bot=False)
        self.client.post(reverse('chat', args=[chat.pk]), {'mensagem': 'Meu lote tem 60 dias.'}, HTTP_ACCEPT='application/json')
        historico = self.rag.call_args.kwargs['historico']
        self.assertEqual(historico, [{'role': 'user', 'content': 'Quero consultar o CAT Planejado.'}, {'role': 'assistant', 'content': self.resposta['conclusao']}])
        self.assertNotIn('60 dias', str(historico))
        self.assertNotIn('Segredo', str(historico))

    def test_chat_novo_comeca_sem_memoria_de_outros_chats(self):
        self.enviar('Primeiro assunto.')
        self.enviar('Outro assunto em novo chat.')
        self.assertEqual(self.rag.call_args.kwargs['historico'], [])

    def test_historico_enviado_usa_as_seis_mensagens_mais_recentes(self):
        chat = Chat.objects.create(conta=self.conta)
        for n in range(10):
            MensagemChatBot.objects.create(conta=self.conta, chat=chat, conteudo=f'Mensagem {n}', eh_do_bot=bool(n % 2))
        self.client.post(reverse('chat', args=[chat.pk]), {'mensagem': 'Continue'}, HTTP_ACCEPT='application/json')
        self.assertEqual([m['content'] for m in self.rag.call_args.kwargs['historico']], [f'Mensagem {n}' for n in range(4, 10)])

    def test_memoria_de_visitantes_e_separada_por_aba(self):
        cliente = Client()
        aba_a, aba_b = uuid4(), uuid4()
        inicio_a, inicio_b = reverse('index', query={'aba': aba_a}), reverse('index', query={'aba': aba_b})
        cliente.get(inicio_a)
        cliente.post(inicio_a, {'mensagem': 'Assunto da aba A'}, HTTP_ACCEPT='application/json')
        cliente.get(inicio_b)
        cliente.post(inicio_b, {'mensagem': 'Assunto da aba B'}, HTTP_ACCEPT='application/json')
        self.assertEqual(self.rag.call_args.kwargs['historico'], [])
        chat_a = Chat.objects.get(mensagemchatbot__conteudo='Assunto da aba A')
        cliente.post(reverse('chat', args=[chat_a.pk], query={'aba': aba_a}), {'mensagem': 'Continue A'}, HTTP_ACCEPT='application/json')
        historico = self.rag.call_args.kwargs['historico']
        self.assertEqual(historico[0]['content'], 'Assunto da aba A')
        self.assertNotIn('Assunto da aba B', str(historico))


    def test_pedido_de_dados_aparece_sem_fontes_nem_encaminhamento(self):
        self.resposta.update(status='solicitar_dados', conclusao='Qual é o valor bruto do lote?', limite='', citacoes=[], encaminhar_humano=False, campos_faltantes=['valor_bruto'])
        tela = self.enviar('Quero calcular o desconto.')
        self.assertContains(tela, 'Qual é o valor bruto do lote?')
        self.assertNotContains(tela, 'Fontes da resposta')
        self.assertNotContains(tela, 'revisão de um responsável')
        self.assertNotContains(tela, 'Entre em contato com o nosso suporte')
        chat = Chat.objects.get(conta=self.conta)
        self.client.post(reverse('chat', args=[chat.pk]), {'mensagem': 'R$ 1.000 brutos'}, HTTP_ACCEPT='application/json')
        self.assertIn('Qual é o valor bruto do lote?', str(self.rag.call_args.kwargs['historico']))
