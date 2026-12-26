"""Refresh this mirror from a FunkeyReborn checkout (maintainers).

    py sync.py <path to the FunkeyReborn repository>

Copies launcher/, lang/, packs/, core/ and the server modules the launcher imports, and rewrites CHECKSUMS.txt from the
starters in launcher/native/bin of that checkout. FunkeyReborn stays the source of truth.
"""
import hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {'__pycache__', 'bin', 'ruffle', 'profile', '.git'}
SKIP_FILES = {'launcher.log'}
SERVER = ['fairplay.py', 'world.py', 'adminpanel.html', 'adminpanel.py', 'chat.py', 'fkplugins.py', 'gifts.py', 'levels.py', 'mpgames.py', 'mpnet.py', 'mpserver.py', 'trunk.py', 'trunk_catalog.json']


def copy_tree(src, dst):
    shutil.rmtree(dst, ignore_errors=True)
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            if f in SKIP_FILES or f.endswith('.pyc'):
                continue
            p = os.path.join(d, f)
            t = os.path.join(dst, os.path.relpath(p, src))
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(p, t)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = os.path.abspath(sys.argv[1])
    for need in ('launcher/launcher.py', 'core/build.py', 'server/mpserver.py'):
        if not os.path.exists(os.path.join(src, need)):
            sys.exit('not a FunkeyReborn checkout: missing ' + need)
    copy_tree(os.path.join(src, 'launcher'), os.path.join(HERE, 'launcher'))
    for d in ('lang', 'packs'):
        copy_tree(os.path.join(src, d), os.path.join(HERE, d))
    copy_tree(os.path.join(src, 'core'), os.path.join(HERE, 'core'))
    os.makedirs(os.path.join(HERE, 'server'), exist_ok=True)
    for f in SERVER:
        shutil.copy2(os.path.join(src, 'server', f), os.path.join(HERE, 'server', f))
    shutil.copy2(os.path.join(src, 'LICENSE'), os.path.join(HERE, 'LICENSE'))
    binroot = os.path.join(src, 'launcher', 'native', 'bin')
    lines = []
    for plat in sorted(os.listdir(binroot)):
        for f in sorted(os.listdir(os.path.join(binroot, plat))):
            h = hashlib.sha256(open(os.path.join(binroot, plat, f), 'rb').read()).hexdigest()
            lines.append('%s  %s/%s' % (h, plat, f))
    with open(os.path.join(HERE, 'CHECKSUMS.txt'), 'w', encoding='utf-8', newline='\n') as o:
        o.write('\n'.join(lines) + '\n')
    print('synced from', src)


if __name__ == '__main__':
    main()
