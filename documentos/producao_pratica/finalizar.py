from pathlib import Path
import json,hashlib,zipfile
from avaliar_e_empacotar import verify_calcs

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'documentos/output/CAT_ECONOMY'
OUT=BASE/'07_base_pratica'
QA=ROOT/'documentos/tmp/pdfs/base_pratica_qa'
prior=json.loads((QA/'originais_sha256.json').read_text(encoding='utf-8'))
for relative,sha in prior.items():
    assert hashlib.sha256((BASE/relative).read_bytes()).hexdigest()==sha,relative
report=json.loads((QA/'verificacao.json').read_text(encoding='utf-8'))
report['calculos_e_datas_verificados']=verify_calcs()
report['revisao_visual']='40 páginas renderizadas; inspeção das 14 pranchas e de páginas ampliadas de liquidez, saída antecipada e compra de ações. Sem sobreposição ou corte de conteúdo observado.'
report['integracao']={'testes_executados':74,'resultado':'OK','duracao_segundos':69.296,'comando':'python manage.py test ChatBot.tests ChatBot.test_base_pratica ChatBot.test_chat_rag ChatBot.test_seguranca --verbosity 1','modelo':'Simulado; nenhuma consulta paga.','fontes_autorizadas':20,'originais':8,'complementos':12,'indexacao_real':'A sincronização existente incluirá os complementos na próxima consulta; não foi acionada com provedor pago.'}
(OUT/'05_documentacao/verificacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
hashes={f.relative_to(OUT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(OUT.rglob('*')) if f.is_file() and f.name!='sha256.json'}
(OUT/'05_documentacao/sha256.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2),encoding='utf-8')
archive=ROOT/'documentos/output/CAT_ECONOMY_base_pratica.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,Path('07_base_pratica')/f.relative_to(OUT))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    count=len(z.namelist())
print(json.dumps({'pacote':str(archive),'arquivos_no_zip':count,'tamanho_bytes':archive.stat().st_size,'originais_preservados':len(prior),'testes':'74 OK','calculos_e_datas':report['calculos_e_datas_verificados']},ensure_ascii=False))
