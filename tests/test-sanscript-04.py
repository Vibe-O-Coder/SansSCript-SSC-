"""SSC 0.4: molas nos nove canais 3D do FluxStyle 0.5 (x, y, z, rotateX/Y/Z, scaleX/Y/Z)."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

_spec=importlib.util.spec_from_file_location('sanscript_02_tests',Path(__file__).with_name('test-sanscript-02.py'))
ssc02=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ssc02)
ssc01=ssc02.ssc01;ROOT=ssc02.ROOT;base=ssc02.base;gen=ssc02.gen;PX=ssc02.PX

H='ssc 0.4;\n'
NAMES=['x','y','z','rotateX','rotateY','rotateZ','scaleX','scaleY','scaleZ']
REST={6:(1024,32768),7:(1024,32768),8:(1024,32768),9:(1024,32768),10:(1024,32768),11:(1024,32768),12:(16,512),13:(16,512),14:(16,512)}

class SanScript04(ssc02.SanScript02):
    @classmethod
    def setUpClass(cls):
        cls.shared=tempfile.TemporaryDirectory(prefix='assis-ssc04-');cls.drivers=[]
        for mode,flags in [('optimized',[]),('reference',['--no-opt'])]:
            binary=Path(cls.shared.name)/(mode+'.exe')
            r=subprocess.run([str(base.COMPILER),'build',str(ROOT/'tests/fixtures/sanscript04-driver.assis'),'--safe','--debug','-o',str(binary),*flags],capture_output=True,timeout=60)
            if r.returncode:raise AssertionError(r.stderr.decode(errors='replace'))
            cls.drivers.append((mode,binary))

    def test_nine_3d_channels_follow_the_canonical_trajectories(self):
        springs=[('x','preset: snappy'),('y','frequency: 4Hz, dampingRatio: 0.8'),('z','preset: gentle'),('rotateX','preset: bouncy'),
                 ('rotateY','frequency: 2.5Hz, dampingRatio: 1'),('rotateZ','preset: slow'),('scaleX','preset: bouncy'),
                 ('scaleY','frequency: 6Hz, dampingRatio: 0.5'),('scaleZ','preset: Soft')]
        source=(H+'preset Soft { frequency: 3.5Hz; dampingRatio: 0.65; }\nmotion Cubo {\n'+
                ''.join(f'  spring(target: fs.target.{n}, {a}) -> presentation.{n};\n' for n,a in springs)+'}\nbind #card to Cubo;\n')
        raw=self.parse(source).decode().splitlines();self.assertEqual(raw[1],'0');self.assertEqual(raw[2],f'{511<<5} 9')
        rows=[line.split() for line in raw[3:]];self.assertEqual(len(rows),240)
        presets={'gentle':(131072,65536),'snappy':(393216,58982),'bouncy':(262144,26214),'slow':(65536,65536)}
        params={'x':presets['snappy'],'y':(262144,52429),'z':presets['gentle'],'rotateX':presets['bouncy'],'rotateY':(163840,65536),
                'rotateZ':presets['slow'],'scaleX':presets['bouncy'],'scaleY':(393216,32768),'scaleZ':(229376,42598)}
        starts=[0,0,0,0,0,0,PX,PX,PX];targets=[24*PX,-8*PX,3000*PX,90*PX,-45*PX,30*PX,98304,32768,131072]
        for i,name in enumerate(NAMES):
            axis=6+i;expected=gen.trajectory(ssc02.profile(*params[name]),starts[i],targets[i],240,REST[axis])
            for step,(row,(position,_,_)) in enumerate(zip(rows,expected),1):
                self.assertEqual((int(row[0]),int(row[1+i])),(0,position),(name,step))
        self.assertEqual(rows[0][10],'false')

    def test_names_need_0_4(self):
        one=lambda n:'motion C{spring(target:fs.target.'+n+',preset:gentle)->presentation.'+n+';}bind #card to C;'
        for n in NAMES:
            self.parse(H+one(n))
            for header in ['ssc 0.2;\n','ssc 0.3;\n']:self.parse(header+one(n),203)
        self.parse('ssc 0.5;'+one('x'),101)
        self.parse(H+'motion C{spring(target:fs.target.x,preset:gentle)->presentation.y;}',203)
        # 0.4 keeps worlds (0.3) and the 2D channels.
        self.parse(H+'world W { gravity: 0px, 900px; bounds: contain; body .b { restitution: 0.2; friction: 0.3; } } bind #card to W;')
        self.parse(H+'motion C{spring(target:fs.target.scale,preset:gentle)->presentation.scale;spring(target:fs.target.rotate,preset:slow)->presentation.rotate;}bind #card to C;')

    def test_presets_and_diagnostics(self):pass
    def test_five_channels_follow_the_canonical_trajectories(self):pass
    def test_header_gates_and_keeps_0_1(self):pass
    def test_bind_lists_and_one_producer_per_channel(self):pass
    def test_example_parses(self):pass
    def test_generator_is_bit_identical_to_python_mirror(self):pass
    def test_generator_accuracy_and_int64_bounds(self):pass


if __name__=='__main__':
    for cls in (ssc01.SanScript,base.Evolution):
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
