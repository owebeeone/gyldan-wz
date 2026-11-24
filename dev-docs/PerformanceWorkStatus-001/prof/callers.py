"""callers.py stacks.txt leaf min_pct depth -- bottom-up callers of samples whose leaf is `leaf`."""
import sys, importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location('an', sys.argv[0].replace('callers.py', 'analyze.py'))
argv = sys.argv; sys.argv = [argv[1], argv[1], '101', '1']
with contextlib.redirect_stdout(io.StringIO()):
    an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
leaf, min_pct, depth = argv[2], float(argv[3]), int(argv[4])
N = len(an.commit); tree = {}; hit = 0
for s in an.commit:
    if s[-1] != leaf: continue
    hit += 1; node = tree
    for x in list(reversed(s))[:depth]:
        e = node.setdefault(x, [0, {}]); e[0] += 1; node = e[1]
print(f'leaf {leaf}: {100*hit/N:.1f}% of commit')
def show(node, d):
    for k, (c, ch) in sorted(node.items(), key=lambda kv: -kv[1][0]):
        if 100 * c / N < min_pct: continue
        print(f'{100*c/N:5.1f}% ' + '  ' * d + k[-110:]); show(ch, d + 1)
show(tree, 0)
