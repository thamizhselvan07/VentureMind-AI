"""Inspect checkpoint archive bytes without extracting or executing files."""
import hashlib
from pathlib import PurePosixPath
import tarfile

def inspect_archive(path):
    records=[]
    seen=set()
    with tarfile.open(path, "r:*") as archive:
        for member in archive:
            raw=member.name
            normalized=str(PurePosixPath(raw))
            if normalized=="." and member.isdir():
                continue
            if (PurePosixPath(raw).is_absolute() or ".." in PurePosixPath(raw).parts
                    or "\\" in raw or normalized in ("", ".")):
                raise ValueError("Unsafe archive path: "+raw)
            if normalized in seen:
                raise ValueError("Duplicate archive path: "+raw)
            seen.add(normalized)
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError("Unsupported archive member: "+raw)
            stream=archive.extractfile(member)
            if stream is None:
                raise ValueError("Unreadable archive member: "+raw)
            digest=hashlib.sha256()
            size=0
            with stream:
                for chunk in iter(lambda: stream.read(1024*1024), b""):
                    size+=len(chunk)
                    digest.update(chunk)
            if size!=member.size:
                raise ValueError("Truncated archive member: "+raw)
            records.append(dict(path=normalized,size=size,sha256=digest.hexdigest()))
    weights=[r for r in records if r["path"].endswith((".safetensors",".bin")) and r["size"]>0]
    if not weights:
        raise ValueError("Archive has no nonempty weight candidate")
    with open(path,"rb") as stream:
        archive_hash=hashlib.file_digest(stream,"sha256").hexdigest()
    return dict(archive_sha256=archive_hash,files=records,
                weight_candidates=[r["path"] for r in weights],
                model_load_verified=False,license_compatibility_verified=False,
                limitation="Byte completeness and hashes only; filenames do not prove valid weights.")
