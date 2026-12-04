from datetime import UTC, datetime
from ipaddress import IPv6Address, ip_address

from django.conf import settings
from django.db.models import F
from django.http import HttpResponse, HttpResponseNotFound
from django.middleware.locale import LocaleMiddleware
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import activate, gettext as _

from .models import LimiteAutenticacao


JANELA_SEGUNDOS = 600
LIMITES = {
    'login': (40, 'email', 10),
    'registro': (10, None, None),
    'admin:login': (40, 'username', 10),
}


def _registrar_tentativa(rota, tipo, valor, expira_em, limite):
    chave = salted_hmac(
        'cat-approval.auth-limit',
        f'{rota}:{tipo}:{valor}:{expira_em.timestamp():.0f}',
        algorithm='sha256',
    ).hexdigest()
    _, criada = LimiteAutenticacao.objects.get_or_create(
        chave=chave, defaults={'expira_em': expira_em},
    )
    if criada:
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
        LimiteAutenticacao.objects.filter(expira_em__lte=agora).delete()

        ip = request.META.get('REMOTE_ADDR', '')
        permitida = _registrar_tentativa(rota, 'ip', ip, expira_em, limite_ip)
        if permitida and campo:
            identificador = request.POST.get(campo, '').strip().casefold()
            if identificador and len(identificador) <= 254:
                permitida = _registrar_tentativa(
                    rota, 'conta', identificador, expira_em, limite_conta,
                )
        if permitida:
            return None

        return HttpResponse(
            _('Muitas tentativas. Tente novamente em alguns minutos.'),
            status=429,
            content_type='text/plain; charset=utf-8',
            headers={'Retry-After': str(espera), 'Cache-Control': 'no-store'},
        )
