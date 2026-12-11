"""Structural audit of a supplied JSONL preference export; no data rewriting."""
import hashlib,json,re,sys
from collections import Counter
from pathlib import Path

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def audit(path, prompt_column="rephrased_prompt"):
    raw_hash=hashlib.sha256(); rowhash=[]; prompts=Counter(); pairs=Counter(); sources=Counter(); domains=Counter(); anomalies=Counter(); markers=Counter(); scripts={k:Counter() for k in (prompt_column,'chosen','rejected')}; samples=[]; checklist=Counter()
    for number,line in enumerate(Path(path).open('rb'),1):
        raw_hash.update(line)
        if not line.strip():continue
        row=json.loads(line); rowhash.append(digest(row)); sources[str(row.get('expand_row_source'))]+=1; domains[str(row.get('domain'))]+=1
        p,c,r=(row.get(k) for k in (prompt_column,'chosen','rejected'))
        for key,value in zip(scripts,(p,c,r)):
            if not isinstance(value,str):anomalies[key+'_nonstring']+=1;continue
            if not value.strip():anomalies[key+'_empty']+=1
            ta=bool(re.search('[\u0b80-\u0bff]',value));lat=bool(re.search('[A-Za-z]',value));scripts[key][('Tamil+Latin' if lat else 'Tamil_without_Latin') if ta else ('Latin_without_Tamil' if lat else 'neither')]+=1
            if '<think>' in value or '</think>' in value:markers[key+'_think_tag']+=1
            if re.search(r'(?im)^\s*(system|assistant|user)\s*:',value):markers[key+'_role_label']+=1
            try:
                obj=json.loads(value)
                if isinstance(obj,(dict,list)):markers[key+'_full_json_container']+=1
            except (ValueError,TypeError):pass
        if isinstance(p,str):prompts[hashlib.sha256(p.encode()).hexdigest()]+=1
        pairs[digest([p,c,r])]+=1
        if isinstance(c,str) and isinstance(r,str):
            if c==r:anomalies['chosen_rejected_identical_exact']+=1
            if ' '.join(c.split())==' '.join(r.split()):anomalies['chosen_rejected_identical_whitespace']+=1
        for key in ('checklist_total_score','checklist_max_score','checklist_markdown','checklist_reasoning'):
            if row.get(key) is not None:checklist[key+'_nonnull']+=1
        if number in (1,1000,6000,12000,12048):samples.append({'export_line_1based':number,'canonical_row_sha256':digest(row),'source':row.get('expand_row_source'),'domain':row.get('domain')})
    return {'version':'preference-export-structure-v1','rows':len(rowhash),'raw_sha256':raw_hash.hexdigest(),'canonical_content_sha256':hashlib.sha256(('\n'.join(sorted(rowhash))+'\n').encode()).hexdigest(),'canonicalization':'Sorted-key compact UTF-8 JSON per whole row; hash each row; sorted hashes preserving multiplicity joined with final newline; SHA256.','exact_duplicate_rows_extra':len(rowhash)-len(set(rowhash)),'exact_duplicate_prompts_extra':sum(v-1 for v in prompts.values()),'exact_duplicate_preference_triples_extra':sum(v-1 for v in pairs.values()),'source_counts':dict(sources),'domain_counts':dict(domains),'anomalies':dict(anomalies),'script_presence':{k:dict(v) for k,v in scripts.items()},'markers':dict(markers),'checklist_nonnull_counts':dict(checklist),'sample_references':samples}

if __name__=='__main__':
    report=audit(sys.argv[1], sys.argv[3] if len(sys.argv)>3 else 'rephrased_prompt');Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:report[k] for k in ('rows','raw_sha256','canonical_content_sha256','source_counts','anomalies','script_presence','markers')}))
