from pathlib import Path
import hashlib, json, re, zipfile
from xml.sax.saxutils import escape
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING
from datetime import date,timedelta
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from pypdf import PdfReader,PdfWriter
from conteudo import DOCS,DATE

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'documentos/output/CAT_ECONOMY'
OUT=BASE/'07_base_pratica'
QA=ROOT/'documentos/tmp/pdfs/base_pratica_qa'
for d in ['01_documentos','02_fontes_editaveis','03_avaliacao_nao_indexar','04_distratores_nao_indexar','05_documentacao']:
    (OUT/d).mkdir(parents=True,exist_ok=True)
QA.mkdir(parents=True,exist_ok=True)
snapshot=QA/'originais_sha256.json'
if not snapshot.exists():
    snapshot.write_text(json.dumps({f.relative_to(BASE).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in BASE.rglob('*') if f.is_file() and not f.is_relative_to(OUT)},indent=2),encoding='utf-8')
for name,filename in [('CAT','arial.ttf'),('CATB','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/filename)))
pdfmetrics.registerFontFamily('CAT',normal='CAT',bold='CATB')
W,H=A4;M=43;WIDTH=W-2*M
NAVY=colors.HexColor('#142F3B');TEAL=colors.HexColor('#167A72');PALE=colors.HexColor('#EDF5F4');INK=colors.HexColor('#20343F');GRAY=colors.HexColor('#536974');SAND=colors.HexColor('#DAC8A8');RED=colors.HexColor('#A63F3F')
S={
 'body':ParagraphStyle('body',fontName='CAT',fontSize=10.5,leading=14.8,textColor=INK),
 'title':ParagraphStyle('title',fontName='CATB',fontSize=22,leading=26,textColor=NAVY),
 'question':ParagraphStyle('question',fontName='CATB',fontSize=12,leading=16,textColor=TEAL),
 'small':ParagraphStyle('small',fontName='CAT',fontSize=8.3,leading=11,textColor=GRAY),
 'cell':ParagraphStyle('cell',fontName='CAT',fontSize=9,leading=12,textColor=INK),
 'cellh':ParagraphStyle('cellh',fontName='CATB',fontSize=9,leading=12,textColor=colors.white),
 'answer':ParagraphStyle('answer',fontName='CATB',fontSize=10.5,leading=14.5,textColor=NAVY),
}
LAYOUT=[]
def money(value):
    return 'R$ '+f'{Decimal(str(value)).quantize(Decimal(".01"),rounding=ROUND_HALF_UP):,.2f}'.replace(',','X').replace('.',',').replace('X','.')
def pp(text,style='body'):return Paragraph(escape(str(text)),S[style])

class Renderer:
    def __init__(self,doc,path):
        self.doc=doc;self.path=path;self.c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1);self.y=0
        self.c.setTitle(doc['title']+' | '+doc['id']+' | FICTÍCIO');self.c.setAuthor('CAT ECONOMY | cenário fictício');self.c.setSubject('Linha Cotidiano | edição 1.0 | 03/12/2026 | conteúdo sintético')
    def start(self,n,p):
        c=self.c
        if n:c.showPage()
        c.setFillColor(NAVY);c.rect(0,H-80,W,80,stroke=0,fill=1)
        c.setFillColor(TEAL);c.roundRect(M,H-52,24,24,4,stroke=0,fill=1)
        c.setStrokeColor(colors.white);c.setLineWidth(1.7);q=c.beginPath();q.moveTo(M+18,H-34);q.lineTo(M+10,H-34);q.lineTo(M+7,H-40);q.lineTo(M+10,H-46);q.lineTo(M+18,H-46);c.drawPath(q)
        c.setFillColor(colors.white);c.setFont('CATB',14);c.drawString(M+35,H-43,'CAT ECONOMY')
        c.setFont('CAT',8);c.setFillColor(SAND);c.drawRightString(W-M,H-33,self.doc['id']+' | Edição 1.0');c.drawRightString(W-M,H-47,'Publicação e vigência: 03/12/2026')
        c.setFont('CAT',8.5);c.setFillColor(colors.white);c.drawString(M,H-66,self.doc['subtitle'])
        c.setFillColor(NAVY);c.rect(0,0,W,57,stroke=0,fill=1)
        c.setFillColor(colors.white);c.setFont('CATB',8.5);c.drawString(M,35,'FICTÍCIO | SIMULAÇÃO SEM MOVIMENTAÇÃO DE DINHEIRO REAL')
        c.setFillColor(SAND);c.setFont('CAT',7.8);c.drawString(M,20,self.doc['id']+' v1.0 | 03/12/2026');c.drawRightString(W-M,20,f'{n+1:02} / {len(self.doc["pages"]):02}')
        clause=f'1.{n+1}';marker=f'{n+1:02} | LINHA COTIDIANO | CLÁUSULA {clause}'
        c.setFillColor(TEAL);c.setFont('CATB',8.2);c.drawString(M,H-104,marker)
        c.bookmarkPage(clause);c.addOutlineEntry(clause+' '+p['title'],clause,0,False)
        self.y=H-120;self.add(p['title'],'title',10);self.add(p['question'],'question',12)
    def add(self,text,style='body',gap=9):
        para=pp(text,style);_,height=para.wrap(WIDTH,1000)
        if self.y-height<76:raise ValueError(f'Overflow {self.doc["id"]}: {text[:55]} y={self.y} h={height}')
        para.drawOn(self.c,M,self.y-height);self.y-=height+gap
    def table(self,p):
        if not p.get('rows'):return
        rows=[p['columns']]+p['rows'];n=len(rows[0])
        ratios={2:[.42,.58],3:[.34,.33,.33],4:[.30,.23,.23,.24]}[n]
        data=[[pp(v,'cellh' if i==0 else 'cell') for v in r] for i,r in enumerate(rows)]
        t=Table(data,colWidths=[WIDTH*r for r in ratios]);commands=[('GRID',(0,0),(-1,-1),.4,colors.HexColor('#D7E2E3')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]
        for r in range(1,len(rows)):
            if r%2:commands.append(('BACKGROUND',(0,r),(-1,r),PALE))
        t.setStyle(TableStyle(commands));_,height=t.wrap(WIDTH,1000)
        if self.y-height<76:raise ValueError(f'Table overflow {self.doc["id"]} y={self.y} h={height}')
        t.drawOn(self.c,M,self.y-height);self.y-=height+13
    def steps(self,steps):
        if not steps:return
        c=self.c;col=(WIDTH-15)/len(steps);base=self.y
        height=58
        for i,step in enumerate(steps):
            x=M+i*col;c.setFillColor(TEAL);c.circle(x+9,base-12,8,stroke=0,fill=1)
            c.setFillColor(colors.white);c.setFont('CATB',8);c.drawCentredString(x+9,base-15,str(i+1))
            t=pp(step,'small');_,h=t.wrap(col-18,100);t.drawOn(c,x+1,base-29-h);height=max(height,h+35)
            if i<len(steps)-1:c.setStrokeColor(colors.HexColor('#AACDC8'));c.line(x+23,base-12,x+col-9,base-12)
        self.y-=height+12
    def chart(self,ch):
        if not ch:return
        c=self.c;title=pp(ch['title'],'small');_,th=title.wrap(WIDTH,100);title.drawOn(c,M,self.y-th);self.y-=th+10
        maxval=max(abs(float(v)) for _,v in ch['items'])
        if ch.get('reference'):maxval=max(maxval,float(ch['reference']))
        barx=M+180;barw=WIDTH-270
        for i,(label,value) in enumerate(ch['items']):
            y=self.y-18;c.setFillColor(GRAY);c.setFont('CAT',8.5);c.drawString(M+2,y+2,label)
            c.setFillColor(colors.HexColor('#E6EEEE'));c.roundRect(barx,y,barw,12,2,stroke=0,fill=1)
            c.setFillColor(RED if float(value)<0 or ch.get('reference') and float(value)>ch['reference'] else TEAL)
            c.roundRect(barx,y,barw*abs(float(value))/maxval,12,2,stroke=0,fill=1)
            c.setFillColor(INK);c.setFont('CATB',8.4);c.drawRightString(W-M,y+2,money(value));self.y-=24
        if ch.get('reference'):
            c.setFillColor(GRAY);c.setFont('CAT',8);c.drawString(M,self.y-4,'Orçamento de referência: '+money(ch['reference']));self.y-=15
        self.y-=9
    def answer(self,text):
        para=pp(text,'answer');_,h=para.wrap(WIDTH-20,1000)
        total=h+34
        if self.y-total<76:raise ValueError(f'Answer overflow {self.doc["id"]}: y={self.y} total={total}')
        c=self.c;c.setFillColor(PALE);c.roundRect(M,self.y-total,WIDTH,total,5,stroke=0,fill=1)
        c.setFillColor(TEAL);c.setFont('CATB',8);c.drawString(M+10,self.y-14,'O QUE ISSO MUDA PARA VOCÊ')
        para.drawOn(c,M+10,self.y-24-h);self.y-=total+10
    def render(self):
        for i,p in enumerate(self.doc['pages']):
            self.start(i,p)
            for text in p['paragraphs']:self.add(text)
            self.table(p);self.steps(p.get('steps'));self.chart(p.get('chart'))
            if p.get('answer'):self.answer(p['answer'])
            assert self.y>=66,(self.doc['id'],i,self.y)
            LAYOUT.append({'documento':self.doc['id'],'pagina':i+1,'fim_do_corpo':round(self.y,2)})
        self.c.save()

def markdown(doc):
    chunks=[f'# {doc["title"]}\n\nCAT ECONOMY | FICTÍCIO\nDocumento: {doc["id"]}\nEdição: 1.0\nPublicação e vigência: 03/12/2026\nEscopo: Linha Cotidiano; não altera a Estrutura Horizonte.\n']
    for n,p in enumerate(doc['pages'],1):
        text=f'## Cláusula 1.{n} {p["title"]}\n\nPergunta: {p["question"]}\n\n'+'\n\n'.join(p['paragraphs'])
        if p.get('rows'):
            text+='\n\n'+' | '.join(p['columns'])+'\n'+' | '.join(['---']*len(p['columns']))+'\n'+'\n'.join(' | '.join(map(str,r)) for r in p['rows'])
        if p.get('steps'):text+='\n\n'+'\n'.join(f'{i}. {v}' for i,v in enumerate(p['steps'],1))
        if p.get('chart'):text+='\n\n'+p['chart']['title']+': '+ '; '.join(k+' = '+money(v) for k,v in p['chart']['items'])
        if p.get('answer'):text+='\n\nResposta de leitura: '+p['answer']
        chunks.append(text)
    return '\n\n'.join(chunks)

def create():
    approved=[];files=[]
    for doc in DOCS:
        folder='01_documentos' if doc['index'] else '04_distratores_nao_indexar'
        path=OUT/folder/(doc['id']+'.pdf');Renderer(doc,path).render()
        (OUT/'02_fontes_editaveis'/(doc['id']+'.md')).write_text(markdown(doc),encoding='utf-8')
        if doc['index']:
            approved.append({'path':path.relative_to(BASE).as_posix(),'document_id':doc['id'],'title':doc['title'],'version':'1.0','published_at':DATE,'valid_from':DATE,'valid_until':None,'fictional':True,'scope':'Linha Cotidiano | não altera Estrutura Horizonte','clause_count':len(doc['pages'])})
        files.append({'id':doc['id'],'path':path.relative_to(OUT).as_posix(),'pages':len(doc['pages']),'indexed':doc['index'],'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest={'schema_version':1,'fictional':True,'created_at':DATE,'scope':'Linha Cotidiano | base nova; documentos anteriores preservados','documents':approved}
    (OUT/'manifesto_pratico.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'02_fontes_editaveis/conteudo_estruturado.json').write_text(json.dumps(DOCS,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'05_documentacao/inventario.json').write_text(json.dumps({'data':DATE,'documentos':files},ensure_ascii=False,indent=2),encoding='utf-8')
    writer=PdfWriter()
    for f in files:
        if f['indexed']:writer.append(str(OUT/f['path']))
    with (OUT/'05_documentacao/CAT_ECONOMY_guia_pratico_completo.pdf').open('wb') as f:writer.write(f)
    (QA/'layout.json').write_text(json.dumps(LAYOUT,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'pdfs_financeiros':len(approved),'distratores':len(files)-len(approved),'paginas_financeiras':sum(f['pages'] for f in files if f['indexed']),'min_fim':min(p['fim_do_corpo'] for p in LAYOUT),'pasta':str(OUT)},ensure_ascii=False))

if __name__=='__main__':create()
