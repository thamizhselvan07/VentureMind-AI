"""Resume an existing run and atomically save its checkpoint. Run at repo root."""
import argparse
import json
import os
import tempfile
from checkpoint_archive import inspect_archive
from pathlib import Path

def main():
    from adaption import Adaption
    parser=argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--output",type=Path,default=Path("outputs/best-checkpoint.tgz"))
    args=parser.parse_args()
    manifest=args.output.with_suffix(args.output.suffix+".manifest.json")
    if args.output.exists() or manifest.exists():
        raise FileExistsError("Use a new output path; existing checkpoints are preserved")
    client=Adaption()
    run=client.autoscientist.wait_for_completion(args.run_id)
    if run.status!="succeeded" or not run.download_available:
        raise SystemExit(f"Checkpoint unavailable: {run.status}; {run.error}")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.output.parent,delete=False) as tmp:
        name=Path(tmp.name)
    try:
        with client.autoscientist.with_streaming_response.download(run.id) as response:
            response.stream_to_file(str(name))
        report=inspect_archive(name)
        report["run_id"]=run.id
        report["run_status"]=run.status
        # Both files are on the same filesystem. A hard link atomically refuses
        # an existing destination and avoids overwriting a concurrent download.
        os.link(name,args.output)
        with manifest.open("x",encoding="utf-8") as output:
            json.dump(report,output,indent=2)
        print(report["archive_sha256"],args.output)
    finally:
        name.unlink(missing_ok=True)
if __name__=="__main__":
    main()
