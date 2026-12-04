from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.management.base import BaseCommand, CommandError
from ChatBot.models import EventoSeguranca
from ChatBot.services.triagem import ACOES, LOCAIS, TriagemIndisponivel, triar_alerta


class Command(BaseCommand):
    help = "Gera ou consulta a triagem de um alerta, com operador autorizado."

    def add_arguments(self, parser):
        parser.add_argument('evento', type=int)
        parser.add_argument('--usuario', type=int, required=True)
        parser.add_argument('--usar-api', action='store_true')

    def handle(self, *args, **options):
        if not options['usar_api']:
            raise CommandError('Use --usar-api para autorizar a geração, que pode consumir a API.')
        usuario = get_user_model().objects.filter(pk=options['usuario']).first()
        try:
            triagem = triar_alerta(options['evento'], usuario)
        except (EventoSeguranca.DoesNotExist, PermissionDenied, TriagemIndisponivel, ValueError):
            raise CommandError('Alerta indisponível, operador sem permissão ou triagem ainda não liberada.') from None
        analise = triagem.analise
        self.stdout.write(analise['titulo'] + '\n' + analise['resumo'])
        self.stdout.write('Onde investigar: ' + '; '.join(LOCAIS[local] for local in analise['onde_investigar']))
        self.stdout.write('Ação sugerida: ' + ACOES[analise['acao_imediata']])
        self.stdout.write('Limitações: ' + analise['limitacoes'])
