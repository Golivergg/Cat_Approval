from django.db import models

# Create your models here.

class Usuario(models.model):
    nome = models.CharField()
    senha = models.CharField()
    email = models.CharField()
    imagem = models.ImageField()

class Chat(models.Model):
    conta = models.ForeignKey(Usuario,models.DO_NOTHING)

class MensagemChatBot(models.model):
    conta = models.ForeignKey(Usuario,models.DO_NOTHING)
    conteudo = models.TextField()
    chat = models.ForeignKey(Chat, models.DO_NOTHING)
    eh_do_bot = models.BooleanField()

class Conversas(models.Model):
    conta = models.ForeignKey(Usuario,models.DO_NOTHING)

class MensagemConversas(models.model):
    conta = models.ForeignKey(Usuario,models.DO_NOTHING)
    conteudo = models.TextField()
    conversa = models.ForeignKey(Conversas, models.DO_NOTHING)
    eh_do_usuario = models.BooleanField()


class Configuracoes(models.Model):
    conta = models.ForeignKey(Usuario,models.DO_NOTHING)
