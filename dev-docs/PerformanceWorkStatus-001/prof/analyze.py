"""analyze.py stacks.txt [min_pct] [max_depth] -- top-down tree and inclusive/self tables for the commit.

Frames whose names MSVC hashed (over 4096 characters) carry @file:line from the sampler; they
are named here as #file::function by finding the enclosing function in the source."""
import collections
import functools
import os
import re
import sys

path = sys.argv[1]
min_pct = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
max_depth = int(sys.argv[3]) if len(sys.argv) > 3 else 14

SKIP = {'if', 'for', 'while', 'switch', 'else', 'do', 'catch', 'try', 'return', 'requires',
        'decltype', 'noexcept', 'sizeof', 'static_cast', 'alignof', 'static_assert'}
HASHED = re.compile(r'^\?\?@[0-9a-f]+@ @(.*):(\d+)$')
CONTROL = re.compile(r'^\s*(\}\s*)?(if|for|while|switch|catch|else|do)\b')
LAMBDA = re.compile(r'\]\s*(\([^)]*\))?\s*(mutable)?\s*(->[^{]*)?$')


@functools.lru_cache(maxsize=None)
def source(file):
    try:
        with open(file, encoding='utf-8', errors='replace') as f:
            return f.read().split('\n')
    except OSError:
        return []


@functools.lru_cache(maxsize=None)
def enclosing(file, line):
    lines = source(file)
    depth = 0
    for i in range(min(line, len(lines)) - 1, -1, -1):
        text = lines[i].split('//')[0]
        for ch in reversed(text):
            if ch == '}':
                depth += 1
            elif ch == '{':
                if depth > 0:
                    depth -= 1
                    continue
                head = ' '.join(l.split('//')[0].strip() for l in lines[max(0, i - 5):i + 1])
                head = head[:head.rfind('{')].rstrip()
                start = re.split(r'[;}]', head)[-1]
                if CONTROL.match(start) or LAMBDA.search(start) or '(' not in start:
                    continue  # a block, lambda, class or namespace: keep looking outward
                names = [x for x in re.findall(r'(~?\w+|operator[^\s(]*)\s*\(', start) if x not in SKIP]
                if names:
                    return os.path.basename(file) + '::' + names[0]
    return os.path.basename(file) + ':' + str(line)


def short(name):
    m = HASHED.match(name)
    if m:
        return '#' + enclosing(m.group(1), int(m.group(2)))
    name = name.replace("`anonymous namespace'", 'anon')
    while True:
        stripped = re.sub(r'<[^<>]*>', '', name)
        if stripped == name:
            break
        name = stripped
    name = re.sub(r'::__l\d+::', '::', name)
    name = re.sub(r'\b(gyldan|std)::', '', name)
    return name


rows = [l.rstrip('\n').split(';') for l in open(path, encoding='utf-8', errors='replace')]
commit = []
for r in rows:
    for i, f in enumerate(r):
        if f.endswith('::Handle::commit'):
            out = []
            for x in (short(x) for x in r[i:]):
                if not out or out[-1] != x:
                    out.append(x)
            commit.append(out)
            break
N = len(commit)
print(f'samples total={len(rows)} commit={N}')

tree = {}
for s in commit:
    node = tree
    for x in s[:max_depth]:
        e = node.setdefault(x, [0, {}])
        e[0] += 1
        node = e[1]


def show(node, depth):
    for k, (c, ch) in sorted(node.items(), key=lambda kv: -kv[1][0]):
        if 100 * c / N < min_pct:
            continue
        print(f'{100 * c / N:5.1f}% ' + '  ' * depth + k[-120:])
        show(ch, depth + 1)


show(tree, 0)
inc, own = collections.Counter(), collections.Counter()
for s in commit:
    for x in set(s):
        inc[x] += 1
    own[s[-1]] += 1
print('\n== inclusive (top 60)')
for k, v in inc.most_common(60):
    print(f'{100 * v / N:5.1f}% {k[-130:]}')
print('\n== self (top 35)')
for k, v in own.most_common(35):
    print(f'{100 * v / N:5.1f}% {k[-130:]}')
