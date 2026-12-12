from pathlib import Path
import hashlib,json,zipfile,sys
root=Path(__file__).resolve().parent
def check(folder):
    pins={name:h for h,name in (s.split() for s in (root/'SHA256SUMS.txt').read_text().splitlines())}
    if len(pins)!=6: raise ValueError('Expected six targets')
    for name,h in pins.items():
        p=folder/name
        if hashlib.sha256(p.read_bytes()).hexdigest()!=h: raise ValueError(name)
        with zipfile.ZipFile(p) as z:
            m=json.loads(z.read('manifest.json'))
            if z.testzip() or (m['version'],m['kernelVersion'])!=('0.3.0','2.5.49'): raise ValueError(name)
            for f in m['files']:
                data=z.read(f['path'])
                if len(data)!=f['bytes'] or hashlib.sha256(data).hexdigest()!=f['sha256']: raise ValueError(f['path'])
            print(name,m['target'],len(m['files']),p.stat().st_size)
if __name__=='__main__': check(Path(sys.argv[1]))
