"""Check that the starters you downloaded are exactly the ones built from this source.

    py verify.py <folder>      folder = your game folder (or a FunkeyReborn folder) containing the starters

It prints the SHA-256 of every starter it finds and compares it with CHECKSUMS.txt.
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
    known = {}
    for line in open(os.path.join(HERE, 'CHECKSUMS.txt'), encoding='utf-8'):
        if line.strip():
            digest, name = line.split(None, 1)
            known[digest] = name.strip()
    found = bad = 0
    names = {os.path.basename(n) for n in known.values()}
    for d, _dirs, files in os.walk(root):
        for f in files:
            if f in names:
                p = os.path.join(d, f)
                digest = sha(p)
                found += 1
                if digest in known:
                    print('OK        %s  (%s)' % (p, known[digest]))
                else:
                    bad += 1
                    print('DIFFERENT %s  %s' % (p, digest))
    if not found:
        print('No starter found in', root)
        return 2
    print('%d checked, %d different' % (found, bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
