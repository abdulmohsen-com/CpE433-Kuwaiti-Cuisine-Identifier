"""Freeze the six original GCC-30 testing folders, never the training holdout."""
import argparse
import hashlib
import tempfile
import zipfile
from pathlib import Path
from collections import Counter, defaultdict
import csv
import io

CLASSES = ['MutabbaqSamaq(Kuwait)', 'Mumawwash(Kuwait)', 'GersOgaily(Kuwait)',
           'Luqaimat(Qatar)', 'Balaleet(Qatar)', 'Margoog(Qatar)']
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp', '.tif', '.tiff'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def find_root(base):
    base = Path(base)
    roots = [p for p in [base, *base.rglob('*')] if p.is_dir()
             and (p/'training').is_dir() and (p/'testing').is_dir()]
    if len(roots) != 1:
        raise ValueError(f'Expected exactly one GCC-30 root, found {len(roots)}')
    return roots[0]

def images(root, split, label):
    folder = root/split/label
    if not folder.is_dir():
        raise FileNotFoundError(folder)
    return sorted(p for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in EXTENSIONS)

def build_manifest(root):
    root = Path(root)
    development = {}
    groups = defaultdict(list)
    for label in CLASSES:
        train = images(root, 'training', label)
        if len(train) != 150:
            raise ValueError(f'{label}: expected 150 training images, found {len(train)}')
        for p in train:
            development.setdefault(digest(p.read_bytes()), p.relative_to(root).as_posix())
    for label in CLASSES:
        paths = images(root, 'testing', label)
        if len(paths) != 50:
            raise ValueError(f'{label}: expected 50 official test images, found {len(paths)}')
        for p in paths:
            groups[digest(p.read_bytes())].append(p.relative_to(root).as_posix())

    # Deterministic cleaning BEFORE first freeze; no model predictions are used.
    test = {}
    excluded = []
    for h, paths in groups.items():
        paths = sorted(paths)
        if h in development:
            excluded.extend((p, 'development_overlap', development[h], h) for p in paths)
        elif len({p.split('/')[1] for p in paths}) > 1:
            excluded.extend((p, 'conflicting_test_labels', '', h) for p in paths)
        else:
            test[paths[0]] = h
            excluded.extend((p, 'duplicate_test_image', paths[0], h) for p in paths[1:])
    paths = sorted(test)
    counts = Counter(p.split('/')[1] for p in paths)
    if any(counts[label] == 0 for label in CLASSES) or len(paths) < 100:
        raise ValueError(f'Too few clean test images; review before freezing: {dict(counts)}')
    listing = ('\n'.join(paths)+'\n').encode('utf-8')
    log = io.StringIO(newline='')
    writer = csv.writer(log, lineterminator='\n')
    writer.writerow(['excluded_path', 'reason', 'matching_path', 'sha256'])
    writer.writerows(sorted(excluded))
    return {'test_set_files.txt': listing,
            'test_set_sha256.txt': (digest(listing)+'\n').encode('ascii'),
            'test_set_image_hashes.txt': ''.join(f'{test[p]}  {p}\n' for p in paths).encode('utf-8'),
            'test_set_exclusions.csv': log.getvalue().encode('utf-8')}

def freeze(root, out):
    out = Path(out)
    content = build_manifest(root)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in content.items():
        dest = out/name
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError(f'Refusing to overwrite a different frozen manifest: {dest}')
    for name, data in content.items():
        (out/name).write_bytes(data)
    n = len(content['test_set_files.txt'].splitlines())
    print('Original official test: 300 images')
    print('Excluded:', 300 - n)
    print('Frozen cleaned test:', n, 'images')
    print('Per class:', dict(Counter(p.split('/')[1] for p in content['test_set_files.txt'].decode().splitlines())))
    print('SHA-256:', content['test_set_sha256.txt'].decode().strip())
    print('Commit the four files in', out.resolve())
    print('Exact-byte cleaning complete; near-duplicate audit remains necessary.')

def verified_test_paths(root, manifest_dir='.'):
    """Reject any changed manifest or image before loading test data for evaluation."""
    root, manifest_dir = Path(root), Path(manifest_dir)
    content = build_manifest(root)
    for name, expected in content.items():
        if (manifest_dir/name).read_bytes() != expected:
            raise ValueError(f'Frozen file mismatch: {name}')
    paths = content['test_set_files.txt'].decode().splitlines()
    return [root/p for p in paths], [p.split('/')[1] for p in paths]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', type=Path, help='GCC-30 ZIP or extracted dataset')
    parser.add_argument('--out', type=Path, default=Path('.'))
    args = parser.parse_args()
    if args.dataset.is_dir():
        freeze(find_root(args.dataset), args.out)
    else:
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(args.dataset) as z:
            base = Path(tmp).resolve()
            for entry in z.infolist():
                if not (base/entry.filename).resolve().is_relative_to(base):
                    raise ValueError('Unsafe ZIP path')
            z.extractall(base)
            freeze(find_root(base), args.out)
