from pathlib import Path
from datetime import date,timedelta
import json,hashlib,zipfile
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/CAT_ECONOMY'
QA=ROOT/'tmp/pdfs/cat_qa'
def business(start,n):
    d=date.fromisoformat(start)
    while n:
        d+=timedelta(days=1)
        if d.weekday()<5:n-=1
    return d.isoformat()
cases=[('2026-10-21',5,'2026-10-28'),('2026-10-22',10,'2026-11-05'),('2026-11-02',10,'2026-11-16'),('2026-11-03',7,'2026-11-12'),('2026-11-11',3,'2026-11-16'),('2026-11-12',2,'2026-11-16')]
for start,n,end in cases: assert business(start,n)==end
report=json.loads((QA/'verificacao_estrutural.json').read_text(encoding='utf-8'))
report.update({'revisao_visual':'Imagens renderizadas com PDFium; inspeção de todas as páginas do principal por pranchas, páginas ampliadas de texto, sumário e errata, capas históricas, caderno das cinco erratas e guia. Ajustados espaçamento do sumário e separação tipográfica de subtítulos e parágrafos.','calculos_de_prazos_verificados':len(cases),'verificacao_de_conteudo':'Carência histórica de 60 dias e atual de 30 dias; cinco mudanças com valores e transições distintos; fórmula de aquisição e lacunas intencionais conferidas.'})
(OUT/'04_documentacao/verificacao_do_conjunto.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
manifestfile=OUT/'04_documentacao/manifesto_documental.json'
manifest=json.loads(manifestfile.read_text(encoding='utf-8'))
manifest['arquivos']=[]
for f in sorted(OUT.rglob('*')):
    if f.is_file() and f!=manifestfile:
        manifest['arquivos'].append({'caminho':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
manifestfile.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
archive=ROOT/'output/CAT_ECONOMY_material_completo.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,Path('CAT_ECONOMY')/f.relative_to(OUT))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    count=len(z.namelist())
for item in manifest['arquivos']:
    assert hashlib.sha256((OUT/item['caminho']).read_bytes()).hexdigest()==item['sha256']
print(json.dumps({'zip':str(archive),'arquivos':count,'tamanho_bytes':archive.stat().st_size,'pdfs':len(list(OUT.rglob('*.pdf'))),'paginas_pdf':sum(len(PdfReader(f).pages) for f in OUT.rglob('*.pdf')),'verificacao':'OK'},ensure_ascii=False))
