"""Streaming field availability profile; no assumed training column mapping."""
import hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from audit_preference_mapping import placeholder,dual_sections
from audit_preference_export import digest

def profile(path):
    counts=defaultdict(Counter);raw=hashlib.sha256();hashes=[];refs=[]
    for i,line in enumerate(Path(path).open('rb'),1):
        raw.update(line)
        if not line.strip():continue
        row=json.loads(line);rh=digest(row);hashes.append(rh)
        for k,v in row.items():
            c=counts[k];c['present']+=1;c[type(v).__name__]+=1
            if isinstance(v,str):
                c['placeholder']+=placeholder(v);c['nonplaceholder_string']+=not placeholder(v)
                c['dual_answer_response_headings']+=dual_sections(v)
        if i in (1,2500,9802,9803,12302):refs.append({'line':i,'row_sha256':rh})
    return {'version':'export-field-profile-v1','rows':len(hashes),'raw_sha256':raw.hexdigest(),
            'canonical_content_sha256':hashlib.sha256(('\n'.join(sorted(hashes))+'\n').encode()).hexdigest(),
            'duplicate_whole_rows_extra':len(hashes)-len(set(hashes)),
            'fields':{k:dict(v) for k,v in counts.items()},'sample_references':refs,
            'effective_training_mapping':'unverified','training_ready':False,'changed_training_rows':0,
            'limitations':['Export availability does not prove trainer preprocessing or effective split.',
                           'Nonplaceholder strings and lexical heading counts do not validate arithmetic, preference labels, provenance or Tamil fluency.']}
if __name__=='__main__':
    r=profile(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
