"""Shared project paths and verified delivery of private review copies."""
import re
from pathlib import Path
import shutil
import tempfile
from .files import ROOT, digest, save, read_json
from .qa import check_delivery


def local(base, name):
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,54}", name) or (base/name).is_reserved():
        raise ValueError("Use a lowercase slug with letters, numbers and dashes.")
    path = base/name
    if path.resolve() != path:
        raise ValueError("Project and delivery paths cannot be redirected.")
    return path


def project(line, slug, action, template):
    path = local(ROOT/"assets/projects"/line, slug)
    if action == "new":
        path.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(template, path/"brief.json")
        print(path/"brief.json")
        return
    if (path/"brief.json").resolve() != path/"brief.json":
        raise ValueError("Use an ordinary project brief.")
    return path


def deliver(line, slug, source, names, checks, metadata):
    dest = local(ROOT/"Final Output"/line, slug)
    check_delivery(source,names,checks)
    dest.parent.mkdir(parents=True, exist_ok=True)
    hashes = {n:digest(source/n) for n in names}
    manifest = dict(line=line, slug=slug, files=hashes, styleChecks=checks, **metadata)
    if dest.exists():
        if read_json(dest/"manifest.json") != manifest or any(digest(dest/n)!=sha for n,sha in hashes.items()):
            raise ValueError("Previous delivery differs. Use a new slug to preserve the reviewed cut.")
    else:
        with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
            stage = Path(temp) / "delivery"
            stage.mkdir()
            for n,sha in hashes.items():
                shutil.copyfile(source/n, stage/n)
                if digest(stage/n) != sha:
                    raise ValueError("Copy integrity failed.")
            save(stage/"manifest.json",manifest)
            stage.rename(dest)
    print(dest)
