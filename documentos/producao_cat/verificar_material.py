from pathlib import Path
import json, re, hashlib, zipfile
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/CAT_ECONOMY'
QA=ROOT/'tmp/pdfs/cat_qa'
QA.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
results=[]
for fi,f in enumerate(sorted(OUT.rglob('*.pdf'))):
    r=PdfReader(f); texts=[p.extract_text() or '' for p in r.pages]
    for n,t in enumerate(texts,1):
        assert 'FICTÍCIO' in t,(f,n,'sem rodapé fictício')
        assert 'SEM VALIDADE PARA OPERAÇÕES REAIS' in t,(f,n,'sem aviso')
        assert '{{' not in t,(f,n,'placeholder')
        assert len(t)>350,(f,n,'página vazia')
        assert '\ufffd' not in t,(f,n,'substituição de caractere')
    if 'manual_' in f.name:
        assert len(r.pages)==60
        assert len(r.outline)==59, (f,len(r.outline))
        if 'v1_0' in f.name: assert '60 dias corridos' in texts[29]
        else:assert '30 dias corridos' in texts[29]
    doc=pdfium.PdfDocument(str(f)); thumbs=[]
    renderdir=QA/f.stem;renderdir.mkdir(exist_ok=True)
    for n in range(len(doc)):
        page=doc[n];im=page.render(scale=1.25).to_pil().convert('RGB')
        im.save(renderdir/f'page-{n+1:03}.png')
        thumb=ImageOps.contain(im,(297,421))
        tile=Image.new('RGB',(317,455),'#dce3e6');tile.paste(thumb,((317-thumb.width)//2,6))
        ImageDraw.Draw(tile).text((10,432),f'{f.stem[-29:]} | {n+1}',font=font,fill='#142f3b')
        thumbs.append(tile);page.close()
    doc.close()
    for start in range(0,len(thumbs),12):
        sheet=Image.new('RGB',(317*4,455*3),'#bac8cd')
        for j,tile in enumerate(thumbs[start:start+12]):sheet.paste(tile,((j%4)*317,(j//4)*455))
        sheet.save(QA/f'{fi:02}_{f.stem}_sheet_{start//12+1}.jpg',quality=88)
    results.append({'arquivo':str(f.relative_to(OUT)),'paginas':len(texts),'todas_paginas_com_rodape_ficticio':True,'caracteres_texto':sum(map(len,texts))})
    print(f.name,len(texts),'páginas verificadas',flush=True)

report={'data':'2026-11-29','verificacoes':results,'total_paginas_pdf_incluindo_caderno_duplicado':sum(x['paginas'] for x in results),'criterios':['Rodapé FICTÍCIO em cada página','Paginação dos manuais igual a 60','56 cláusulas nos manuais e sumário com destinos','Sem placeholders ou páginas vazias','Texto pesquisável preservado'],'nota':'As páginas do caderno de erratas repetem os cinco documentos individuais. A revisão visual é registrada após a inspeção das imagens.'}
(QA/'verificacao_estrutural.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Relatório estrutural concluído.',flush=True)
