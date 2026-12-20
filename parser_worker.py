"""Disposable parser process. Input and output stay in pipes."""
import sys,io,zipfile,json
MAX=80000
def extract(raw,kind):
    if kind=='pdf':
        from pypdf import PdfReader
        if not raw.startswith(b'%PDF-') or b'%%EOF' not in raw[-2048:]: raise ValueError
        pdf=PdfReader(io.BytesIO(raw),strict=True)
        if pdf.is_encrypted or not 1<=len(pdf.pages)<=15: raise ValueError
        text=''
        for page in pdf.pages:
            text+='\n'+(page.extract_text() or '')
            if len(text)>MAX: raise ValueError
    elif kind=='docx':
        from defusedxml.ElementTree import fromstring
        if not raw.startswith(b'PK\x03\x04'):raise ValueError
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            files=z.infolist()
            if len(files)>500 or len(set(z.namelist()))!=len(files) or sum(f.file_size for f in files)>20_000_000: raise ValueError
            if any(f.flag_bits&1 or f.filename.lower().endswith(('vbaproject.bin','.exe')) for f in files): raise ValueError
            types=fromstring(z.read('[Content_Types].xml'),forbid_dtd=True)
            if not any(e.get('PartName')=='/word/document.xml' and e.get('ContentType')=='application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml' for e in types): raise ValueError
            doc=fromstring(z.read('word/document.xml'),forbid_dtd=True)
            ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            if doc.tag!=ns+'document':raise ValueError
            # Word can split a line across runs and separate skills with tabs.
            lines=[]
            for paragraph in doc.iter(ns+'p'):
                parts=[]
                for element in paragraph.iter():
                    if element.tag==ns+'t':parts.append(element.text or '')
                    elif element.tag==ns+'tab':parts.append('\t')
                    elif element.tag in (ns+'br',ns+'cr'):parts.append('\n')
                lines.append(''.join(parts))
            text='\n'.join(lines)
    else:raise ValueError
    if len(text)>MAX or '\x00' in text:raise ValueError
    return text.strip()

if __name__=='__main__':
    try: print(json.dumps(extract(sys.stdin.buffer.read(6291457),sys.argv[1])))
    except Exception:sys.exit(2)
