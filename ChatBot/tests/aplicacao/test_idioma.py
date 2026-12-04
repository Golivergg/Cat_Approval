from unittest.mock import patch
from uuid import uuid4

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from ChatBot.models import Visitante


class IdiomaTests(TestCase):
    def test_portugues_e_padrao_e_idioma_persiste_entre_paginas(self):
        inicio = self.client.get(reverse('index'), HTTP_ACCEPT_LANGUAGE='en-US')
        self.assertContains(inicio, '<html lang="pt-br">')
        destino = reverse('configuracoes', query={'aba': uuid4()})
        resposta = self.client.post(reverse('set_language'), {
            'language': 'en', 'next': destino,
        }, follow=True)
        self.assertContains(resposta, '<html lang="en">')
        self.assertContains(resposta, '<h1 id="titulo-configuracoes">Settings</h1>', html=True)
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, 'en')
        for nome, texto in (
            ('index', 'How can I help?'),
            ('login', "I don't have an account yet"),
            ('registro', 'Confirm password'),
            ('suporte', 'Contact support'),
        ):
            self.assertContains(self.client.get(reverse(nome)), texto)
        self.assertContains(self.client.post(reverse('login'), {
            'email': 'foo@example.test', 'senha': 'incorreta',
        }), 'Incorrect email or password.')
        resposta = self.client.post(reverse('set_language'), {
            'language': 'pt-br', 'next': destino,
        }, follow=True)
        self.assertContains(resposta, 'Configurações')

    @patch('ChatBot.services.rag.carregar_modelos')
    def test_bot_responde_cumprimento_em_ingles_sem_api(self, carregar_modelos):
        aba = uuid4()
        rota = reverse('index', query={'aba': aba})
        self.client.get(rota)
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = 'en'
        resposta = self.client.post(rota, {'mensagem': 'Hello!'}, HTTP_ACCEPT='application/json')
        self.assertIn('Hi! How can I help?', resposta.json()['mensagens'])
        self.assertTrue(Visitante.objects.filter(aba=aba).exists())
        carregar_modelos.assert_not_called()
