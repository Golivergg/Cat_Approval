"""Verificações locais de implantação; não consultam a API nem o banco."""
from pathlib import Path
from django.conf import settings
from django.core.checks import Error, Tags, Warning, register


@register(Tags.security, deploy=True)
def verificar_producao(app_configs, **kwargs):
    if settings.DEBUG:
        return []
    avisos = []
    banco = settings.DATABASES["default"]
    if banco["ENGINE"].endswith("sqlite3"):
        avisos.append(Warning("SQLite não foi validado para carga concorrente de produção.", hint="Use PostgreSQL/MySQL para múltiplos acessos; timeout não aumenta capacidade. Não coloque SQLite em filesystem de rede.", id="catapproval.W001"))
    avisos.append(Warning("Chroma embutido exige disco persistente e um único processo que utilize o índice.", hint="Não execute indexação por terminal junto do servidor. Não inicie HTTP Chroma nem exponha data/. Os avisos de dependências e a capacidade precisam ser revistos no destino.", id="catapproval.W002"))
    publico = Path(settings.STATIC_ROOT).resolve()
    privados = [settings.BASE_DIR / ".env", settings.BASE_DIR / "documentos", settings.BASE_DIR / "data"]
    if banco["ENGINE"].endswith("sqlite3"):
        privados.append(Path(banco["NAME"]))
    if any(p.resolve().is_relative_to(publico) or publico.is_relative_to(p.resolve()) for p in privados):
        avisos.append(Error("STATIC_ROOT se sobrepõe a arquivos privados.", hint="Escolha uma pasta exclusiva para arquivos estáticos públicos.", id="catapproval.E001"))
    return avisos
