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


class EventoSeguranca(models.Model):
    criado_em = models.DateTimeField(default=timezone.now, db_index=True)
    tipo = models.CharField(max_length=40)
    nivel = models.CharField(max_length=10, default='info')
    rota = models.CharField(max_length=120)
    metodo = models.CharField(max_length=8)
    status_http = models.PositiveSmallIntegerField()
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    origem_ref = models.CharField(max_length=64)
    alvo_ref = models.CharField(max_length=64, blank=True)
    alerta = models.BooleanField(default=False, db_index=True)
    escopo = models.CharField(max_length=10, blank=True)
    contagem = models.PositiveIntegerField(default=1)
    destinos = models.PositiveIntegerField(default=0)
    chave_alerta = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        ordering = ['-criado_em', '-pk']
        permissions = [('gerar_triagem_seguranca', 'Pode gerar triagem de segurança com IA')]
        verbose_name = 'evento de segurança'
        verbose_name_plural = 'eventos de segurança'
        indexes = [models.Index(fields=['origem_ref', 'tipo', 'criado_em'], name='auditoria_origem_tipo_data'), models.Index(fields=['alvo_ref', 'tipo', 'criado_em'], name='auditoria_alvo_tipo_data')]


class TriagemSeguranca(models.Model):
    alerta = models.OneToOneField(EventoSeguranca, on_delete=models.CASCADE, related_name='triagem')
    status = models.CharField(max_length=12, default='novo')
    entrada = models.JSONField(default=dict)
    entrada_sha256 = models.CharField(max_length=64, blank=True)
    analise = models.JSONField(default=dict)
    modelo = models.CharField(max_length=200, blank=True)
    prompt_sha256 = models.CharField(max_length=64, blank=True)
    atualizada_em = models.DateTimeField(default=timezone.now)
    gerada_em = models.DateTimeField(null=True, blank=True)
    execucao_id = models.UUIDField(null=True, blank=True)
    erro_tipo = models.CharField(max_length=40, blank=True)
    solicitada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        default_permissions = ()
