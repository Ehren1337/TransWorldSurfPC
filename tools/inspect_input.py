"""Read-only disc identification; extract only the original root default.xbe."""
from pathlib import Path
from dataclasses import asdict
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
assert ROOT.name=='TransWorldSurfPC' and not ROOT.is_symlink() and not ROOT.is_junction()
SUPPORT=ROOT.parent/'temp-recomp/vendor/xboxrecomp-support'
sys.path.insert(0,str(SUPPORT))
from tools.xiso.xdvdfs import Xiso
from tools.xbe_parser.xbe_parser import XBEParser,export_json
image=ROOT/'ISO/TransWorld Surf (USA).iso'
legacy_image=ROOT/image.name
if not image.is_file() and legacy_image.is_file():
 image=legacy_image
before=(image.stat().st_size,image.stat().st_mtime_ns)
with Xiso(str(image)) as disc:
 entry=disc.find('default.xbe')
 assert entry is not None and not entry.is_dir and 0<entry.size<=64*1024*1024
 content=disc.read(entry);assert len(content)==entry.size and content[:4]==b'XBEH'
 files=[dict(path=(directory+'/'+item.name).lstrip('/'),sector=item.sector,bytes=item.size) for directory,item in disc.walk()]
 inventory=dict(image=image.name,image_bytes=before[0],partition_base=hex(disc.base),files=files,file_count=len(files),scope='Directory inventory only; files remain on read-only original ISO. Only default.xbe extracted.')
xbe=ROOT/'assets/retail/default.xbe';xbe.parent.mkdir(parents=True,exist_ok=True)
assert not xbe.is_symlink()
if xbe.exists():assert xbe.read_bytes()==content,'Existing XBE differs; preserve it'
else:
 with xbe.open('xb') as target:target.write(content)
parsed=XBEParser(str(xbe)).parse();research=ROOT/'research';research.mkdir(exist_ok=True)
for name,data in [('disc-inventory.json',inventory)]:
 path=research/name
 if path.exists():assert json.loads(path.read_text())==data
 else:path.write_text(json.dumps(data,indent=2)+'\n')
metadata=research/'xbe-metadata.json'
if not metadata.exists():export_json(parsed,str(metadata))
summary=dict(image=image.name,image_bytes=before[0],xbe_bytes=len(content),xbe_sha256=hashlib.sha256(content).hexdigest(),title=parsed.certificate.title_name,title_id=hex(parsed.certificate.title_id),retail=not parsed.header.is_debug,certificate_version=parsed.certificate.version,disc_number=parsed.certificate.disc_number,region_flags=hex(parsed.certificate.game_region),entry=hex(parsed.header.entry_point),libraries=[asdict(item) for item in parsed.libraries],sections=[item.name for item in parsed.sections],kernel_import_count=len(parsed.kernel_imports),partition_base=inventory['partition_base'],disc_files=len(files),original_image_unchanged=before==(image.stat().st_size,image.stat().st_mtime_ns),scope='Exact executable identity. Certificate version is not an external disc-revision database match; ISO size/mtime and read-only open are checked, not a full-disc byte hash.')
assert summary['original_image_unchanged']
(research/'input-identity.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))