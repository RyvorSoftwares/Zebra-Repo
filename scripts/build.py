from pathlib import Path
import bz2, gzip, hashlib, html, shutil, subprocess, re
from email.utils import formatdate
root=Path(__file__).resolve().parents[1]
out=root/'dist'
if out.exists(): shutil.rmtree(out)
shutil.copytree(root/'site',out)
(out/'debs').mkdir()
records,cards=[],[]
for path in sorted((root/'debs').glob('*.deb')):
    data=path.read_bytes()
    if len(data)>25*1024*1024: raise ValueError('Package exceeds Pages file size limit')
    if not re.fullmatch(r'[a-zA-Z0-9._+-]+\.deb',path.name): raise ValueError('Invalid package name')
    fields=subprocess.check_output(['dpkg-deb','-f',str(path)],text=True).strip()
    lines,skip=[],False
    for line in fields.splitlines():
        if not line.startswith((' ','\t')):
            skip=line.split(':',1)[0].lower() in {'filename','size','md5sum','sha1','sha256','sha512'}
        if not skip: lines.append(line)
    meta=dict(line.split(': ',1) for line in lines if ': ' in line and not line.startswith((' ','\t')))
    if meta.get('Architecture')!='iphoneos-arm': raise ValueError('Expected legacy iphoneos-arm package')
    records.append('\n'.join(lines)+f'\nFilename: ./debs/{path.name}\nSize: {len(data)}\nMD5sum: {hashlib.md5(data).hexdigest()}\nSHA1: {hashlib.sha1(data).hexdigest()}\nSHA256: {hashlib.sha256(data).hexdigest()}\n')
    name=html.escape(meta.get('Name',meta.get('Package',path.stem)))
    version=html.escape(meta.get('Version',''))
    cards.append(f'<p><strong>{name}</strong> — {version} <a href="debs/{path.name}">Download .deb</a></p>')
    shutil.copy2(path,out/'debs'/path.name)
packages='\n'.join(records).encode()
indexes={'Packages':packages,'Packages.gz':gzip.compress(packages,mtime=0),'Packages.bz2':bz2.compress(packages)}
release='Origin: Ryvor Softwares\nLabel: Ryvor Legacy Apps\nSuite: stable\nVersion: 1.0\nCodename: stable\nArchitectures: iphoneos-arm\nComponents: main\nDescription: Applications for legacy jailbroken iOS devices\nDate: '+formatdate(usegmt=True)+'\n'
for name,content in indexes.items(): (out/name).write_bytes(content)
for heading,hashfn in [('MD5Sum',hashlib.md5),('SHA1',hashlib.sha1),('SHA256',hashlib.sha256)]:
    release+=heading+':\n'+''.join(f' {hashfn(data).hexdigest()} {len(data)} {name}\n' for name,data in indexes.items())
(out/'Release').write_text(release)
page=out/'index.html'
page.write_text(page.read_text().replace('<!-- PACKAGE_LIST -->',''.join(cards) or '<p>No packages published yet.</p>'))
print(f'Indexed {len(records)} packages')
