"""Resume an existing run and atomically save its checkpoint. Run at repo root."""
import argparse
import hashlib
import os
import tempfile
import tarfile
from pathlib import Path

def main():
    from adaption import Adaption
    parser=argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--output",type=Path,default=Path("outputs/best-checkpoint.tgz"))
    args=parser.parse_args()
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
        with tarfile.open(name) as archive:
            if not any(m.isfile() and m.name.endswith((".safetensors",".bin")) and m.size for m in archive):
                raise ValueError("Archive has no weight file")
        with name.open("rb") as f:
            digest=hashlib.file_digest(f,"sha256").hexdigest()
        os.replace(name,args.output)
        print(digest,args.output)
    finally:
        name.unlink(missing_ok=True)
if __name__=="__main__":
    main()
