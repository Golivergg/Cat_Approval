import logging
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model, login
from django.db import IntegrityError, transaction
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseGone
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_http_methods, require_safe

from .forms import EMAIL_EM_USO, LoginForm, RegistroForm
from .models import Chat, MensagemChatBot, Usuario
from .services.avatares import gerar_avatar
from .services.rag import responder_pergunta
from .services.visitantes import (
    NOME_VISITANTE,
    atualizar_presenca,
    limpar_visitantes_expirados,
    obter_visitante,
    transferir_chats,
    visitante_para_autenticacao,
)


logger = logging.getLogger(__name__)

SESSAO_VISITANTE = 'chat_visitante'
LIMITE_MENSAGEM = 8_000


def _ler_uuid(valor):
    try:
        return UUID(valor)
    except ValueError:
        return None


def _conta_do_usuario(usuario):
    conta, _ = Usuario.objects.get_or_create(
        usuario_django=usuario,
        defaults={
            'nome': usuario.get_full_name() or usuario.get_username(),
            'email': usuario.email,
        },
    )
    return conta


def _visitante_da_autenticacao(request):
    sessao = request.session.get(SESSAO_VISITANTE)
    aba = _ler_uuid(request.GET.get('aba', ''))
    if sessao and aba:
        return visitante_para_autenticacao(sessao, aba)
    return None


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
@override('pt-br')
@sensitive_post_parameters('senha')
def entrar(request):
    if request.user.is_authenticated:
        return redirect('index')

    visitante = _visitante_da_autenticacao(request)
    is_post = request.method == 'POST'
    form = LoginForm(request.POST if is_post else None, request=request)
    if is_post and form.is_valid():
        conta = _conta_do_usuario(form.usuario)
        transferir_chats(visitante, conta)
        login(request, form.usuario)
        return redirect('index')

    return render(request, 'pages/login.html', {'form': form, 'visitante': visitante})


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
@override('pt-br')
@sensitive_post_parameters('password1', 'password2')
def registrar(request):
    if request.user.is_authenticated:
        return redirect('index')

    visitante = _visitante_da_autenticacao(request)
    is_post = request.method == 'POST'
    form = RegistroForm(request.POST if is_post else None)
    if is_post and form.is_valid():
        usuario = form.save(commit=False)
        try:
            with transaction.atomic():
                usuario.save()
                conta = _conta_do_usuario(usuario)
                transferir_chats(visitante, conta)
        except IntegrityError:
            if not get_user_model().objects.filter(username=usuario.username).exists():
                raise
            form.add_error('email', EMAIL_EM_USO)
        else:
            login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('index')

    return render(request, 'pages/registro.html', {'form': form, 'visitante': visitante})


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def index(request, chat_id=None, *, configuracoes_abertas=False):
    agora = timezone.now()
    limpar_visitantes_expirados(agora)
    visitante = None

    if request.user.is_authenticated:
        conta = _conta_do_usuario(request.user)
    else:
        sessao = request.session.setdefault(SESSAO_VISITANTE, uuid4().hex)
        aba = _ler_uuid(request.GET.get('aba', ''))
        if aba is None:
            if request.method == 'POST':
                return HttpResponseBadRequest()
            return render(request, 'pages/index.html', {
                'limite_mensagem': LIMITE_MENSAGEM,
                'configuracoes_abertas': configuracoes_abertas,
            })

        visitante = obter_visitante(sessao, aba, agora, nova_pagina=request.method != 'POST')
        conta = visitante.conta

    chats = Chat.objects.filter(conta=conta)
    chat = get_object_or_404(chats, pk=chat_id) if chat_id is not None else None

    erro = ''
    if request.method == 'POST':
        conteudo = request.POST.get('mensagem', '').strip()
        if not conteudo:
            erro = 'Digite uma mensagem para enviar.'
        elif len(conteudo) > LIMITE_MENSAGEM:
            erro = 'A mensagem deve ter até 8.000 caracteres.'
        else:
            # A API e consultada fora da transacao que grava as mensagens.
            try:
                resposta = responder_pergunta(conteudo, recebida_em=agora)
            except Exception as falha:
                logger.warning("Consulta RAG indisponivel (%s).", type(falha).__name__)
                resposta = {"status": "erro", "conclusao": "Não consegui consultar os documentos agora. Tente novamente em instantes.", "limite": "Nenhuma regra foi confirmada nesta tentativa.", "citacoes": [], "encaminhar_humano": False}
            chat = _salvar_mensagens(conta, chat, conteudo, resposta, agora)
            query = {'aba': visitante.aba} if visitante else None
            return redirect(reverse('chat', args=[chat.pk], query=query))

    mensagens = (
        chat.mensagemchatbot_set.filter(conta=conta).order_by('criada_em', 'pk')
        if chat and not configuracoes_abertas else ()
    )
    numeros_dos_chats = {
        pk: numero for numero, pk in enumerate(chats.order_by('pk').values_list('pk', flat=True), 1)
    }
    return render(request, 'pages/index.html', {
        'conta': conta,
        'chats': list(reversed(numeros_dos_chats.items())),
        'chat_id': chat_id,
        'numero_chat_atual': numeros_dos_chats.get(chat_id),
        'mensagens': mensagens,
        'visitante': visitante,
        'erro': erro,
        'limite_mensagem': LIMITE_MENSAGEM,
        'configuracoes_abertas': configuracoes_abertas,
    }, status=400 if erro else 200)


@require_safe
def configuracoes(request, chat_id=None):
    return index(request, chat_id, configuracoes_abertas=True)


@transaction.atomic
def _salvar_mensagens(conta, chat, conteudo, resposta, recebida_em):
    if chat is None:
        chat = Chat.objects.create(conta=conta)
    MensagemChatBot.objects.create(
        chat=chat, conta=conta, conteudo=conteudo, eh_do_bot=False, criada_em=recebida_em,
    )
    MensagemChatBot.objects.create(
        chat=chat, conta=conta, conteudo=resposta['conclusao'], eh_do_bot=True, resposta_rag=resposta,
    )
    return chat


@require_POST
def atualizar_visitante(request):
    sessao = request.session.get(SESSAO_VISITANTE)
    aba = _ler_uuid(request.POST.get('aba', ''))
    pagina = _ler_uuid(request.POST.get('pagina', ''))
    if not sessao or not aba or not pagina:
        return HttpResponseBadRequest()

    fechando = request.POST.get('fechando') == '1'
    if not atualizar_presenca(sessao, aba, pagina, fechando=fechando):
        return HttpResponseGone()
    return HttpResponse(status=204)


@never_cache
def avatar(request):
    nome = NOME_VISITANTE
    foto = None
    if request.user.is_authenticated:
        nome = request.user.get_full_name() or request.user.get_username()
        conta = Usuario.objects.filter(usuario_django=request.user).first()
        if conta:
            nome = conta.nome.strip() or nome
            foto = conta.imagem

    return HttpResponse(gerar_avatar(nome, foto), content_type='image/png')
