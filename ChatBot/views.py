import logging
from datetime import timedelta
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model, login
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseForbidden, HttpResponseGone, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_http_methods, require_safe

from .forms import EMAIL_EM_USO, LoginForm, RegistroForm
from .models import Chat, Conversas, MensagemChatBot, MensagemConversas, Usuario, Visitante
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
LIMITE_TITULO_SUPORTE = 72
FUSO_CONVERSAS = ZoneInfo('America/Sao_Paulo')
PERMISSAO_SUPORTE = 'ChatBot.atender_suporte'


def _datas_conversa():
    hoje = timezone.localdate(timezone=FUSO_CONVERSAS)
    return {'dia_hoje': hoje.isoformat(), 'dia_ontem': (hoje - timedelta(days=1)).isoformat()}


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


def _conta_do_chat(request, agora):
    if request.user.is_authenticated:
        return _conta_do_usuario(request.user), None

    sessao = request.session.setdefault(SESSAO_VISITANTE, uuid4().hex)
    aba = _ler_uuid(request.GET.get('aba', ''))
    if aba is None:
        return None, None

    visitante = obter_visitante(sessao, aba, agora, nova_pagina=request.method != 'POST')
    return visitante.conta, visitante


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
@sensitive_post_parameters('senha')
def entrar(request):
    if request.user.is_authenticated:
        return redirect('index')

    visitante = _visitante_da_autenticacao(request)
    is_post = request.method == 'POST'
    form = LoginForm(request.POST if is_post else None, request=request)
    if is_post and form.is_valid():
        conta = _conta_do_usuario(form.usuario)
        atendente = form.usuario.has_perm(PERMISSAO_SUPORTE)
        if not atendente:
            transferir_chats(visitante, conta)
        login(request, form.usuario)
        return redirect('suporte' if atendente else 'index')

    return render(request, 'pages/login.html', {'form': form, 'visitante': visitante})


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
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
    if request.user.has_perm(PERMISSAO_SUPORTE):
        if request.method == 'POST':
            return HttpResponseForbidden()
        if configuracoes_abertas and chat_id is None:
            return suporte(request, configuracoes_abertas=True)
        return redirect('configuracoes' if configuracoes_abertas else 'suporte')

    agora = timezone.now()
    limpar_visitantes_expirados(agora)
    conta, visitante = _conta_do_chat(request, agora)
    if conta is None:
        if request.method == 'POST':
            return HttpResponseBadRequest()
        return render(request, 'pages/index.html', {
            'limite_mensagem': LIMITE_MENSAGEM,
            'configuracoes_abertas': configuracoes_abertas,
        })

    chats = Chat.objects.filter(conta=conta)
    chat = get_object_or_404(chats, pk=chat_id) if chat_id is not None else None

    erro = ''
    if request.method == 'POST':
        conteudo = request.POST.get('mensagem', '').strip()
        if not conteudo:
            erro = _('Digite uma mensagem para enviar.')
        elif len(conteudo) > LIMITE_MENSAGEM:
            erro = _('A mensagem deve ter até 8.000 caracteres.')
        else:
            # A API e consultada fora da transacao que grava as mensagens.
            historico = list(chat.mensagemchatbot_set.filter(conta=conta).order_by('-criada_em', '-pk').values('conteudo', 'eh_do_bot')[:6]) if chat else []
            historico = [{'role': 'assistant' if item['eh_do_bot'] else 'user', 'content': item['conteudo']} for item in reversed(historico)]
            try:
                resposta = responder_pergunta(conteudo, recebida_em=agora, historico=historico)
            except Exception as falha:
                logger.warning("Consulta RAG indisponivel (%s).", type(falha).__name__)
                resposta = {"status": "erro", "conclusao": _("Não consegui consultar os documentos agora. Tente novamente em instantes."), "limite": _("Nenhuma regra foi confirmada nesta tentativa."), "citacoes": [], "encaminhar_humano": False}
            chat = _salvar_mensagens(conta, chat, conteudo, resposta, agora)
            query = {'aba': visitante.aba} if visitante else None
            url = reverse('chat', args=[chat.pk], query=query)
            if request.headers.get('Accept') == 'application/json':
                mensagens = chat.mensagemchatbot_set.filter(conta=conta).order_by('criada_em', 'pk')
                html = render_to_string('pages/mensagens.html', {
                    'mensagens': mensagens, 'conta': conta, 'visitante': visitante, **_datas_conversa(),
                }, request=request)
                numero = chats.filter(pk__lte=chat.pk).count()
                return JsonResponse({'mensagens': html, 'url': url, 'numero': numero, 'titulo': chat.titulo or _('Chat %(numero)s') % {'numero': numero}, 'configuracoes_url': reverse('configuracoes_chat', args=[chat.pk], query=query)})
            return redirect(url)

    mensagens = (
        chat.mensagemchatbot_set.filter(conta=conta).order_by('criada_em', 'pk')
        if chat and not configuracoes_abertas else ()
    )
    lista_chats = list(chats.order_by('pk'))
    numeros_dos_chats = {item.pk: numero for numero, item in enumerate(lista_chats, 1)}
    return render(request, 'pages/index.html', {
        'conta': conta,
        'chats': [(item.pk, item.titulo or _('Chat %(numero)s') % {'numero': numeros_dos_chats[item.pk]}) for item in reversed(lista_chats)],
        'chat_id': chat_id,
        'numero_chat_atual': numeros_dos_chats.get(chat_id),
        'titulo_chat_atual': chat.titulo or _('Chat %(numero)s') % {'numero': numeros_dos_chats.get(chat_id)} if chat else '',
        'mensagens': mensagens,
        'visitante': visitante,
        'erro': erro,
        'limite_mensagem': LIMITE_MENSAGEM,
        'configuracoes_abertas': configuracoes_abertas,
        **_datas_conversa(),
    }, status=400 if erro else 200)


