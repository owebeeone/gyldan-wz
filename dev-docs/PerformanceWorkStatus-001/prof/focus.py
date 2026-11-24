"""focus.py stacks.txt name min_pct depth -- tree under the first frame equal to name (commit samples)."""
import sys, importlib.util
spec = importlib.util.spec_from_file_location('an', sys.argv[0].replace('focus.py', 'analyze.py'))
sys_argv = sys.argv; sys.argv = [sys_argv[1], sys_argv[1], '101', '1']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
name, min_pct, depth = sys_argv[2], float(sys_argv[3]), int(sys_argv[4])
N = len(an.commit); tree = {}; hit = 0
for s in an.commit:
    if name not in s: continue
    hit += 1; node = tree
    for x in s[s.index(name):][:depth]:
        e = node.setdefault(x, [0, {}]); e[0] += 1; node = e[1]
print(f'{name}: {100*hit/N:.1f}% of commit')
def show(node, d):
    for k, (c, ch) in sorted(node.items(), key=lambda kv: -kv[1][0]):
        if 100 * c / N < min_pct: continue
        print(f'{100*c/N:5.1f}% ' + '  ' * d + k[-110:]); show(ch, d + 1)
show(tree, 0)
