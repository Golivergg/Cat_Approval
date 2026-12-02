from datetime import timedelta
from hashlib import sha256
from io import BytesIO
from threading import Timer
from unicodedata import normalize
from uuid import UUID, uuid4

from django.db import connection, transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_http_methods
from PIL import Image, ImageDraw, ImageFont, ImageOps

from .models import Chat, MensagemChatBot, Usuario, Visitante


PRAZO_VISITANTE = timedelta(minutes=15)
PRAZO_FECHAR_ABA = timedelta(seconds=20)
CORES_AVATAR = (
    '#1565C0', '#2E7D32', '#6A1B9A', '#AD1457',
    '#00695C', '#C62828', '#455A64', '#BF360C',
)


def _limpar_visitantes_expirados(agora):
    Usuario.objects.filter(visitante__expira_em__lte=agora).delete()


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


def _uuid(valor):
    try:
        return UUID(valor)
    except (ValueError, TypeError):
        return None


@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def index(request, chat_id=None):
    agora = timezone.now()
    _limpar_visitantes_expirados(agora)
    visitante = None
    aba = None

    if request.user.is_authenticated:
        conta, _ = Usuario.objects.get_or_create(
            usuario_django=request.user,
            defaults={
                'nome': request.user.get_full_name() or request.user.get_username(),
                'email': request.user.email,
            },
        )
    else:
        sessao = request.session.setdefault('chat_visitante', uuid4().hex)
        aba = _uuid(request.GET.get('aba', ''))
        if aba is None:
            if request.method == 'POST':
                return HttpResponse(status=400)
            return render(request, 'pages/index.html')

        visitante, _ = Visitante.objects.get_or_create(
            sessao=sessao,
            aba=aba,
            defaults={
                'conta': lambda: Usuario.objects.create(nome='Visitante'),
                'pagina': uuid4(),
                'expira_em': agora + PRAZO_VISITANTE,
            },
        )
        if request.method != 'POST':
            visitante.pagina = uuid4()
        visitante.expira_em = agora + PRAZO_VISITANTE
        visitante.save(update_fields=['pagina', 'expira_em'])
        conta = visitante.conta

    chats = Chat.objects.filter(conta=conta).order_by('-pk')
    chat = get_object_or_404(chats, pk=chat_id) if chat_id is not None else None
    mensagens = MensagemChatBot.objects.none()
    if chat is not None:
        mensagens = chat.mensagemchatbot_set.filter(conta=conta).order_by('criada_em', 'pk')

    erro = ''
    if request.method == 'POST':
        conteudo = request.POST.get('mensagem', '').strip()
        if conteudo:
            with transaction.atomic():
                if chat is None:
                    chat = Chat.objects.create(conta=conta)
                MensagemChatBot.objects.create(
                    chat=chat, conta=conta, conteudo=conteudo, eh_do_bot=False,
                )
                MensagemChatBot.objects.create(
                    chat=chat, conta=conta, conteudo='Espereeeee', eh_do_bot=True,
                )
            query = {'aba': aba} if aba else None
            return redirect(reverse('chat', args=[chat.pk], query=query))
        erro = 'Digite uma mensagem para enviar.'

    numero_chat_atual = chats.filter(pk__lte=chat.pk).count() if chat else None
    return render(request, 'pages/index.html', {
        'conta': conta,
        'chats': chats,
        'chat_atual': chat,
        'numero_chat_atual': numero_chat_atual,
        'mensagens': mensagens,
        'visitante': visitante,
        'erro': erro,
    }, status=400 if erro else 200)


@require_POST
def atualizar_visitante(request):
    sessao = request.session.get('chat_visitante')
    aba = _uuid(request.POST.get('aba', ''))
    pagina = _uuid(request.POST.get('pagina', ''))
    if not sessao or not aba or not pagina:
        return HttpResponse(status=400)

    agora = timezone.now()
    visitantes = Visitante.objects.filter(
        sessao=sessao, aba=aba, pagina=pagina, expira_em__gt=agora,
    )
    if request.POST.get('fechando') == '1':
        encerrado = visitantes.filter(expira_em__gt=agora + PRAZO_FECHAR_ABA).update(
            expira_em=agora + PRAZO_FECHAR_ABA,
        )
        if encerrado:
            # A mesma aba pode navegar ou recarregar durante este prazo.
            limpeza = Timer(
                PRAZO_FECHAR_ABA.total_seconds(), _limpar_aba_encerrada, (sessao, aba, pagina),
            )
            limpeza.daemon = True
            limpeza.start()
    else:
        atualizado = visitantes.update(expira_em=agora + PRAZO_VISITANTE)
        _limpar_visitantes_expirados(agora)
        if not atualizado:
            return HttpResponse(status=410)
    return HttpResponse(status=204)


def _fonte_avatar(tamanho):
    for arquivo in ('arial.ttf', 'DejaVuSans.ttf', 'Arial.ttf'):
        try:
            return ImageFont.truetype(arquivo, tamanho)
        except OSError:
            continue
    return None


def _avatar_inicial(nome, tamanho):
    nome = normalize('NFC', nome.strip())
    inicial = next((letra.upper()[0] for letra in nome if letra.isalpha()), '?')
    indice = sha256(nome.casefold().encode('utf-8')).digest()[0] % len(CORES_AVATAR)
    imagem = Image.new('RGBA', (tamanho, tamanho), CORES_AVATAR[indice])
    desenho = ImageDraw.Draw(imagem)
    tamanho_fonte = round(tamanho * 0.55)
    fonte = _fonte_avatar(tamanho_fonte)
    if fonte is None:
        fonte = ImageFont.load_default(size=tamanho_fonte)
        inicial = normalize('NFKD', inicial)[0]
    esquerda, topo, direita, base = desenho.textbbox((0, 0), inicial, font=fonte)
    desenho.text(
        ((tamanho - esquerda - direita) / 2, (tamanho - topo - base) / 2),
        inicial, font=fonte, fill='white',
    )
    return imagem


@never_cache
def avatar(request):
    tamanho = 120
    nome = 'Visitante'
    imagem = None
    if request.user.is_authenticated:
        nome = request.user.get_full_name() or request.user.get_username()
        conta = Usuario.objects.filter(usuario_django=request.user).first()
        if conta:
            nome = conta.nome.strip() or nome
            if conta.imagem:
                try:
                    with conta.imagem.open('rb') as arquivo, Image.open(arquivo) as original:
                        imagem = ImageOps.fit(
                            ImageOps.exif_transpose(original), (tamanho, tamanho),
                        ).convert('RGBA')
                except (OSError, Image.DecompressionBombError):
                    imagem = None

    if imagem is None:
        imagem = _avatar_inicial(nome, tamanho)
    mascara = Image.new('L', imagem.size)
    ImageDraw.Draw(mascara).ellipse((0, 0, tamanho - 1, tamanho - 1), fill=255)
    imagem.putalpha(mascara)
    saida = BytesIO()
    imagem.save(saida, format='PNG')
    return HttpResponse(saida.getvalue(), content_type='image/png')
