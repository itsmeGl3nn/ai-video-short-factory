"""Line-neutral file integrity, atomic JSON and single-writer locks."""
import contextlib, hashlib, json, os, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def location(root, name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", name):
        raise ValueError("Use a short lowercase job ID with letters, numbers, dashes or underscores.")
    return root / name


def verify_inputs(job):
    for name, expected in read_json(job/"inputs.json").items():
        path=job/name
        if not path.resolve().is_relative_to(job.resolve()):
            raise ValueError("Inputs must stay inside the job directory.")
        if not path.is_file() or digest(path)!=expected:
            raise ValueError(f"Job input changed: {name}. Prepare a new revision and review it.")


@contextlib.contextmanager
def lock(job):
    # Kernel releases this lock even after a crashed renderer or publisher.
    with (job/"run.lock").open("a+b") as f:
        if f.tell()==0: f.write(b"0"); f.flush()
        f.seek(0)
        if os.name=="nt":
            import msvcrt
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


