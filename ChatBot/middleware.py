from datetime import UTC, datetime

from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from django.utils.crypto import salted_hmac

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
            'Muitas tentativas. Tente novamente em alguns minutos.',
            status=429,
            content_type='text/plain; charset=utf-8',
            headers={'Retry-After': str(espera), 'Cache-Control': 'no-store'},
        )
