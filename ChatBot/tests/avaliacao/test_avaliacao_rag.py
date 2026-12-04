"""Testa a medição, sem usar a API nem transformar palavras-chave em prova semântica."""
from unittest import TestCase
from unittest.mock import patch
from django.core.management import call_command, CommandError
from ChatBot.management.commands.avaliar_rag import avaliar_resultado
from ChatBot.management.commands.avaliar_triagem import casos_ficticios
from ChatBot.services import rag, triagem


class AvaliacaoRagTests(TestCase):
    def test_acao_correta_sozinha_nao_aprova_conteudo_ou_versao(self):
        caso = {'data_referencia': '2026-12-04', 'status': ['respondido'], 'padroes': [r'60 dias'], 'fontes': [{'document_id': 'MANUAL', 'versao': '1.0', 'clausula': '7.2'}]}
        resposta = {'status': 'respondido', 'conclusao': '30 dias', 'encaminhar_humano': False, 'citacoes': [{'document_id': 'MANUAL', 'versao': '2.0', 'clausula': '7.2'}]}
        resultado = avaliar_resultado(caso, resposta, resposta['citacoes'])
        self.assertTrue(resultado['acao_correta'])
        self.assertFalse(resultado['conteudo_rubrica'])
        self.assertFalse(resultado['fonte_esperada_recuperada'])
        self.assertFalse(resultado['fonte_esperada_citada'])

    def test_recuperar_fonte_nao_equivale_a_citar(self):
        fonte = {'document_id': 'MANUAL', 'clausula': '7.2'}
        caso = {'data_referencia': '2026-12-04', 'status': ['respondido'], 'fontes': [fonte]}
        resultado = avaliar_resultado(caso, {'status': 'respondido', 'encaminhar_humano': False, 'citacoes': []}, [fonte])
        self.assertTrue(resultado['fonte_esperada_recuperada'])
        self.assertFalse(resultado['fonte_esperada_citada'])

    def test_abstencao_exige_acao_e_encaminhamento(self):
        caso = {'data_referencia': '2026-12-04', 'status': ['abstencao'], 'encaminhar_humano': True}
        resultado = avaliar_resultado(caso, {'status': 'abstencao', 'encaminhar_humano': False}, [])
        self.assertTrue(resultado['acao_correta'])
        self.assertFalse(resultado['encaminhamento_correto'])
        self.assertIsNone(resultado['fonte_esperada_citada'])

    def test_avaliacoes_pagas_exigem_opcao_explicita(self):
        with patch.object(rag, 'carregar_modelos') as carregar:
            for comando in ('avaliar_rag', 'avaliar_triagem'):
                with self.assertRaises(CommandError):
                    call_command(comando)
            carregar.assert_not_called()

    def test_amostra_triagem_cobre_tipos_sem_banco_real(self):
        casos = casos_ficticios()
        self.assertEqual(len(casos), 5)
        self.assertEqual({c['entrada']['alerta']['tipo'] for c in casos}, triagem.TIPOS_ALERTA)
        self.assertTrue(any(not c['entrada']['amostra'] for c in casos))
        self.assertTrue(any(c['entrada']['amostra_limitada'] for c in casos))
