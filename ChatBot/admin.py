from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from django.utils.html import format_html, format_html_join

# Register your models here.

from .models import EventoSeguranca
from .services.triagem import ACOES, LOCAIS, TriagemIndisponivel, triar_alerta


@admin.register(EventoSeguranca)
class EventoSegurancaAdmin(admin.ModelAdmin):
    list_display = ('criado_em', 'tipo', 'nivel', 'rota', 'status_http', 'usuario_id', 'contagem', 'destinos', 'escopo', 'estado_triagem')
    list_filter = ('alerta', 'tipo', 'nivel', 'rota')
    search_fields = ('origem_ref', 'alvo_ref')
    readonly_fields = tuple(campo.name for campo in EventoSeguranca._meta.fields) + ('triagem_ia',)
    date_hierarchy = 'criado_em'
    actions = ['gerar_triagem']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


    def get_queryset(self, request):
        return super().get_queryset(request).select_related('triagem')

    def has_triagem_permission(self, request):
        return request.user.has_perms(['ChatBot.view_eventoseguranca', 'ChatBot.gerar_triagem_seguranca'])

    @admin.action(description='Gerar triagem com IA para um alerta (usa a API)', permissions=['triagem'])
    def gerar_triagem(self, request, queryset):
        if not self.has_triagem_permission(request):
            raise PermissionDenied
        selecionados = list(queryset[:2])
        if len(selecionados) != 1 or not selecionados[0].alerta:
            self.message_user(request, 'Selecione exatamente um alerta de segurança.', messages.WARNING)
            return
        try:
            triar_alerta(selecionados[0].pk, request.user)
        except (TriagemIndisponivel, ValueError):
            self.message_user(request, 'Não foi possível gerar agora. Verifique a triagem do evento e aguarde antes de tentar novamente.', messages.WARNING)
            return
        self.message_user(request, 'Triagem disponível no detalhe do evento. As ações são sugestões para revisão humana.', messages.SUCCESS)

    @admin.display(description='Triagem')
    def estado_triagem(self, obj):
        triagem = getattr(obj, 'triagem', None)
        return triagem.status if triagem else 'Não gerada'

    @admin.display(description='Triagem com IA')
    def triagem_ia(self, obj):
        triagem = getattr(obj, 'triagem', None)
        if not triagem:
            return 'Selecione este alerta na lista e use a ação de gerar triagem com IA.'
        if triagem.status != 'concluida':
            return 'Triagem em andamento.' if triagem.status == 'pendente' else 'Triagem não concluída; tente novamente após o intervalo.'
        analise = triagem.analise
        locais = format_html_join('', '<li>{}</li>', ((LOCAIS[local],) for local in analise['onde_investigar']))
        evidencias = format_html_join(' · ', '<a href="{}">Evento {}</a>', ((reverse('admin:ChatBot_eventoseguranca_change', args=[identifier]), identifier) for identifier in analise['eventos']))
        aviso = 'A contagem do alerta mudou desde esta triagem; uma nova análise pode ser necessária.' if triagem.entrada.get('alerta', {}).get('contagem') != obj.contagem else ''
        metadados = format_html('<p><small>Gerada em {} · modelo {} · {} eventos na amostra. Revisão humana necessária.</small></p>', triagem.gerada_em.isoformat() if triagem.gerada_em else '', triagem.modelo, len(triagem.entrada.get('amostra', [])))
        return format_html('{}<p><strong>{}</strong></p><p>{}</p><p>Prioridade sugerida: {}</p><p><strong>Onde investigar</strong></p><ul>{}</ul><p><strong>Ação sugerida:</strong> {}</p><p><strong>Limitações:</strong> {}</p><p>Evidências: {}</p><p>{}</p>', metadados, analise['titulo'], analise['resumo'], analise['prioridade'], locais, ACOES[analise['acao_imediata']], analise['limitacoes'], evidencias, aviso)
