"""Regressões dos comandos documentados, sem consultar a API."""
import io
import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from django.core.management import call_command, CommandError
from ChatBot.services import rag


class ComandosRagTests(TestCase):
    def test_consulta_usa_o_mesmo_servico_do_chat(self):
        saida = io.StringIO()
        with patch.object(rag, 'responder_pergunta', return_value={'status': 'conversa', 'conclusao': 'Olá!'}) as responder:
            call_command('ask_rag', 'Olá', stdout=saida)
        responder.assert_called_once_with('Olá', recebida_em=None, data_evento=None)
        self.assertEqual(json.loads(saida.getvalue())['status'], 'conversa')

    def test_datas_historicas_e_evento_futuro(self):
        with patch.object(rag, 'responder_pergunta', return_value={}) as responder:
            call_command('ask_rag', 'Pergunta', '--date', '2026-12-04', '--data-evento', '2026-09-15', stdout=io.StringIO())
            self.assertEqual(responder.call_args.kwargs['recebida_em'].date().isoformat(), '2026-12-04')
            self.assertEqual(responder.call_args.kwargs['data_evento'], '2026-09-15')
            with self.assertRaises(CommandError):
                call_command('ask_rag', 'Pergunta', '--date', '2026-12-04', '--data-evento', '2026-12-05')
            self.assertEqual(responder.call_count, 1)

    def test_falha_da_consulta_nao_expoe_detalhe_privado(self):
        with patch.object(rag, 'responder_pergunta', side_effect=RuntimeError('SEGREDO_CANARIO')):
            with self.assertRaises(CommandError) as falha:
                call_command('ask_rag', 'Pergunta')
        self.assertNotIn('SEGREDO_CANARIO', str(falha.exception))

    def test_indexacao_exige_autorizacao_de_custo_e_recusa_catalogo_antigo(self):
        with patch.object(rag, 'carregar_modelos') as carregar:
            for argumentos in ([], ['documents/catalog.example.json', '--usar-api']):
                with self.assertRaises(CommandError):
                    call_command('index_documents', *argumentos)
            carregar.assert_not_called()

    def test_indexacao_usa_manifestos_e_bloqueio_do_indice_atual(self):
        base = Mock()
        base.get.return_value = {'ids': ['a', 'b']}
        saida = io.StringIO()
        with tempfile.TemporaryDirectory() as pasta, patch.object(rag, 'PASTA_CHROMA', Path(pasta) / 'chroma'), patch.object(rag, 'carregar_modelos', return_value=('embeddings', object())), patch.object(rag, 'atualizar_base', return_value=base) as atualizar:
            call_command('index_documents', '--usar-api', stdout=saida)
            atualizar.assert_called_once_with('embeddings')
        self.assertEqual(json.loads(saida.getvalue())['trechos'], 2)
