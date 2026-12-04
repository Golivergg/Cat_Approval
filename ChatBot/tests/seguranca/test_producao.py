"""Configuração de implantação sem usar credenciais, rede ou banco de produção."""
import os
import runpy
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError
from django.test import RequestFactory, override_settings

from ChatBot.checks import verificar_producao
from ChatBot.middleware import LimiteAutenticacaoMiddleware


class ConfiguracaoProducaoTests(TestCase):
    def configurar(self, **extras):
        ambiente = {"DJANGO_ENV": "production", "DJANGO_SECRET_KEY": "Ficticia-Exclusiva-Para-Testes-0123456789-abcdefghijklmno", "DJANGO_ALLOWED_HOSTS": "demo.example.test"}
        ambiente.update(extras)
        with patch.dict(os.environ, ambiente, clear=True), patch("dotenv.load_dotenv"):
            return runpy.run_path(str(Path(__file__).resolve().parents[3] / "compliance/settings.py"))

    def test_producao_exige_chave_e_hosts_explicitos(self):
        for extras in ({"DJANGO_SECRET_KEY": ""}, {"DJANGO_ALLOWED_HOSTS": ""}, {"DJANGO_ALLOWED_HOSTS": "*"}, {"DJANGO_ALLOWED_HOSTS": ".example.test"}):
            with self.subTest(extras=list(extras)), self.assertRaises(ImproperlyConfigured):
                self.configurar(**extras)

    def test_producao_ativa_https_e_cookies_seguros(self):
        config = self.configurar()
        self.assertFalse(config["DEBUG"])
        for campo in ("SECURE_SSL_REDIRECT", "SESSION_COOKIE_SECURE", "CSRF_COOKIE_SECURE"):
            self.assertTrue(config[campo])
        self.assertNotIn("SECURE_PROXY_SSL_HEADER", config)
        self.assertFalse(config["ADMIN_ALLOWED_NETWORKS"])

    def test_ambiente_desconhecido_nao_abre_debug(self):
        with self.assertRaises(ImproperlyConfigured):
            self.configurar(DJANGO_ENV="outro")

    def test_sqlite_mantem_transacoes_curtas_e_timeout(self):
        banco = self.configurar()["DATABASES"]["default"]
        self.assertEqual(banco["OPTIONS"], {"transaction_mode": "IMMEDIATE", "timeout": 20})
        self.assertNotIn("ATOMIC_REQUESTS", banco)

    def test_postgres_exige_credenciais_e_ssl_por_padrao(self):
        with self.assertRaises(ImproperlyConfigured):
            self.configurar(DJANGO_DB_ENGINE="postgresql")
        banco = self.configurar(DJANGO_DB_ENGINE="postgresql", DJANGO_DB_NAME="teste", DJANGO_DB_USER="teste", DJANGO_DB_PASSWORD="FICTICIO", DJANGO_DB_HOST="db.example.test", DJANGO_DB_PORT="")["DATABASES"]["default"]
        self.assertEqual(banco["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(banco["OPTIONS"]["sslmode"], "require")
        self.assertTrue(banco["CONN_HEALTH_CHECKS"])
        self.assertNotIn("transaction_mode", banco["OPTIONS"])

    def test_mysql_usa_modo_estrito_e_read_committed(self):
        banco = self.configurar(DJANGO_DB_ENGINE="mysql", DJANGO_DB_NAME="teste", DJANGO_DB_USER="teste", DJANGO_DB_PASSWORD="FICTICIO", DJANGO_DB_HOST="db.example.test")["DATABASES"]["default"]
        self.assertEqual(banco["OPTIONS"]["isolation_level"], "read committed")
        self.assertIn("STRICT_TRANS_TABLES", banco["OPTIONS"]["init_command"])
        banco_tls = self.configurar(DJANGO_DB_ENGINE="mysql", DJANGO_DB_NAME="teste", DJANGO_DB_USER="teste", DJANGO_DB_PASSWORD="FICTICIO", DJANGO_DB_HOST="db.example.test", DJANGO_DB_SSL_CA="/certificado-ficticio.pem")["DATABASES"]["default"]
        self.assertEqual(banco_tls["OPTIONS"]["ssl"], {"ca":"/certificado-ficticio.pem"})

    def test_banco_e_porta_invalidos_rejeitados(self):
        with self.assertRaises(ImproperlyConfigured):
            self.configurar(DJANGO_DB_ENGINE="inventado")
        with self.assertRaises(ImproperlyConfigured):
            self.configurar(DJANGO_DB_ENGINE="postgresql", DJANGO_DB_NAME="t", DJANGO_DB_USER="t", DJANGO_DB_PASSWORD="FICTICIO", DJANGO_DB_HOST="db.example.test", DJANGO_DB_PORT="0")

    def test_limites_por_ambiente_mudam_so_grupo_escolhido(self):
        config = self.configurar(DJANGO_LIMITES_PUBLICOS='{"chat":[60,80,10]}')
        self.assertEqual(config["LIMITES_PUBLICOS"]["chat"], (60,80,10))
        self.assertEqual(config["LIMITES_PUBLICOS"]["chat_continuo"], (600,180,30))

    def test_limites_invalidos_nao_desativam_protecao(self):
        for valor in ('null','[]','{"chat":[60,0,10]}','{"chat":[60,true,10]}','{"chat":[999999,10,10]}','{"desconhecido":[60,10,10]}','invalido'):
            with self.subTest(valor=valor), self.assertRaises(ImproperlyConfigured):
                self.configurar(DJANGO_LIMITES_PUBLICOS=valor)

    def test_proxy_https_somente_quando_explicitamente_habilitado(self):
        config = self.configurar(DJANGO_TRUST_PROXY_HTTPS="1", DJANGO_CSRF_TRUSTED_ORIGINS="https://demo.example.test")
        self.assertEqual(config["SECURE_PROXY_SSL_HEADER"], ("HTTP_X_FORWARDED_PROTO","https"))
        self.assertEqual(config["CSRF_TRUSTED_ORIGINS"], ["https://demo.example.test"])
        for origem in ("http://demo.example.test","https://*.example.test","https://demo.example.test/caminho"):
            with self.subTest(origem=origem), self.assertRaises(ImproperlyConfigured):
                self.configurar(DJANGO_CSRF_TRUSTED_ORIGINS=origem)

    @override_settings(DEBUG=False)
    def test_check_deploy_aponta_sqlite_e_chroma_embutido(self):
        ids = {a.id for a in verificar_producao(None)}
        self.assertIn("catapproval.W001", ids)
        self.assertIn("catapproval.W002", ids)

    @override_settings(DEBUG=False)
    def test_check_deploy_impede_publicacao_de_dados_privados(self):
        from django.conf import settings
        with override_settings(STATIC_ROOT=settings.BASE_DIR):
            self.assertIn("catapproval.E001", {a.id for a in verificar_producao(None)})

    def test_falha_na_quota_de_login_retorna_503_sem_executar_endpoint(self):
        request = RequestFactory().post("/login/", {"email":"ficticio@example.test"})
        request.resolver_match = SimpleNamespace(view_name="login")
        request.session = SimpleNamespace(session_key=None)
        endpoint = Mock()
        middleware = LimiteAutenticacaoMiddleware(endpoint)
        with patch("ChatBot.middleware.transaction.atomic"), patch("ChatBot.middleware._registrar_tentativa", side_effect=OperationalError("SEGREDO_FICTICIO")), self.assertLogs("ChatBot.middleware", level="ERROR") as logs:
            resposta = middleware.process_view(request, None, (), {})
        self.assertEqual(resposta.status_code,503)
        self.assertEqual(resposta["Retry-After"],"5")
        self.assertNotIn("SEGREDO_FICTICIO"," ".join(logs.output)+resposta.content.decode())
        endpoint.assert_not_called()
