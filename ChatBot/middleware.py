import logging

from datetime import UTC, datetime
from ipaddress import IPv6Address, ip_address

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError, transaction
from django.db.models import F
from django.http import HttpResponse, HttpResponseNotFound, JsonResponse
from django.middleware.locale import LocaleMiddleware
from django.urls import Resolver404, resolve
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import activate, gettext as _

from .models import LimiteAutenticacao
from .services.auditoria import origem_da_requisicao, referencia, registrar_resposta


logger = logging.getLogger(__name__)

JANELA_SEGUNDOS = 600
LIMITES = {
    'login': (40, 'email', 10),
    'registro': (10, None, None),
    'admin:login': (40, 'username', 10),
}


def _registrar_tentativa(rota, tipo, valor, expira_em, limite, limpar_antes=None):
    chave = salted_hmac(
        'cat-approval.auth-limit',
        f'{rota}:{tipo}:{valor}:{expira_em.timestamp():.0f}',
        algorithm='sha256',
    ).hexdigest()
    _, criada = LimiteAutenticacao.objects.get_or_create(
        chave=chave, defaults={'expira_em': expira_em},
    )
    if criada:
        if limpar_antes is not None:
            vencidas = list(LimiteAutenticacao.objects.filter(expira_em__lte=limpar_antes).values_list('pk', flat=True)[:100])
            if vencidas:
                LimiteAutenticacao.objects.filter(pk__in=vencidas).delete()
        return True
    return bool(LimiteAutenticacao.objects.filter(
        chave=chave, tentativas__lt=limite,
    ).update(tentativas=F('tentativas') + 1))


class IdiomaMiddleware(LocaleMiddleware):
    def process_request(self, request):
        idioma = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
        request.LANGUAGE_CODE = idioma if idioma in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE
        activate(request.LANGUAGE_CODE)


class AcessoAdminMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        caminho = request.path_info.removeprefix('/')
        if caminho == settings.ADMIN_PATH.rstrip('/') or caminho.startswith(settings.ADMIN_PATH):
            if not self._rede_autorizada(request) or not (request.user.is_active and request.user.is_staff):
                request._auditoria_admin_negado = True
                return HttpResponseNotFound(headers={'Cache-Control': 'no-store'})
        return self.get_response(request)

    @staticmethod
    def _rede_autorizada(request):
        try:
            ip = ip_address(request.META.get('REMOTE_ADDR', ''))
        except ValueError:
            return False
        if isinstance(ip, IPv6Address) and ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        return any(ip in rede for rede in settings.ADMIN_ALLOWED_NETWORKS)


class LimiteAutenticacaoMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        rota = request.resolver_match.view_name
        if request.method != 'POST' or rota not in LIMITES:
            return None

        limite_ip, campo, limite_conta = LIMITES[rota]
        agora = timezone.now()
        segundos = int(agora.timestamp())
        espera = JANELA_SEGUNDOS - segundos % JANELA_SEGUNDOS
        expira_em = datetime.fromtimestamp(segundos + espera, tz=UTC)
        try:
            with transaction.atomic():
                permitida = _registrar_tentativa(rota, 'ip', origem_da_requisicao(request), expira_em, limite_ip, limpar_antes=agora)
                if permitida and campo:
                    identificador = request.POST.get(campo, '').strip().casefold()
                    if identificador and len(identificador) <= 254:
                        permitida = _registrar_tentativa(rota, 'conta', identificador, expira_em, limite_conta)
        except DatabaseError as falha:
            logger.error('Limite de autenticação indisponível (%s).', type(falha).__name__)
            return LimiteRequisicoesMiddleware._resposta(request, 503, 5, _('Serviço temporariamente indisponível. Tente novamente em instantes.'))
        if permitida:
            return None

        return HttpResponse(
            _('Muitas tentativas. Tente novamente em alguns minutos.'),
            status=429,
            content_type='text/plain; charset=utf-8',
            headers={'Retry-After': str(espera), 'Cache-Control': 'no-store'},
        )


class AuditoriaSegurancaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario_antes = request.user.pk if request.user.is_authenticated else None
        response = self.get_response(request)
        try:
            registrar_resposta(request, response, usuario_antes)
        except DatabaseError as falha:
            # A falha de auditoria não libera acessos nem divulga o erro ao cliente.
            logger.error('Auditoria de segurança indisponível (%s).', type(falha).__name__)
        return response


class LimiteRequisicoesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.limites = settings.LIMITES_PUBLICOS
        obrigatorios = {'geral', 'chat', 'chat_continuo', 'suporte_envio', 'suporte_leitura', 'presenca', 'idioma', 'avatar'}
        if set(self.limites) != obrigatorios or any(not isinstance(valores, (tuple, list)) or len(valores) != 3 or any(type(n) is not int or n <= 0 for n in valores) or valores[0] > 86400 for valores in self.limites.values()):
            raise ImproperlyConfigured('LIMITES_PUBLICOS precisa conter janela, limite por origem e limite por ator, todos positivos.')

    def __call__(self, request):
        bloqueio = self._verificar(request, ['geral'])
        return bloqueio if bloqueio is not None else self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        rota = request.resolver_match.view_name
        grupos = []
        if request.method == 'POST' and rota in {'index', 'chat'}:
            grupos = ['chat', 'chat_continuo']
        elif rota in {'suporte', 'conversa_suporte'}:
            grupos = ['suporte_envio'] if request.method == 'POST' else ['suporte_leitura']
        elif rota == 'atualizar_visitante':
            grupos = ['presenca']
        elif request.method == 'POST' and rota == 'set_language':
            grupos = ['idioma']
        elif rota == 'avatar':
            grupos = ['avatar']
        return self._verificar(request, grupos) if grupos else None

    def _verificar(self, request, grupos):
        # Os contadores vivem no banco e usam atualização atômica, não memória local.
        agora = timezone.now()
        origem = origem_da_requisicao(request)
        ator = f'usuario:{request.user.pk}' if request.user.is_authenticated else (f'sessao:{request.session.session_key}' if request.session.session_key else None)
        bloqueios = []
        try:
            with transaction.atomic():
                for grupo in grupos:
                    janela, limite_origem, limite_ator = self.limites[grupo]
                    segundos = int(agora.timestamp())
                    espera = janela - segundos % janela
                    expira_em = datetime.fromtimestamp(segundos + espera, tz=UTC)
                    identidades = [('origem', origem, limite_origem)]
                    if ator:
                        identidades.append(('ator', ator, limite_ator))
                    for escopo, identidade, limite in identidades:
                        permitida = _registrar_tentativa('requisicoes:' + grupo, escopo, identidade, expira_em, limite, limpar_antes=agora if grupo == 'geral' and escopo == 'origem' else None)
                        if not permitida:
                            bloqueios.append((espera, grupo, escopo, identidade, expira_em))
        except DatabaseError as falha:
            # Sem verificar a quota, não executa o endpoint nem chama a LLM.
            logger.error('Limite de requisições indisponível (%s).', type(falha).__name__)
            return self._resposta(request, 503, 5, _('Não consegui consultar os documentos agora. Tente novamente em instantes.'))
        if not bloqueios:
            return None
        espera, grupo, escopo, identidade, expira_em = max(bloqueios, key=lambda item: item[0])
        request._auditoria_limite_chave = referencia('limite', f'{grupo}:{escopo}:{identidade}:{expira_em.isoformat()}')
        request._auditoria_limite_escopo = escopo
        request._auditoria_limite_alvo = referencia('ator', ator) if ator else ''
        try:
            request._auditoria_limite_rota = resolve(request.path_info).view_name
        except Resolver404:
            request._auditoria_limite_rota = 'nao_resolvida'
        return self._resposta(request, 429, espera, _('Muitas tentativas. Tente novamente em alguns minutos.'))

    @staticmethod
    def _resposta(request, status, espera, mensagem):
        headers = {'Retry-After': str(espera), 'Cache-Control': 'no-store'}
        if request.headers.get('Accept') == 'application/json':
            return JsonResponse({'erro': mensagem, 'tentar_em': espera}, status=status, headers=headers)
        return HttpResponse(f'{mensagem} ({espera} s)', status=status, content_type='text/plain; charset=utf-8', headers=headers)
