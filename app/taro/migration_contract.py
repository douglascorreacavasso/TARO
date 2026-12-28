"""Candidate migration contract: opaque bytes, isolated destination, no profile merge."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile
import zipfile

LIMIT_FILES=2048
LIMIT_BYTES=32*1024*1024
SCHEMA="taro-web-native-opaque-v1"
ROOTS={"DADOS","SAIDA"}
RESERVED={"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def safe_name(name):
    if not isinstance(name,str) or "\\" in name or ":" in name:
        raise ValueError("unsafe path")
    parts=PurePosixPath(name).parts
    if len(parts)<2 or parts[0] not in ROOTS or "/".join(parts)!=name:
        raise ValueError("unsafe path")
    for p in parts:
        if p in (".","..") or p.endswith((" ",".")) or not re.fullmatch(r"[\w .()-]{1,120}",p) or p.split(".")[0].upper() in RESERVED:
            raise ValueError("unsafe component")
    if any(p.casefold()=="cain-r24" for p in parts):
        raise ValueError("CAIN state remains separate")
    return name

def encode(files):
    if not isinstance(files,dict) or not 0<len(files)<=LIMIT_FILES:
        raise ValueError("file count")
    rows=[]; seen=set(); total=0
    for name,data in sorted(files.items()):
        safe_name(name)
        if name.casefold() in seen or not isinstance(data,bytes):
            raise ValueError("duplicate or invalid bytes")
        seen.add(name.casefold()); total+=len(data)
        if total>LIMIT_BYTES: raise ValueError("size limit")
        rows.append({"path":name,"bytes":len(data),"sha256":digest(data)})
    manifest=json.dumps({"schema":SCHEMA,"files":rows},sort_keys=True,separators=(",",":")).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for name,data in [("manifest.json",manifest),*sorted(files.items())]:
            z.writestr(zipfile.ZipInfo(name,date_time=(2000,1,1,0,0,0)),data)
    return out.getvalue()

def decode(blob):
    if not isinstance(blob,bytes) or len(blob)>LIMIT_BYTES+2*1024*1024:
        raise ValueError("archive size")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        infos=z.infolist()
        if not 2<=len(infos)<=LIMIT_FILES+1 or len({x.filename.casefold() for x in infos})!=len(infos):
            raise ValueError("duplicates/count")
        if sum(x.file_size for x in infos)>LIMIT_BYTES+1024*1024:
            raise ValueError("expanded size")
        for info in infos:
            if info.compress_type!=zipfile.ZIP_STORED or info.is_dir() or ((info.external_attr>>16)&0o170000)==0o120000:
                raise ValueError("unsupported entry")
        manifest=json.loads(z.read("manifest.json"))
        if manifest.get("schema")!=SCHEMA or not isinstance(manifest.get("files"),list):
            raise ValueError("schema")
        files={}
        for row in manifest["files"]:
            name=safe_name(row["path"])
            if name in files: raise ValueError("manifest duplicate")
            data=z.read(name)
            if len(data)!=row["bytes"] or digest(data)!=row["sha256"]:
                raise ValueError("integrity")
            files[name]=data
        if set(z.namelist())!={"manifest.json",*files}: raise ValueError("undeclared entries")
        if encode(files)!=blob: raise ValueError("noncanonical package")
        return files

def import_isolated(blob,parent):
    """Create a deterministic new profile; never write an existing native profile."""
    files=decode(blob); parent=Path(parent)
    if not parent.is_dir() or parent.is_symlink():
        raise ValueError("explicit existing parent required")
    dest=parent/("TARO-migration-"+digest(blob))
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink() or not dest.is_dir(): raise ValueError("conflict")
        actual={}
        for p in dest.rglob("*"):
            if p.is_symlink(): raise ValueError("conflict")
            if p.is_file(): actual[p.relative_to(dest).as_posix()]=p.read_bytes()
        if actual!=files: raise ValueError("conflict: destination modified")
        return dest,"already-imported"
    lock=parent/(dest.name+".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    os.close(fd)
    stage=None
    try:
        if dest.exists() or dest.is_symlink(): raise ValueError("conflict")
        stage=Path(tempfile.mkdtemp(prefix=".migration-",dir=parent))
        for name,data in files.items():
            p=stage/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        if dest.exists() or dest.is_symlink(): raise ValueError("conflict")
        # Single same-volume rename: either complete profile or no profile.
        # The lock serializes cooperating callers; never select a production path.
        stage.rename(dest)
        stage=None
        return dest,"imported"
    finally:
        if stage is not None: shutil.rmtree(stage)
        lock.unlink()
