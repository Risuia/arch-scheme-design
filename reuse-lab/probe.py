"""Synthetic local compatibility check. Run without -O."""
import tempfile,sys
from pathlib import Path
import ezdxf,shapely,jsonschema
from ezdxf.disassemble import recursive_decompose
from shapely.geometry import box
from importlib.metadata import version
if not __debug__:raise SystemExit('enable assertions')
for k in ['ezdxf','shapely','jsonschema']:print(k,version(k))
with tempfile.TemporaryDirectory() as td:
    d=ezdxf.new('R2010')
    d.blocks.new('LEAF').add_line((0,0),(2,0))
    d.blocks.new('PARENT').add_blockref('LEAF',(3,0))
    d.modelspace().add_blockref('PARENT',(10,5),dxfattribs={'rotation':90})
    path=Path(td)/'model.dxf'
    d.saveas(path)
    data=ezdxf.readfile(path)
    line,=recursive_decompose(data.modelspace())
    assert line.dxf.start.isclose((10,8,0)) and line.dxf.end.isclose((10,10,0))
    assert len(data.modelspace().query('INSERT'))==1
    print('PASS nested block, rotation, roundtrip, source preserved')
a=box(0,0,5,5)
for x,expected in [(4,'overlap'),(5,'touch'),(7,'short'),(15,'clear')]:
    b=box(x,0,x+5,5)
    state='overlap' if a.intersection(b).area>0 else 'touch' if a.touches(b) else 'short' if a.distance(b)<10 else 'clear'
    assert state==expected
    print('PASS',state,a.distance(b),a.intersection(b).area)
schema={'type':'object','required':['unit','plans'],'properties':{'unit':{'const':'m'},'plans':{'type':'array','minItems':1,'items':{'type':'string','minLength':1},'uniqueItems':True}}}
v=jsonschema.Draft202012Validator(schema)
for data in [{},{'plans':[],'unit':'m'},{'plans':['A'],'unit':'mm'},{'plans':['A','A'],'unit':'m'}]:assert not v.is_valid(data)
assert v.is_valid({'plans':['A'],'unit':'m'})
print('PASS input contract 4 rejected 1 accepted')
