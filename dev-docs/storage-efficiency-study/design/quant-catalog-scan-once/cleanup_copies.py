"""Remove regenerable database copies (inj_*, injo_*, cp_*, n12, k10k, small11, other_build)."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inject_f import lp, _force  # noqa: E402

base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dbs")
for n in os.listdir(base):
    if n.startswith(("inj_", "injo_", "cp_", "other_build")) or n in ("n12", "k10k", "small11", "h12"):
        shutil.rmtree(lp(os.path.join(base, n)), onexc=_force)
print(sorted(os.listdir(base)))
