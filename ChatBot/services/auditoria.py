"""Auditoria de segurança com metadados mínimos e alertas por repetição."""
import logging
from datetime import UTC, datetime, timedelta
from ipaddress import IPv6Address, ip_address

from django.conf import settings
from django.db import transaction
from django.db.models import F, Value
from django.db.models.functions import Greatest
from django.utils import timezone
from django.utils.crypto import salted_hmac

from ChatBot.models import EventoSeguranca


logger = logging.getLogger(__name__)
ROTAS_LOGIN = {'login', 'admin:login'}
ROTAS_RESTRITAS = {'chat', 'configuracoes_chat', 'conversa_suporte'}
METODOS = {'GET', 'POST', 'HEAD', 'PUT', 'PATCH', 'DELETE', 'OPTIONS', 'TRACE'}


def referencia(tipo, valor):
    return salted_hmac('cat-approval.auditoria.' + tipo, str(valor), algorithm='sha256').hexdigest()


def origem_da_requisicao(request):
    # Só usa o endereço entregue pelo servidor, sem confiar em cabeçalhos do cliente.
    try:
        ip = ip_address(request.META.get('REMOTE_ADDR', ''))
        if isinstance(ip, IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        origem = str(ip)
    except ValueError:
        origem = 'desconhecida'
    return referencia('origem', origem)


def classificar_evento(request, response, usuario_antes):
    rota = getattr(getattr(request, 'resolver_match', None), 'view_name', None)
    codigo = response.status_code
    if codigo == 429 and getattr(request, '_auditoria_limite_chave', None):
        return 'requisicao_limitada', request._auditoria_limite_rota
    if getattr(request, '_auditoria_admin_negado', False):
        return 'acesso_negado', 'admin'
    if codigo == 429 and rota in {'login', 'registro', 'admin:login'}:
        return 'autenticacao_limitada', rota
    if codigo in {401, 403}:
        return 'acesso_negado', rota or 'nao_resolvida'
    if codigo == 404:
        if rota in ROTAS_RESTRITAS:
            return 'recurso_indisponivel', rota
        if rota is None:
            return 'rota_inexistente', 'nao_resolvida'
    if request.method == 'POST' and rota in ROTAS_LOGIN:
        if codigo == 200 and not request.user.is_authenticated:
            return 'login_falhou', rota
        if codigo in {302, 303} and not usuario_antes and request.user.is_authenticated:
            return 'login_sucesso', rota
    if request.method == 'POST' and rota == 'logout' and codigo in {200, 302, 303} and usuario_antes:
        return 'logout', rota
    return None


def criar_alerta(evento, tipo, escopo, grupo, inicio, contagem, destinos=0):
    # A chave única impede alertas duplicados na mesma janela, inclusive entre processos.
    chave = referencia('alerta', f'{tipo}:{escopo}:{grupo}:{inicio.isoformat()}')
    alerta, criado = EventoSeguranca.objects.get_or_create(chave_alerta=chave, defaults={'tipo': tipo, 'nivel': 'aviso', 'rota': evento.rota, 'metodo': evento.metodo, 'status_http': evento.status_http, 'usuario_id': evento.usuario_id, 'origem_ref': evento.origem_ref, 'alvo_ref': evento.alvo_ref, 'alerta': True, 'escopo': escopo, 'contagem': contagem, 'destinos': destinos, 'criado_em': evento.criado_em})
    if not criado:
        EventoSeguranca.objects.filter(pk=alerta.pk).update(contagem=Greatest('contagem', Value(contagem)), destinos=Greatest('destinos', Value(destinos)))
    return alerta.pk if criado else None


def detectar_repeticao(evento):
    config = settings.AUDITORIA_SEGURANCA
    segundos = config['JANELA_SEGUNDOS']
    inicio = datetime.fromtimestamp(int(evento.criado_em.timestamp()) // segundos * segundos, tz=UTC)
    base = EventoSeguranca.objects.filter(alerta=False, criado_em__gte=inicio, criado_em__lt=inicio + timedelta(seconds=segundos))
    ids = []
    if evento.tipo == 'login_falhou' or (evento.tipo == 'autenticacao_limitada' and evento.rota in ROTAS_LOGIN):
        falhas = base.filter(tipo__in=['login_falhou', 'autenticacao_limitada'], rota__in=ROTAS_LOGIN)
        grupos = [('origem', evento.origem_ref, falhas.filter(origem_ref=evento.origem_ref))]
        if evento.alvo_ref:
            grupos.append(('alvo', evento.alvo_ref, falhas.filter(alvo_ref=evento.alvo_ref)))
        for escopo, grupo, registros in grupos:
            contagem = registros.count()
            if contagem >= config['LIMITE_LOGIN']:
                ids.append(criar_alerta(evento, 'suspeita_forca_bruta', escopo, grupo, inicio, contagem))
    elif evento.tipo == 'rota_inexistente':
        registros = base.filter(tipo=evento.tipo, origem_ref=evento.origem_ref)
        contagem = registros.count()
        destinos = registros.values('alvo_ref').distinct().count()
        if destinos >= config['LIMITE_ROTAS_DISTINTAS'] or contagem >= config['LIMITE_ROTAS_TOTAL']:
            ids.append(criar_alerta(evento, 'suspeita_varredura', 'origem', evento.origem_ref, inicio, contagem, destinos))
    elif evento.tipo in {'acesso_negado', 'recurso_indisponivel'}:
        registros = base.filter(tipo__in=['acesso_negado', 'recurso_indisponivel'], origem_ref=evento.origem_ref)
        contagem = registros.count()
        if contagem >= config['LIMITE_ACESSOS_NEGADOS']:
            ids.append(criar_alerta(evento, 'suspeita_acessos_repetidos', 'origem', evento.origem_ref, inicio, contagem, registros.values('alvo_ref').distinct().count()))
    return [identifier for identifier in ids if identifier is not None]


def registrar_resposta(request, response, usuario_antes=None):
    classificacao = classificar_evento(request, response, usuario_antes)
    if classificacao is None:
        return
    tipo, rota = classificacao
    alvo = request.path_info
    if tipo == 'login_falhou':
        campo = 'username' if rota == 'admin:login' else 'email'
        identificador = request.POST.get(campo, '').strip().casefold()
        alvo = identificador if 0 < len(identificador) <= 254 else ''
    elif tipo in {'login_sucesso', 'logout', 'autenticacao_limitada'}:
        alvo = ''
    usuario = request.user.pk if request.user.is_authenticated else usuario_antes
    if tipo == 'requisicao_limitada':
        # Agrega bloqueios por quota/janela, evitando uma linha de log por repetição.
        with transaction.atomic():
            evento, criado = EventoSeguranca.objects.get_or_create(chave_alerta=request._auditoria_limite_chave, defaults={'tipo': tipo, 'nivel': 'aviso', 'rota': rota[:120], 'metodo': request.method if request.method in METODOS else 'OUTRO', 'status_http': 429, 'usuario_id': usuario if request._auditoria_limite_escopo == 'ator' else None, 'origem_ref': origem_da_requisicao(request), 'alvo_ref': request._auditoria_limite_alvo if request._auditoria_limite_escopo == 'ator' else '', 'alerta': True, 'escopo': request._auditoria_limite_escopo, 'criado_em': timezone.now()})
            if not criado:
                EventoSeguranca.objects.filter(pk=evento.pk).update(contagem=F('contagem') + 1)
        if criado:
            logger.warning('Novo alerta de limite de requisições (evento=%s).', evento.pk)
        return
    with transaction.atomic():
        evento = EventoSeguranca.objects.create(tipo=tipo, nivel='info' if tipo in {'login_sucesso', 'logout'} else 'aviso', rota=rota[:120], metodo=request.method if request.method in METODOS else 'OUTRO', status_http=response.status_code, usuario_id=usuario, origem_ref=origem_da_requisicao(request), alvo_ref=referencia('alvo', alvo) if alvo else '', criado_em=timezone.now())
        alertas = detectar_repeticao(evento)
    for identifier in alertas:
        logger.warning('Novo alerta de segurança (evento=%s).', identifier)
