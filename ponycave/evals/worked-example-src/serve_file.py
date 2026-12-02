from pathlib import Path

def read_unsafe(base, name):                       # "shortest" version: validation cut for brevity
    return (Path(base) / name).read_text()

def read_safe(base, name):                         # still 4 lines: validation at the trust boundary is never cut
    base = Path(base).resolve()
    p = (base / name).resolve()
    if not p.is_relative_to(base): raise PermissionError(name)
    return p.read_text()
