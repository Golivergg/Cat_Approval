"""Criação, renovação e limpeza das contas temporárias do chat."""

from datetime import timedelta
from threading import Timer
from uuid import uuid4

from django.db import connection, transaction
from django.utils import timezone

from ChatBot.models import Chat, Conversas, MensagemChatBot, MensagemConversas, Usuario, Visitante


NOME_VISITANTE = "Visitante"
PRAZO_VISITANTE = timedelta(minutes=15)
PRAZO_FECHAR_ABA = timedelta(seconds=20)


def limpar_visitantes_expirados(agora):
    Usuario.objects.filter(visitante__expira_em__lte=agora).delete()


def obter_visitante(sessao, aba, agora, *, nova_pagina):
    expira_em = agora + PRAZO_VISITANTE
    visitante, criado = Visitante.objects.select_related("conta").get_or_create(
        sessao=sessao,
        aba=aba,
        defaults={
            "conta": lambda: Usuario.objects.create(nome=NOME_VISITANTE),
            "pagina": uuid4(),
            "expira_em": expira_em,
        },
    )
    if criado:
        return visitante

    return _renovar_visitante(visitante, expira_em, nova_pagina=nova_pagina)


def visitante_para_autenticacao(sessao, aba):
    agora = timezone.now()
    visitante = Visitante.objects.filter(sessao=sessao, aba=aba, expira_em__gt=agora).first()
    if visitante:
        return _renovar_visitante(visitante, agora + PRAZO_VISITANTE, nova_pagina=True)
    return None


def _renovar_visitante(visitante, expira_em, *, nova_pagina):
    campos = ["expira_em"]
    visitante.expira_em = expira_em
    if nova_pagina:
        visitante.pagina = uuid4()
        campos.append("pagina")
    visitante.save(update_fields=campos)
    return visitante


@transaction.atomic
def transferir_chats(visitante, conta):
    if visitante is None:
        return

    visitante = Visitante.objects.select_for_update().filter(pk=visitante.pk).first()
    if visitante is None:
        return

    Chat.objects.filter(conta_id=visitante.conta_id).update(conta=conta)
    MensagemChatBot.objects.filter(conta_id=visitante.conta_id).update(conta=conta)
    Conversas.objects.filter(conta_id=visitante.conta_id).update(conta=conta)
    MensagemConversas.objects.filter(conta_id=visitante.conta_id).update(conta=conta)
    visitante.conta.delete()


def atualizar_presenca(sessao, aba, pagina, *, fechando):
    agora = timezone.now()
    visitantes = Visitante.objects.filter(
        sessao=sessao, aba=aba, pagina=pagina, expira_em__gt=agora,
    )
    if not fechando:
        renovados = visitantes.update(expira_em=agora + PRAZO_VISITANTE)
        limpar_visitantes_expirados(agora)
        return bool(renovados)

    expira_em = agora + PRAZO_FECHAR_ABA
    if visitantes.filter(expira_em__gt=expira_em).update(expira_em=expira_em):
        # A mesma aba pode navegar ou recarregar antes da limpeza.
        limpeza = Timer(
            PRAZO_FECHAR_ABA.total_seconds(), _limpar_aba_encerrada, (sessao, aba, pagina),
        )
        limpeza.daemon = True
        limpeza.start()
    return True


def _limpar_aba_encerrada(sessao, aba, pagina):
    try:
        Usuario.objects.filter(
            visitante__sessao=sessao,
            visitante__aba=aba,
            visitante__pagina=pagina,
            visitante__expira_em__lte=timezone.now(),
        ).delete()
    finally:
        connection.close()
