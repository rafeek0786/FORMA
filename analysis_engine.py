import json,re,sys,subprocess,time,sysconfig,os
from pathlib import Path
from threading import BoundedSemaphore,Thread
import psutil
from fastapi import HTTPException

slots=BoundedSemaphore(1)
PARSER_RSS_LIMIT = 256 * 1024**2

def worker_command(kind):
    program=str(Path(__file__).with_name('parser_worker.py').resolve())
    if os.name=='nt' and sys.prefix!=sys.base_prefix:
        # A Windows venv exe starts a second interpreter. Watch and stop the
        # interpreter itself, with only the venv's package directory available.
        boot=("import sys,runpy;sys.path.append(sys.argv.pop(1));"
              "sys.argv.pop(0);runpy.run_path(sys.argv[0],run_name='__main__')")
        return [sys._base_executable,'-I','-S','-B','-c',boot,sysconfig.get_path('purelib'),program,kind]
    return [sys.executable,'-I','-B',program,kind]

def parse(raw,kind):
    if kind not in ('docx','pdf') or not 0<len(raw)<=6*1024**2:
        raise HTTPException(422,'Choose a PDF or DOCX up to 6 MiB.')
    if not slots.acquire(blocking=False):raise HTTPException(429,'One document is processing. Try again shortly.')
    try:
        p=subprocess.Popen(worker_command(kind),
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        def watch():
            try:
                proc=psutil.Process(p.pid)
                while p.poll() is None:
                    if proc.memory_info().rss>PARSER_RSS_LIMIT:
                        p.kill()
                        return
                    time.sleep(.04)
            except psutil.NoSuchProcess:
                return
            except psutil.Error:
                if p.poll() is None:p.kill()
        Thread(target=watch,daemon=True).start()
        try:out,_=p.communicate(raw,timeout=12)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            raise HTTPException(422,'Document took too long to parse.')
        if p.returncode or not out or len(out)>1000000:raise HTTPException(422,'Unsupported, encrypted, damaged or over-limit document. Use a text PDF (up to 15 pages) or DOCX.')
        text=json.loads(out)
        if len(text.split())<20:raise HTTPException(422,'Fewer than 20 readable words. Use a text document. Scans require OCR elsewhere.')
        return text
    finally:slots.release()

VOCAB="""Python|SQL|Excel|Power BI|Tableau|Machine learning|Deep learning|Data analysis|Data visualization|Data cleaning|Statistics|NLP|Computer vision|JavaScript|TypeScript|React|Node.js|FastAPI|Flask|Django|Java|C++|C#|HTML|CSS|Kotlin|Swift|Rust|Go|PHP|PostgreSQL|MySQL|MongoDB|SQLite|Git|GitHub|Docker|Kubernetes|AWS|Azure|GCP|Linux|Pandas|NumPy|Scikit-learn|TensorFlow|PyTorch|Spark|ETL|Power Query|DAX|VBA|Salesforce|CRM|Figma|UX research|Graphic design|Photoshop|SEO|Marketing|Project management|Agile|Scrum|Communication|Leadership|Customer service|Accounting|Financial modeling|Problem solving|Teamwork|Operations|Budgeting|Sales|Public speaking|REST APIs|Testing|CI/CD|Jira|Product management|Business analysis|Supply chain|Copywriting|Recruitment|Negotiation|Forecasting|Quality assurance|Research|Microsoft Office|Google Sheets""".split('|')
ALIASES={'Excel':['Microsoft Excel'],'Power BI':['powerbi'],'JavaScript':['JS'],'React':['React.js','ReactJS'],'Node.js':['nodejs'],'Data visualization':['data visualisation'],'PostgreSQL':['postgres'],'NLP':['natural language processing'],'AWS':['amazon web services'],'Scikit-learn':['sklearn'],'Data analysis':['data analytics'],'REST APIs':['REST API','RESTful APIs'],'GCP':['google cloud platform']}
def phrase(s):
    return re.escape(s).replace(r'\ ',r'[\s-]+')
PATTERNS={n:re.compile(r'(?<![\w+#])(?:'+'|'.join(map(phrase,[n]+ALIASES.get(n,[])))+r')(?![\w+#])',re.I) for n in VOCAB}
def skills(text):
    return [n for n,pat in PATTERNS.items() if pat.search(text)]
HEADINGS={'Profile':'profile|summary|professional summary|career objective|objective|about me','Skills':'skills|key skills|technical skills|core competencies|tools','Education':'education|academic background|qualifications','Experience':'experience|work experience|employment|professional experience|internships?','Projects':'projects?|selected projects|academic projects','Certifications':'certifications?|courses|licenses','Achievements':'awards|achievements|accomplishments'}
def analyze(text):
    sections=[s for s,p in HEADINGS.items() if re.search(r'(?im)^[ \t]*(?:'+p+r')[ \t]*(?:[:|]|$)',text)]
    found=skills(text)
    words=len(text.split())
    email=bool(re.search(r'[\w.+-]{1,80}@[\w.-]{1,180}\.\w{2,32}',text))
    phone=bool(re.search(r'(?<!\d)(?:\+?\d[ ().-]*){9,15}(?!\d)',text))
    lines=[l.strip() for l in text.splitlines() if l.strip()]
    actions=[l for l in lines if re.search(r'(?i)\b(built|implemented|created|developed|led|managed|designed|improved|increased|reduced|supported|delivered|organized|analysed|analyzed|coordinated|maintained|trained|automated|grew|launched|wrote|tested|planned)\b',l)]
    outcomes=sum(bool(re.search(r'\b\d+(?:\.\d+)?\s*(?:(?:daily|weekly|monthly|quarterly|annual|inventory|customer|sales|financial|data)\s+){0,2}(?:%|hours?\b|days?\b|people\b|clients?\b|users?\b|records?\b|projects?\b|customers?\b|reports?\b|students?\b|teams?\b)',l,re.I)) for l in actions)
    core=sum([s in sections for s in ['Skills','Education','Profile']])+int(bool({'Projects','Experience'}&set(sections)))
    long=sum(len(l)>180 for l in lines)
    odd=sum('�' in l or '\t\t' in l for l in lines)
    rules=[
     ('Contact details',10*(email+phone),20,f'Email {"detected" if email else "not found"} · phone {"detected" if phone else "not found"}','Check the extracted contact line. Include only contact details you wish to share.'),
     ('Section structure',core*5,20,f'{core} of 4 heading groups detected','Use clear headings for Profile, Skills, Education and either Experience or Projects.'),
     ('Action statements',min(4,len(actions))*5,20,f'{len(actions)} lines with action verbs','Start relevant bullets with specific actions you actually took.'),
     ('Measurable detail',min(2,outcomes)*8,16,f'{outcomes} action lines with quantities and units','Add a verifiable outcome or scope where available. Never invent numbers.'),
     ('Readable extraction',max(0,14-4*long-7*odd),14,f'{long} long lines · {odd} extraction warnings','Check reading order and special characters. Split dense paragraphs into clear bullets.'),
     ('Length guidance',10 if 180<=words<=900 else 5 if 90<=words<=1200 else 0,10,f'{words} words','Review relevance and detail. The 180–900 word range is a guide, not a requirement.')]
    return dict(text=text,words=words,sections=sections,skills=found,score=sum(r[1] for r in rules),
        factors=[dict(label=k,points=v,max=m,evidence=e,tip=a if v<m else '') for k,v,m,e,a in rules])
