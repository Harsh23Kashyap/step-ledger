"""Prospective hash selection only; never evaluates a Jacobian or solver outcome."""
import hashlib,json,math,tempfile,zipfile
from fractions import Fraction
from pathlib import Path
import h5py
ROOT=Path(__file__).resolve().parents[1]
SALT='denis-global-ordering-v1'
PER_FILE=256
BLOCK_SIZE=16

def gmp_round_to_zero(rational):
    value=float(rational)
    assert math.isfinite(value)
    if abs(Fraction.from_float(value))>abs(rational):value=math.nextafter(value,0.)
    assert (value==0 or (value>0)==(rational>0)) and abs(Fraction.from_float(value))<=abs(rational)
    return value

if __name__=='__main__':
    inventory=json.loads((ROOT/'sources/hdf-inventory.json').read_text())
    manifest=[];private=[];files=[];rounded=0
    with zipfile.ZipFile(ROOT/'sources/reference-meshes.zip') as archive:
      for item in inventory:
        name=item['member'];metadata=item['metadata'];n=int(metadata['Dimension'][0]);nodes=int(metadata['NumberOfHighOrderNodes'][0]);count=int(metadata['NumberOfSimplices'][0]);stride=4*n*nodes
        selected=sorted(range(count),key=lambda row:hashlib.sha256(f'{SALT}|{name}|{row}'.encode()).digest())[:PER_FILE]
        assert len(selected)==PER_FILE
        with tempfile.NamedTemporaryFile(dir=ROOT/'sources',suffix='.hdf5',delete=False) as temp:
            path=Path(temp.name);digest=hashlib.sha256()
            with archive.open(name) as source:
                while chunk:=source.read(4*1024*1024):temp.write(chunk);digest.update(chunk)
        assert digest.hexdigest()==item['sha256']
        try:
          with h5py.File(path,'r') as f:
            assert f['Nodes'].shape==(stride*count,)
            for position,index in enumerate(selected):
                raw=[x.decode() if isinstance(x,bytes) else str(x) for x in f['Nodes'][index*stride:(index+1)*stride]]
                fractions=[Fraction(int(raw[i]),int(raw[i+1])) for i in range(0,len(raw),2)]
                cp=[gmp_round_to_zero(value) for value in fractions]
                rounded+=sum(Fraction.from_float(x)!=value for x,value in zip(cp,fractions))
                case={'id':name.replace('meshes/','').replace('.hdf5','')+f':{index:06d}','member':name,'source_row_zero_based':index,'source_file_sha256':item['sha256'],'dimension':n,'nodes_per_element':nodes,'block':position//BLOCK_SIZE,'raw_rational_row_sha256':hashlib.sha256(json.dumps(raw,separators=(',',':')).encode()).hexdigest(),'binary64_hex_sha256':hashlib.sha256(json.dumps([x.hex() for x in cp],separators=(',',':')).encode()).hexdigest()}
                manifest.append(case);private.append(dict(case,control_coordinates=cp))
        finally:path.unlink()
        files.append({'member':name,'source_count':count,'selected':len(selected),'blocks':len(selected)//BLOCK_SIZE,'dimension':n,'nodes':nodes,'sha256':item['sha256']});print(name,'selected',len(selected),flush=True)
    (ROOT/'inputs/cohort-manifest.json').write_text(json.dumps({'salt':SALT,'per_file':PER_FILE,'block_size':BLOCK_SIZE,'cases':manifest,'files':files,'total_selected':len(manifest),'nonexact_rational_conversions':rounded,'conversion':'GMP get_d-compatible binary64 truncation toward zero, verified by exact Fraction comparisons','batch_scope':'Authored blocks of released queries; no claim these queries share an original physical timestep.'},indent=2)+'\n')
    (ROOT/'sources/cohort-private.json').write_text(json.dumps(private,separators=(',',':'))+'\n')
    print('Selected',len(manifest),'without querying any solver outcome',flush=True)
