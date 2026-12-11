"""Read-only exact-answer joins; matches are lineage leads, not approved repairs."""
import hashlib,json,sys
from collections import defaultdict,Counter
from pathlib import Path
from audit_preference_export import digest
from audit_preference_mapping import placeholder

def trace(parent_path, child_path):
    pairs=defaultdict(list);chosen=defaultdict(list);raw=hashlib.sha256();parent_rows=0
    for i,line in enumerate(Path(parent_path).open('rb'),1):
        raw.update(line)
        if not line.strip():continue
        r=json.loads(line);parent_rows+=1
        ref={'parent_line':i,'row_sha256':digest(r),'prompt_sha256':hashlib.sha256(str(r.get('enhanced_prompt')).encode()).hexdigest(),'alternative_prompt_present':not placeholder(r.get('enhanced_prompt'))}
        if isinstance(r.get('chosen'),str):chosen[digest(r['chosen'])].append(ref)
        if all(isinstance(r.get(k),str) for k in ('chosen','rejected')):pairs[digest([r['chosen'],r['rejected']])].append(ref)
    parent_hash=raw.hexdigest();raw=hashlib.sha256();counts=Counter();references=[];child_rows=0
    for i,line in enumerate(Path(child_path).open('rb'),1):
        raw.update(line)
        if not line.strip():continue
        r=json.loads(line);child_rows+=1
        if not placeholder(r.get('prompt')):continue
        exact=pairs.get(digest([r.get('chosen'),r.get('rejected')]),[])
        one=chosen.get(digest(r.get('chosen')),[])
        kind='exact_pair' if exact else ('chosen_only' if one else 'no_exact_answer_match')
        counts[kind]+=1
        matches=exact or one
        if matches and len({x['prompt_sha256'] for x in matches if x['alternative_prompt_present']})==1:
            counts[kind+'_one_distinct_alternative_prompt']+=1
        references.append({'child_line':i,'child_row_sha256':digest(r),'match_type':kind,'parent_matches':matches})
    return {'version':'exact-preference-prompt-trace-v1','parent_rows':parent_rows,'child_rows':child_rows,'parent_raw_sha256':parent_hash,'child_raw_sha256':raw.hexdigest(),'counts':dict(counts),'references':references,'changed_training_rows':0,'training_ready':False,'limitations':['Exact answer matches provide candidate row linkage only; no server lineage or semantic correctness established.','Chosen-only matches cannot establish rejected-answer lineage. No inference of missing prompts from answer text.','No final-test content accessed. Human/native Tamil and provenance/leakage review pending.']}

if __name__=='__main__':
    r=trace(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='references'}))
