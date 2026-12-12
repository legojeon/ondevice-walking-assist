"""Download public evaluation inputs, preferably on the board with free space.

Only dataset inputs/provenance are saved here. Evaluation results go to stdout.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'.eval-deps'))


def sha(path, algorithm='sha256'):
    with path.open('rb') as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def download(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        partial = path.with_suffix(path.suffix + '.part')
        subprocess.run(['curl', '-fL', '--retry', '4', '--connect-timeout', '30',
                        '--speed-limit', '1024', '--speed-time', '90', '-C', '-',
                        '-o', str(partial), url], check=True)
        partial.rename(path)
    return dict(url=url, bytes=path.stat().st_size, sha256=sha(path))


def ranged_download(url, path, block=8*1024*1024):
    """Bounded parallel HTTP ranges; failed chunks resume without a full restart."""
    if path.exists():
        return dict(url=url, bytes=path.stat().st_size, sha256=sha(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=60) as response:
        size = int(response.headers['Content-Length'])
    parts = path.with_name(path.name+f'.chunks-{block}')
    parts.mkdir(exist_ok=True)
    legacy = path.with_name(path.name+'.chunks')
    if legacy.exists():
        for previous in legacy.iterdir():
            data = previous.read_bytes()
            start = int(previous.name)*(8*1024*1024)
            for offset in range(0, len(data), block):
                target = parts/str((start+offset)//block)
                if not target.exists():
                    target.write_bytes(data[offset:offset+block])
    old = path.with_suffix(path.suffix+'.part')
    if old.exists():
        with old.open('rb') as src:
            for index in range(old.stat().st_size//block):
                target = parts/str(index)
                data = src.read(block)
                if not target.exists():
                    target.write_bytes(data)
    def get(index):
        start, end = index*block, min(size, (index+1)*block)-1
        target = parts/str(index)
        if target.exists() and target.stat().st_size == end-start+1:
            return target
        for attempt in range(6):
            try:
                request = urllib.request.Request(url, headers={'Range': f'bytes={start}-{end}'})
                with urllib.request.urlopen(request, timeout=15) as response:
                    if response.headers.get('Content-Range') != f'bytes {start}-{end}/{size}':
                        raise ValueError('Server did not return requested byte range')
                    fragments = []
                    deadline = time.monotonic()+45
                    while True:
                        fragment = response.read(65536)
                        if not fragment:
                            break
                        fragments.append(fragment)
                        if time.monotonic() > deadline:
                            raise TimeoutError('Retry stalled chunk')
                    data = b''.join(fragments)
                if len(data) != end-start+1:
                    raise ValueError('Truncated range')
                target.write_bytes(data)
                return target
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(min(2**attempt, 10))
    count = (size+block-1)//block
    with ThreadPoolExecutor(max_workers=8) as pool:
        for index, _ in enumerate(pool.map(get, range(count)), 1):
            if index % 10 == 0 or index == count:
                print(json.dumps(dict(download=path.name, chunks=index, total=count)), flush=True)
    temporary = path.with_name(path.name+'.assembled')
    with temporary.open('wb') as dst:
        import shutil
        for index in range(count):
            with (parts/str(index)).open('rb') as src:
                shutil.copyfileobj(src, dst)
    temporary.rename(path)
    for item in parts.iterdir():
        item.unlink()
    parts.rmdir()
    if old.exists():
        old.unlink()
    return dict(url=url, bytes=size, sha256=sha(path))


def extract_zip(path, destination, selected, metadata_encoding=None):
    with zipfile.ZipFile(path, metadata_encoding=metadata_encoding) as archive:
        for member in archive.infolist():
            if not selected(member.filename) or member.is_dir():
                continue
            target = (destination / member.filename).resolve()
            if not target.is_relative_to(destination.resolve()):
                raise ValueError('Unsafe archive path')
            archive.extract(member, destination)


def coco(root):
    root.mkdir(parents=True, exist_ok=True)
    # Path-style HTTPS for the same official S3 bucket (dotted-host TLS mismatch).
    archives = [('https://s3.amazonaws.com/images.cocodataset.org/zips/val2017.zip', 'val2017.zip'),
                ('https://s3.amazonaws.com/images.cocodataset.org/annotations/annotations_trainval2017.zip',
                 'annotations_trainval2017.zip')]
    sources = []
    for url, name in archives:
        path = root / name
        sources.append(download(url, path))
        extract_zip(path, root, lambda n: n.startswith('val2017/') or
                    n == 'annotations/instances_val2017.json')
    metadata = json.loads((root/'annotations/instances_val2017.json').read_text())
    items = [dict(id=x['id'], image='val2017/'+x['file_name'],
                  width=x['width'], height=x['height']) for x in sorted(metadata['images'], key=lambda x: x['id'])]
    return dict(dataset='COCO val2017', sources=sources, items=items,
                annotations='annotations/instances_val2017.json',
                source_page='https://cocodataset.org/#download')


def diode(root):
    root.mkdir(parents=True, exist_ok=True)
    path = root/'val.tar.gz'
    source = ranged_download('https://diode-dataset.s3.us-east-1.amazonaws.com/val.tar.gz', path, block=2*1024*1024)
    actual = sha(path, 'md5')
    if actual != '5c895d09201b88973c8fe4552a67dd85':
        raise ValueError('DIODE archive MD5 differs from official source')
    source['md5'] = actual
    with tarfile.open(path) as archive:
        archive.extractall(root, filter='data')
    items = [dict(id=i, image=str(p.relative_to(root)),
                  depth=str(p.with_name(p.stem+'_depth.npy').relative_to(root)),
                  mask=str(p.with_name(p.stem+'_depth_mask.npy').relative_to(root)),
                  domain=p.relative_to(root).parts[1])
             for i, p in enumerate(sorted((root/'val').rglob('*.png')))]
    return dict(dataset='DIODE validation', sources=[source], items=items,
                source_page='https://diode-dataset.org/')


def coco_mirror(root):
    """Pinned COCO mirrors + restore 48 empty-annotation images omitted by parquet."""
    import pyarrow.parquet as pq
    root.mkdir(parents=True, exist_ok=True)
    ann = root/'annotations/instances_val2017.json'
    sources = [ranged_download('https://huggingface.co/datasets/merve/coco/resolve/'
               '9e50abcdc1361852f34841af4939cbcd2d37c92f/annotations/instances_val2017.json', ann)]
    metadata = json.loads(ann.read_text())
    assert len(metadata['images']) == 5000 and len(metadata['annotations']) == 36781
    by_id = {x['id']: x for x in metadata['images']}
    files = ['val-00000-of-00002-c4f2e391ee4aba11.parquet', 'val-00001-of-00002-7af5414a3b178949.parquet']
    for name in files:
        source = ranged_download('https://huggingface.co/datasets/detection-datasets/coco/resolve/'
                  'cf0b22332314a937e9dc8a1957b21725430bb41d/data/'+name, root/name)
        sources.append(source)
        for batch in pq.ParquetFile(root/name).iter_batches(batch_size=16, columns=['image_id', 'image', 'width', 'height']):
            for row in batch.to_pylist():
                item = by_id[row['image_id']]
                assert (row['width'], row['height']) == (item['width'], item['height'])
                target = root/'val2017'/item['file_name']
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(row['image']['bytes'])
    missing = [x for x in metadata['images'] if not (root/'val2017'/x['file_name']).exists()]
    def restore(item):
        return download('https://s3.amazonaws.com/images.cocodataset.org/val2017/'+item['file_name'], root/'val2017'/item['file_name'])
    with ThreadPoolExecutor(max_workers=8) as pool:
        restored = list(pool.map(restore, missing))
    items = [dict(id=x['id'], image='val2017/'+x['file_name'], width=x['width'], height=x['height'])
             for x in sorted(metadata['images'], key=lambda x: x['id'])]
    return dict(dataset='COCO val2017', sources=sources, restored_from_official=restored,
                items=items, annotations='annotations/instances_val2017.json',
                source_page='https://cocodataset.org/#download',
                transport='pinned public HF mirrors; missing negative images restored from original COCO host; no use of mirrored object annotations')


def camvid(root):
    root.mkdir(parents=True, exist_ok=True)
    provenance_path = root/'manifest.json'
    if provenance_path.exists():
        revision = json.loads(provenance_path.read_text())['revision']
    else:
        request = urllib.request.Request('https://api.github.com/repos/alexgkendall/SegNet-Tutorial/commits/master',
                                         headers={'User-Agent': 'visual-assist-quality-evaluation'})
        with urllib.request.urlopen(request, timeout=30) as response:
            revision = json.load(response)['sha']
    archive_path = root/'segnet-tutorial.tar.gz'
    source = download('https://codeload.github.com/alexgkendall/SegNet-Tutorial/tar.gz/'+revision, archive_path)
    with tarfile.open(archive_path) as archive:
        for member in archive:
            parts = Path(member.name).parts[1:]
            if not member.isfile() or not parts:
                continue
            relative = Path(*parts)
            selected = str(relative).startswith(('CamVid/test/', 'CamVid/testannot/')) or str(relative) in ('CamVid/test.txt', 'README.md')
            if selected:
                target = (root/relative).resolve()
                if not target.is_relative_to(root.resolve()):
                    raise ValueError('Unsafe archive path')
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as src, target.open('wb') as dst:
                    import shutil
                    shutil.copyfileobj(src, dst)
    items = []
    for i, line in enumerate((root/'CamVid/test.txt').read_text().splitlines()):
        image, mask = line.split()
        items.append(dict(id=i, image='CamVid/test/'+Path(image).name,
                          mask='CamVid/testannot/'+Path(mask).name))
    return dict(dataset='CamVid SegNet test', sources=[source], revision=revision, items=items,
                source_page='https://github.com/alexgkendall/SegNet-Tutorial',
                protocol='Direct shared classes only: road, pavement/sidewalk, pedestrian; void=11')


def da2k(root):
    root.mkdir(parents=True, exist_ok=True)
    path = root/'DA-2K.zip'
    source = ranged_download('https://huggingface.co/datasets/depth-anything/DA-2K/resolve/'
                             '528f83c26f02a6a7a11c5a036dfc9ee19907ebd9/DA-2K.zip', path)
    # Upstream archive contains UTF-8 Chinese filenames without the UTF-8 bit.
    extract_zip(path, root, lambda name: True, metadata_encoding='utf-8')
    annotation = next(root.rglob('annotations.json'))
    labels = json.loads(annotation.read_text())
    domains = {'indoor', 'outdoor', 'non_real', 'transparent_reflective', 'adverse_style', 'aerial', 'underwater', 'object'}
    items = []
    from PIL import Image
    for i, (name, pairs) in enumerate(sorted(labels.items())):
        image = annotation.parent/name
        assert image.is_file(), image
        domain = next(x for x in Path(name).parts if x in domains)
        with Image.open(image) as opened:
            width, height = opened.size
        items.append(dict(id=i, image=str(image.relative_to(root)), pairs=pairs, domain=domain,
                          width=width, height=height))
    return dict(dataset='DA-2K relative depth', sources=[source], items=items,
                source_page='https://github.com/DepthAnything/Depth-Anything-V2/blob/main/DA-2K.md')


def prepare(name, root):
    destination = root/('coco' if name == 'coco_mirror' else name)
    manifest = globals()[name](destination)
    for item in manifest['items']:
        for key in ('image', 'depth', 'mask'):
            if key in item:
                item[key+'_sha256'] = sha(destination/item[key])
    manifest['count'] = len(manifest['items'])
    path = destination/'manifest.json'
    path.write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(dict(dataset=name, count=manifest['count'], manifest=str(path),
                          sha256=sha(path), sources=manifest['sources'])), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('data/quality'))
    parser.add_argument('datasets', nargs='+', choices=('coco', 'coco_mirror', 'diode', 'camvid', 'da2k'))
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda name: prepare(name, args.root), args.datasets))
