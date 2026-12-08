from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json, tempfile, re, os, sys, cgi, unicodedata, base64, hmac
import numpy as np
from scipy.optimize import linprog
from pypdf import PdfReader
import fitz
from PIL import Image
import pytesseract
import nasem_engine
import mineral_vitamin_engine

ROOT=Path(__file__).resolve().parent

def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'\s+',' ',s)

PATTERNS={
'dm':[r'matiere seche\s*[:%]?\s*(\d+[\.,]\d+|\d+)',r'dry matter\s*[:%]?\s*(\d+[\.,]\d+|\d+)'],
'ph':[r'\bph\s*[:]?\s*(\d+[\.,]\d+)'],
'cp':[r'proteine brute(?: \(pb\))?[^\d]{0,20}(\d+[\.,]\d+|\d+)',r'crude protein[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'solubleProtein':[r'proteine soluble[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'adip':[r'adipb?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ndip':[r'ndipb?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'adf':[r'\badf[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ndf':[r'(?<!a)\bndf\b[^\d]{0,15}(\d+[\.,]\d+|\d+)',r'fibre detergente neutre \(ndf\)[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'andfom':[r'andfom[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'lignin':[r'lignine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ndfd30':[r'ndfd(?:om)?\s*30[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'ndfd120':[r'ndfd(?:om)?\s*120[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'ndfd240':[r'ndfd(?:om)?\s*240[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'undf240':[r'undf(?:om)?\s*240[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'starch':[r'amidon[^\d]{0,15}(\d+[\.,]\d+|\d+)',r'starch[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'starchDig7':[r'(?:ivsd7|amidon-d \(7hrs\))[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'sugar':[r'sucre(?:s)?(?: \([^)]*\))?[^\d]{0,20}(\d+[\.,]\d+|\d+)'],
'fat':[r'gras(?: \(ee\))?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ash':[r'cendres[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ca':[r'calcium(?: total)?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'p':[r'phosphore(?: total)?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'mg':[r'magnesium(?: total)?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'k':[r'potassium(?: total)?[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'na':[r'sodium[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'cl':[r'\bcl\b[^\d]{0,15}(\d+[\.,]\d+|\d+)',r'chlore[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
's':[r'soufre[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'nel':[r'nel\s*3x[^\d]{0,18}(\d+[\.,]\d+|\d+)',r'enl\s*3x[^\d]{0,18}(\d+[\.,]\d+|\d+)'],
'lactic':[r'acide lactique[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'acetic':[r'acide acetique[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'propionic':[r'acide propionique[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'butyric':[r'acide butyrique[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'lys':[r'lysine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],'met':[r'methionine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'his':[r'histidine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],'leu':[r'leucine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],
'ile':[r'isoleucine[^\d]{0,15}(\d+[\.,]\d+|\d+)'],'val':[r'valine[^\d]{0,15}(\d+[\.,]\d+|\d+)']}

def extract_text(path, mime):
    method='texte PDF'
    text=''
    if mime=='application/pdf' or path.suffix.lower()=='.pdf':
        try:text='\n'.join((p.extract_text() or '') for p in PdfReader(str(path)).pages)
        except Exception:text=''
        if len(text.strip())<80:
            method='OCR Tesseract'
            doc=fitz.open(path)
            parts=[]
            for page in doc:
                pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                img=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
                parts.append(pytesseract.image_to_string(img,lang='fra+eng'))
            text='\n'.join(parts)
    else:
        method='OCR Tesseract'
        text=pytesseract.image_to_string(Image.open(path),lang='fra+eng')
    return text,method

def parse_values(text):
    t=norm(text); out={}
    for key, pats in PATTERNS.items():
        for pat in pats:
            m=re.search(pat,t,re.I)
            if m:
                try: out[key]=float(m.group(1).replace(',','.'))
                except: pass
                break
    return out

def coeff(ing,key):
    dm=float(ing.get('dm') or 0)/100
    if key=='dm': return dm
    v=ing.get(key)
    if v is None:return None
    return dm*float(v)

def solve(payload, top=False):
    st=payload['state']; ing=st['ingredients']
    if top:
        base_rows=st['ration']; vars_=payload['rules']; base=np.zeros(1)
    else:
        base_rows=[]; vars_=st['ration']
    n=len(vars_)
    if not n: raise ValueError('Aucun ingrédient variable.')
    bounds=[]; costs=[]
    for r in vars_:
        f=ing[r['i']]; lo=float(r.get('min',0)); hi=float(r.get('max',1e6))
        if r.get('fixed'):lo=hi=float(r.get('kg',0))
        bounds.append((lo,hi)); costs.append(float(f.get('cost') or 0))
    A=[];B=[]
    # total top cap
    if top:
        cap=min(float(payload.get('totalMax',1e6)),float(payload.get('visitMax',1e6))*float(payload.get('visits',1)))
        A.append([1.0]*n);B.append(cap)
    # base contributions and constraints
    constraints=st.get('constraints',[])
    for c in constraints:
        key=c['key']; mn=c.get('min'); mx=c.get('max'); target=c.get('target')
        if top and key in ('cp','nel') and target is not None: mn=max(float(mn) if mn is not None else -1e99,float(target))
        if mn is None and mx is None: continue
        vals=[]
        missing=[]
        for j,r in enumerate(vars_):
            z=coeff(ing[r['i']],key); vals.append(z); missing.append(z is None)
        if any(missing):
            names=[ing[vars_[j]['i']]['name'] for j,m in enumerate(missing) if m]
            raise ValueError(f"Donnée manquante pour {c['name']}: {', '.join(names)}")
        base_dm=sum(float(r.get('kg',0))*float(ing[r['i']].get('dm') or 0)/100 for r in base_rows)
        base_num=sum(float(r.get('kg',0))*(coeff(ing[r['i']],key) or 0) for r in base_rows)
        if key=='dm':
            if mn is not None:A.append([-v for v in vals]);B.append(-(float(mn)-base_dm))
            if mx is not None:A.append(vals);B.append(float(mx)-base_dm)
        else:
            # concentration: numerator / DM, values stored per 100 concentration units except energy likewise direct
            dmcoef=[float(ing[r['i']].get('dm') or 0)/100 for r in vars_]
            scale=1.0
            if mn is not None:
                row=[-(vals[j]-float(mn)*dmcoef[j]) for j in range(n)]
                A.append(row);B.append(base_num-float(mn)*base_dm)
            if mx is not None:
                row=[vals[j]-float(mx)*dmcoef[j] for j in range(n)]
                A.append(row);B.append(float(mx)*base_dm-base_num)
    res=linprog(np.array(costs),A_ub=np.array(A) if A else None,b_ub=np.array(B) if B else None,bounds=bounds,method='highs')
    if not res.success: raise ValueError(res.message)
    if top:
        td=[{'i':vars_[j]['i'],'kg':float(x)} for j,x in enumerate(res.x) if x>1e-8]
        return {'topdress':td,'total':float(sum(res.x)),'cost':float(res.fun),'status':str(res.status),'message':res.message}
    return {'quantities':[float(x) for x in res.x],'cost':float(res.fun),'status':str(res.status),'message':res.message}

def diagnose_relaxations(payload):
    """Calcule séparément la relaxation minimale de chaque contrainte nutritionnelle."""
    st=payload['state']; ing=st['ingredients']; rows=st['ration']; out=[]
    for c in st.get('constraints',[]):
        if c.get('min') is None and c.get('max') is None: continue
        vals=[]; dmcoef=[]; missing=[]
        for r in rows:
            z=coeff(ing[r['i']],c['key']); vals.append(z); dmcoef.append(float(ing[r['i']].get('dm') or 0)/100); missing.append(z is None)
        if any(missing):
            out.append({'nutrient':c['name'],'status':'missing_data'}); continue
        bounds=[((float(r.get('kg',0)),float(r.get('kg',0))) if r.get('fixed') else (float(r.get('min',0)),float(r.get('max',1e6)))) for r in rows]
        if c['key']=='dm': expr=np.array(dmcoef)
        else: expr=np.array(vals)-float(c.get('min') or 0)*np.array(dmcoef)
        if c.get('min') is not None:
            # maximize achievable margin for lower bound
            res=linprog(-expr,bounds=bounds,method='highs')
            if res.success:
                achieved=(-res.fun if c['key']!='dm' else sum(dmcoef[i]*res.x[i] for i in range(len(rows))))
                if c['key']=='dm': suggested=min(float(c['min']),achieved)
                else:
                    den=sum(dmcoef[i]*res.x[i] for i in range(len(rows))); num=sum(vals[i]*res.x[i] for i in range(len(rows))); suggested=num/den if den else None
                if suggested is not None and suggested < float(c['min'])-1e-8: out.append({'nutrient':c['name'],'side':'minimum','current':c['min'],'suggested':suggested,'change':suggested-float(c['min'])})
        if c.get('max') is not None:
            if c['key']=='dm': obj=np.array(dmcoef)
            else: obj=np.array(vals)-float(c['max'])*np.array(dmcoef)
            res=linprog(obj,bounds=bounds,method='highs')
            if res.success:
                den=sum(dmcoef[i]*res.x[i] for i in range(len(rows))); num=sum(vals[i]*res.x[i] for i in range(len(rows))) if c['key']!='dm' else den
                suggested=num/den if c['key']!='dm' and den else num
                if suggested > float(c['max'])+1e-8: out.append({'nutrient':c['name'],'side':'maximum','current':c['max'],'suggested':suggested,'change':suggested-float(c['max'])})
    return {'relaxations':out}

def _authorized(headers):
    password=os.getenv('RATION_WEB_PASSWORD','').strip()
    if not password: return True
    auth=headers.get('Authorization','')
    if not auth.startswith('Basic '): return False
    try:
        raw=base64.b64decode(auth[6:]).decode('utf-8')
        _, supplied=raw.split(':',1)
        return hmac.compare_digest(supplied,password)
    except Exception: return False

class H(SimpleHTTPRequestHandler):
    def _auth(self):
        if _authorized(self.headers): return True
        self.send_response(401);self.send_header('WWW-Authenticate','Basic realm="Ration Web"');self.end_headers();return False
    def do_GET(self):
        if self.path=='/health': self.send_json({'status':'ok'});return
        if not self._auth(): return
        return super().do_GET()
    def translate_path(self,path):
        rel=urlparse(path).path.lstrip('/') or 'index.html'; return str(ROOT/rel)
    def send_json(self,obj,status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',len(raw));self.end_headers();self.wfile.write(raw)
    def do_POST(self):
        if not self._auth(): return
        try:
            if self.path=='/api/extract':
                form=cgi.FieldStorage(fp=self.rfile,headers=self.headers,environ={'REQUEST_METHOD':'POST','CONTENT_TYPE':self.headers.get('Content-Type')})
                item=form['file']; suffix=Path(item.filename).suffix
                with tempfile.NamedTemporaryFile(delete=False,suffix=suffix) as f:f.write(item.file.read());tmp=Path(f.name)
                try:text,method=extract_text(tmp,item.type or '')
                finally:tmp.unlink(missing_ok=True)
                vals=parse_values(text);self.send_json({'values':vals,'method':method,'textPreview':text[:1200]});return
            length=int(self.headers.get('Content-Length','0'));
            if length>20*1024*1024: raise ValueError('Requête trop volumineuse (maximum 20 Mo).')
            data=json.loads(self.rfile.read(length) or b'{}')
            if self.path=='/api/solve':self.send_json(solve(data,False));return
            if self.path=='/api/diagnose':self.send_json(diagnose_relaxations(data));return
            if self.path=='/api/mineral_vitamin_balance':self.send_json(mineral_vitamin_engine.balance(data['state']));return
            if self.path=='/api/nasem_validate':self.send_json(nasem_engine.validate_lactating_demo());return
            if self.path=='/api/nasem_custom':self.send_json(nasem_engine.run_custom(**data));return
            if self.path=='/api/nasem_evaluate_state':self.send_json(nasem_engine.evaluate_app_state(data['state']));return
            if self.path=='/api/solve_top':self.send_json(solve(data,True));return
            self.send_json({'error':'Route inconnue'},404)
        except Exception as e:self.send_json({'error':str(e)},400)

if __name__=='__main__':
    port=int(os.getenv('PORT','10000'))
    host=os.getenv('HOST','0.0.0.0')
    print(f'Ration Web en ligne: {host}:{port}')
    ThreadingHTTPServer((host,port),H).serve_forever()