@require_safe
def configuracoes(request, chat_id=None):
    return index(request, chat_id, configuracoes_abertas=True)


@transaction.atomic
def _salvar_mensagens(conta, chat, conteudo, resposta, recebida_em):
    if chat is None:
        chat = Chat.objects.create(conta=conta)
    # O primeiro cumprimento não define o tema; a primeira pergunta define um título fixo.
    if not chat.titulo and resposta.get('status') != 'conversa':
        Chat.objects.filter(pk=chat.pk, conta=conta, titulo='').update(titulo=Chat.gerar_titulo(conteudo))
        chat.refresh_from_db(fields=['titulo'])
    MensagemChatBot.objects.create(
        chat=chat, conta=conta, conteudo=conteudo, eh_do_bot=False, criada_em=recebida_em,
    )
    MensagemChatBot.objects.create(
        chat=chat, conta=conta, conteudo=resposta['conclusao'], eh_do_bot=True, resposta_rag=resposta,
    )
    return chat


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def suporte(request, conversa_id=None, *, configuracoes_abertas=False):
    agora = timezone.now()
    json = request.headers.get('Accept') == 'application/json'
    if json and request.method == 'GET':
        # Consultas periódicas só leem a sessão existente e não renovam o identificador da página.
        if request.user.is_authenticated:
            conta, visitante = _conta_do_usuario(request.user), None
        else:
            visitante = Visitante.objects.select_related('conta').filter(
                sessao=request.session.get(SESSAO_VISITANTE), aba=_ler_uuid(request.GET.get('aba', '')),
                expira_em__gt=agora,
            ).first()
            conta = visitante.conta if visitante else None
    else:
        limpar_visitantes_expirados(agora)
        conta, visitante = _conta_do_chat(request, agora)
    atendente = request.user.has_perm(PERMISSAO_SUPORTE)
    contexto = {
        'conta': conta,
        'visitante': visitante,
        'atendente': atendente,
        'configuracoes_abertas': configuracoes_abertas,
        'limite_mensagem': LIMITE_MENSAGEM,
    }
    if conta is None:
        if json:
            return HttpResponseGone()
        if request.method == 'POST':
            return HttpResponseBadRequest()
        return render(request, 'pages/suporte.html', contexto)

    conversas = Conversas.objects.select_related('conta')
    if atendente:
        atendentes = get_user_model().objects.with_perm(PERMISSAO_SUPORTE)
        conversas = conversas.filter(
            Q(conta__visitante__isnull=True) | Q(conta__visitante__expira_em__gt=agora),
        ).exclude(conta__usuario_django__in=atendentes).order_by('conta__nome', 'conta_id', '-pk')
    else:
        conversas = conversas.filter(conta=conta).order_by('-pk')

    conversa = get_object_or_404(conversas, pk=conversa_id) if conversa_id is not None else None
    conteudo = erro = ''
    if request.method == 'POST':
        if atendente and conversa is None:
            return HttpResponseBadRequest()
        conteudo = request.POST.get('mensagem', '').strip()
        if not 1 <= len(conteudo) <= LIMITE_MENSAGEM:
            erro = _('Digite uma mensagem com até 8.000 caracteres.')
        else:
            with transaction.atomic():
                if conversa is None:
                    titulo = ' '.join(conteudo.split())
                    if len(titulo) > LIMITE_TITULO_SUPORTE:
                        titulo = titulo[:LIMITE_TITULO_SUPORTE - 1].rstrip() + '…'
                    conversa = Conversas.objects.create(conta=conta, assunto=titulo)
                MensagemConversas.objects.create(
                    conversa=conversa, conta=conta, conteudo=conteudo, eh_do_usuario=not atendente,
                )
            if not json:
                query = {'aba': visitante.aba} if visitante else None
                return redirect(reverse('conversa_suporte', args=[conversa.pk], query=query))

    contexto.update({
        'conversas': conversas,
        'conversa': conversa,
        'mensagens': conversa.mensagemconversas_set.order_by('criada_em', 'pk') if conversa else (),
        'conteudo': conteudo,
        'erro': erro,
        **_datas_conversa(),
    })
    if json:
        if erro:
            return JsonResponse({'erro': erro}, status=400)
        return JsonResponse({
            'atendimentos': render_to_string('pages/suporte_atendimentos.html', contexto, request=request),
            'mensagens': render_to_string('pages/suporte_mensagens.html', contexto, request=request) if conversa else '',
        })
    return render(request, 'pages/suporte.html', contexto, status=400 if erro else 200)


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
    nome = _(NOME_VISITANTE)
    foto = None
    if request.user.is_authenticated:
        nome = request.user.get_full_name() or request.user.get_username()
        conta = Usuario.objects.filter(usuario_django=request.user).first()
        if conta:
            nome = conta.nome.strip() or nome
            foto = conta.imagem

    return HttpResponse(gerar_avatar(nome, foto), content_type='image/png')
