import re
from analysis_engine import skills

# Keep a priority heading with its list, including on mixed one-line postings.
priority_break=re.compile(
    r'[,|–—]\s*(?=(?:required|requirements|must[- ]have|mandatory|essential|preferred|optional|bonus|nice[- ]to[- ]have)\b)'
    r'|\s+(?:and|but)\s+(?=(?:preferred|required|optional|bonus|nice[- ]to[- ]have)\s*:)', re.I)

def match(text,job):
    priority={'Preferred':1,'Mentioned':2,'Required':3}
    found={}
    mode='Mentioned'
    for line in job.splitlines():
        if not line.strip():mode='Mentioned'
        for clause in re.split(r'[;!?]|\.(?=\s|$)',priority_break.sub(';',line)):
            clause=clause.strip()
            if not clause:continue
            if re.search(r'\b(not required|optional|nice[- ]to[- ]have|preferred|bonus|desirable|a plus)\b',clause,re.I):tag='Preferred'
            elif re.search(r'\b(required|must|requirements|mandatory|essential|minimum qualifications)\b',clause,re.I):tag='Required'
            elif re.fullmatch(r'(about|benefits|responsibilities|description|other|duties|role):?',clause,re.I):tag='Mentioned'
            else:tag=mode
            if re.match(r'^(?:required|requirements|preferred|optional|nice[- ]to[- ]have|must[- ]have|minimum qualifications|responsibilities|qualifications|about|benefits|duties|role)(?: skills| qualifications)?\s*(?:$|:)',clause,re.I):
                mode=tag
            for name in skills(clause):
                if name not in found or priority[tag]>priority[found[name][0]]:
                    found[name]=(tag,clause[:250])
    available=set(skills(text))
    items=[dict(skill=n,priority=tag,evidence=snippet,present=n in available) for n,(tag,snippet) in found.items()]
    total=sum(priority[i['priority']] for i in items)
    covered=sum(priority[i['priority']] for i in items if i['present'])
    return dict(items=items,score=round(100*covered/total) if total else None,total=total,covered=covered)
