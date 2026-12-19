"""True volumetric ink for the off-line Blender file. Convert the same 224 x
184 x 184 pigment simulation used by ink.frag to density grids in OpenVDB.
"""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
import openvdb as vdb
import bpy
DIR=DCC/'缓存'/'钴蓝'
FIRST=DIR/'pigment_0001.vdb'
WIDTH=.0204
MIN=np.array([-2.294,-4.012,-1.726])
def bake(start=1,stop=86):
    DIR.mkdir(exist_ok=True,parents=True)
    bpy.context.preferences.filepaths.temporary_directory=str(TMP/'temp')
    here=Path.cwd()
    try:
        os.chdir(DIR)
        expected=0
        for f in range(start,stop+1):
            time=min(84.994,f-.5);base=int(time)
            a,b=(np.load(SIM/'cobalt'/f'{i:03d}.npy').astype('f') for i in (base,base+1))
            v=blend(a,b,time-base)/255.
            # real padded voxels, corner of the first cell = shader origin
            rho=np.ascontiguousarray(v.T*v.T)
            rho[rho<.00037]=0.
            grid=vdb.FloatGrid()
            grid.name='density'
            grid.gridClass=vdb.GridClass.FOG_VOLUME
            grid.saveFloatAsHalf=True
            tr=vdb.createLinearTransform(WIDTH)
            tr.postTranslate(tuple(MIN+.5*WIDTH))
            grid.transform=tr
            grid.copyFromArray(rho)
            name=f'pigment_{f:04d}.vdb'
            vdb.write(name,grid)
            m=Path(name).stat().st_size
            expected+=m
            if f%12==1 or f==stop:
                fresh=vdb.read(name,'density')
                assert fresh.activeVoxelCount()==grid.activeVoxelCount()
                s=np.unravel_index(rho.argmax(),rho.shape)
                assert abs(fresh.getConstAccessor().getValue(tuple(int(n) for n in s))-rho[s])<.001
                assert np.allclose(fresh.transform.indexToWorld((0.,0.,0.)),MIN+WIDTH*.5)
                print(name,grid.activeVoxelCount(),m,flush=True)
        print('Ink',stop-start+1,'frames',expected,'bytes')
    finally:os.chdir(here)
if __name__=='__main__':bake()
