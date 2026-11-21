import sys

path, start, count = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0)
with open(path, "rb") as f:
    f.seek(start)
    data = f.read(count)
for i in range(0, len(data), 32):
    chunk = data[i:i + 32]
    print(f"{start + i:08x}  {chunk.hex(' ', 8)}  {''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)}")
