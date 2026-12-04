import re

from django.conf import settings
from django.db import models
from django.utils import timezone


class Usuario(models.Model):
    nome = models.CharField()
    senha = models.CharField()
    email = models.CharField()
    imagem = models.ImageField()
    usuario_django = models.OneToOneField(
        settings.AUTH_USER_MODEL, models.SET_NULL, null=True, blank=True,
    )


class Visitante(models.Model):
    conta = models.OneToOneField(Usuario, models.CASCADE)
    sessao = models.CharField(max_length=32)
    aba = models.UUIDField()
    pagina = models.UUIDField()
    expira_em = models.DateTimeField(db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['sessao', 'aba'], name='visitante_por_aba'),
        ]


class Chat(models.Model):
    conta = models.ForeignKey(Usuario, models.CASCADE)
    titulo = models.CharField(max_length=72, blank=True, default='')

    @staticmethod
    def gerar_titulo(pergunta):
        texto = ' '.join(pergunta.split())
        texto = re.sub(r'^(?:bom dia|boa tarde|boa noite|olá|ola|oi|hello|hi|good morning|good afternoon|good evening)\b[\s,!.:;?—-]*', '', texto, flags=re.IGNORECASE) or texto
        return texto if len(texto) <= 72 else texto[:71].rstrip() + '…'


class MensagemChatBot(models.Model):
    conta = models.ForeignKey(Usuario, models.CASCADE)
    conteudo = models.TextField()
    chat = models.ForeignKey(Chat, models.CASCADE)
    eh_do_bot = models.BooleanField()
    criada_em = models.DateTimeField(default=timezone.now)
    resposta_rag = models.JSONField(default=dict, blank=True)


class Conversas(models.Model):
    conta = models.ForeignKey(Usuario, models.CASCADE)
    assunto = models.CharField(max_length=120, default='Atendimento')

    class Meta:
        permissions = [('atender_suporte', 'Pode atender conversas de suporte')]


class MensagemConversas(models.Model):
    conta = models.ForeignKey(Usuario, models.SET_NULL, null=True)
    conteudo = models.TextField()
    conversa = models.ForeignKey(Conversas, models.CASCADE)
    eh_do_usuario = models.BooleanField()
    criada_em = models.DateTimeField(default=timezone.now)


class Configuracoes(models.Model):
    conta = models.ForeignKey(Usuario, models.DO_NOTHING)


class LimiteAutenticacao(models.Model):
    chave = models.CharField(max_length=64, primary_key=True)
    tentativas = models.PositiveIntegerField(default=1)
    expira_em = models.DateTimeField(db_index=True)
