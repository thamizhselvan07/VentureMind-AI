"""Paired finance-structure comparison; not overall model accuracy."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import random
from check_comparison import check, MODES
from evaluate import read, finance_pass, SCORER_VERSION

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def paired(rows, left, right, resamples=2000, seed=42):
    if not rows:
        return dict(total=0, families=0, delta=None, interval_95=None,
                    improved_ids=[], regressed_ids=[])
    families=defaultdict(list)
    improved, regressed = [], []
    for row in rows:
        uid=row["id"]
        family=row.get("family")
        if not isinstance(family,str) or not family:
            raise ValueError("Explicit family ID required")
        if type(left[uid]) is not bool or type(right[uid]) is not bool:
            raise ValueError("Boolean outcomes required")
        difference=int(right[uid])-int(left[uid])
        families[family].append(difference)
        if difference==1:
            improved.append(uid)
        elif difference==-1:
            regressed.append(uid)
    blocks=[(sum(v),len(v)) for _,v in sorted(families.items())]
    interval=None
    if len(blocks)>=2:
        rng=random.Random(seed)
        samples=[]
        for _ in range(resamples):
            drawn=[rng.choice(blocks) for _ in blocks]
            samples.append(sum(v for v,n in drawn)/sum(n for v,n in drawn))
        samples.sort()
        interval=[samples[math.floor(.025*(resamples-1))],
                  samples[math.ceil(.975*(resamples-1))]]
    return dict(total=len(rows),families=len(blocks),
                left_pass=sum(left[r["id"]] for r in rows),
                right_pass=sum(right[r["id"]] for r in rows),
                delta=(len(improved)-len(regressed))/len(rows),interval_95=interval,
                improved_ids=improved,regressed_ids=regressed)

def compare(prompts, keys_path, paths):
    rows=read(prompts)
    keys={r["id"]:r for r in read(keys_path, exact_decimals=True)}
    expected={r["id"] for r in rows}
    if not expected or set(keys)!=expected:
        raise ValueError("Prompt/key IDs must match and be nonempty")
    configs={m:json.loads(Path(paths[m]).with_suffix(".config.json").read_text()) for m in MODES}
    verdict=check(configs)
    if not verdict["configuration_consistent"]:
        raise ValueError("Incomparable configurations: "+"; ".join(verdict["errors"]))
    if any(c["prompts_sha256"]!=sha(prompts) for c in configs.values()):
        raise ValueError("Current prompts differ from inference prompts")
    outputs={m:{r["id"]:r for r in read(paths[m])} for m in MODES}
    if any(set(output)!=expected for output in outputs.values()):
        raise ValueError("Missing or unexpected prediction IDs")
    finance=[r for r in rows if r["category"]=="finance"]
    outcomes={m:{r["id"]:finance_pass(outputs[m][r["id"]]["text"],keys[r["id"]],
                                    outputs[m][r["id"]].get("finish_reason")) for r in finance}
              for m in MODES}
    groups={"all_finance":finance}
    for language in sorted({r["language"] for r in finance}):
        groups["language:"+language]=[r for r in finance if r["language"]==language]
    pairs=(("base","prompted"),("base","tuned"),("prompted","tuned"))
    report={name:{left+"_vs_"+right:paired(subset,outcomes[left],outcomes[right])
                  for left,right in pairs} for name,subset in groups.items()}
    return dict(metric="finance_structure_pass",scorer_version=SCORER_VERSION,
                prompts_sha256=sha(prompts),keys_sha256=sha(keys_path),
                prediction_sha256={m:sha(paths[m]) for m in MODES},
                config_sha256={m:sha(Path(paths[m]).with_suffix(".config.json")) for m in MODES},
                total_prompt_count=len(rows),finance_prompt_count=len(finance),
                results=report,bootstrap=dict(unit="family",resamples=2000,seed=42,
                                              method="paired cluster percentile; row-weighted rate difference"),
                human_review="pending",
                limitations=["Intervals resample whole families, retaining paired model outcomes and translations.",
                             "Small or unrepresentative family samples cannot establish broad generalization.",
                             "One family yields no interval; degenerate intervals do not prove certainty.",
                             "Three contrasts and language subgroups are descriptive; no multiplicity correction.",
                             "Serving provenance remains operator-supplied; explanation correctness is unmeasured."])

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--prompts",required=True)
    parser.add_argument("--keys",required=True)
    for mode in MODES:
        parser.add_argument("--"+mode,required=True)
    args=parser.parse_args()
    print(json.dumps(compare(args.prompts,args.keys,{m:getattr(args,m) for m in MODES}),indent=2))

if __name__=="__main__":
    main()
