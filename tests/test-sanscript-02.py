"""SSC 0.2: canonical integer generator, presets, scale/rotate/opacity channels and bind lists."""
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

_spec=importlib.util.spec_from_file_location('sanscript_01_tests',Path(__file__).with_name('test-sanscript.py'))
ssc01=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ssc01)
ROOT=ssc01.ROOT;base=ssc01.base
sys.path.insert(0,str(ROOT/'tools'))
import ssc_generator as gen  # noqa: E402

H='ssc 0.2;\n'
PX=65536
TABLE={(r['frequency_q'],r['damping_q']):r['matrix'] for r in json.loads((ROOT/'tests/fixtures/ssc-coefficients.json').read_text())['rows']}
REST={1:(1024,32768),2:(1024,32768),3:(16,512),4:(1024,32768),5:(64,512)}
def profile(f,d):return TABLE.get((f,d)) or gen.generate(f,d)

class SanScript02(ssc01.SanScript):
    @classmethod
    def setUpClass(cls):
        cls.shared=tempfile.TemporaryDirectory(prefix='assis-ssc02-');cls.drivers=[]
        for mode,flags in [('optimized',[]),('reference',['--no-opt'])]:
            binary=Path(cls.shared.name)/(mode+'.exe')
            r=subprocess.run([str(base.COMPILER),'build',str(ROOT/'tests/fixtures/sanscript02-driver.assis'),'--safe','--debug','-o',str(binary),*flags],capture_output=True,timeout=60)
            if r.returncode:raise AssertionError(r.stderr.decode(errors='replace'))
            cls.drivers.append((mode,binary))

    def test_generator_is_bit_identical_to_python_mirror(self):
        r=subprocess.run([str(base.COMPILER),'run',str(ROOT/'tests/fixtures/ssc-generator-driver.assis'),'--safe'],capture_output=True,timeout=120)
        self.assertEqual(r.returncode,0,r.stderr);lines=r.stdout.decode().split('\n')[:-1];self.assertEqual(len(lines),629)
        for line in lines:
            f,d,code,*m=map(int,line.split());expected=gen.generate(f,d)
            if expected is None:self.assertEqual(code,402,line)
            else:self.assertEqual((code,m),(0,expected),line)

    def test_generator_accuracy_and_int64_bounds(self):
        # Every canonical integer is within 0.55 of the real matrix for the same Q16 inputs, i.e.
        # correctly rounded except next to a tie. No intermediate overflows (the mirror checks int64).
        random.seed(20261214);worst=0
        points=[(f,d) for f in gen.FREQUENCY for d in gen.DAMPING]+[(random.randint(*gen.FREQUENCY),random.randint(*gen.DAMPING)) for _ in range(1500)]
        for f,d in points:
            for got,real in zip(gen.generate(f,d),gen.exact(f,d)):worst=max(worst,abs(got-float(real)))
        self.assertLess(worst,0.55)
        # On the frozen v1 grid the generator differs from the pinned table only by input quantization (a few units of m21).
        for (f,d),m in TABLE.items():
            self.assertTrue(all(abs(a-b)<=6 for a,b in zip(gen.generate(f,d),m)),(f,d))
        self.assertEqual(gen.generate(262144,52429),[64251,461,-290983,45727])

    def test_five_channels_follow_the_canonical_trajectories(self):
        source=(H+'preset Soft { frequency: 3.5Hz; dampingRatio: 0.65; }\nmotion Card {\n'
                '  spring(target: fs.target.offsetX, preset: Soft) -> presentation.offsetX;\n'
                '  spring(target: fs.target.offsetY, frequency: 4Hz, dampingRatio: 0.8) -> presentation.offsetY;\n'
                '  spring(target: fs.target.scale, preset: bouncy) -> presentation.scale;\n'
                '  spring(dampingRatio: 1, frequency: 2.5Hz, target: fs.target.rotate) -> presentation.rotate;\n'
                '  spring(target: fs.target.opacity, preset: gentle) -> presentation.opacity;\n}\nbind .nothing, #card to Card;\n')
        raw=self.parse(source).decode().splitlines();self.assertEqual(raw[2],'31 5');rows=[line.split() for line in raw[3:]];self.assertEqual(len(rows),240)
        plans={1:((229376,42598),0,24*PX),2:((262144,52429),0,-8*PX),3:((262144,26214),PX,98304),4:((163840,65536),0,90*PX),5:((131072,65536),PX,16384)}
        for axis,((f,d),start,target) in plans.items():
            expected=gen.trajectory(profile(f,d),start,target,240,REST[axis])
            for step,(row,(position,_,_)) in enumerate(zip(rows,expected),1):
                self.assertEqual((int(row[0]),int(row[axis])),(0,position),(axis,step))
            self.assertEqual(int(rows[-1][axis]),target)
        self.assertEqual(rows[0][6],'false');self.assertEqual(rows[-1][6],'true')
        # bouncy overshoots the scale target; gentle (critical) never overshoots opacity.
        self.assertGreater(max(int(row[3]) for row in rows),98304);self.assertGreaterEqual(min(int(row[5]) for row in rows),16384)

    def test_header_gates_and_keeps_0_1(self):
        one='motion Card{spring(target:fs.target.offsetY,frequency:4Hz,dampingRatio:0.8)->presentation.offsetY;}bind .card to Card;'
        self.parse(one);self.parse('ssc 0.1;'+one);self.parse(H+one)
        self.parse('ssc 0.4;'+one,101);self.parse('ssc 0.2 '+one,101)
        self.parse('preset P{frequency:2Hz;dampingRatio:1;}',101)
        self.parse('motion C{spring(target:fs.target.offsetY,preset:gentle)->presentation.offsetY;}',201)
        self.parse('motion C{spring(target:fs.target.scale,frequency:4Hz,dampingRatio:0.8)->presentation.scale;}',203)
        self.parse('motion C{}bind .a, .b to C;',101)
        # Off-grid parameters are S402 in 0.1 and valid in 0.2 through the generator.
        off='motion C{spring(target:fs.target.offsetY,frequency:3Hz,dampingRatio:0.65)->presentation.offsetY;}bind .card to C;'
        self.parse(off,402);self.parse(H+off)

    def test_presets_and_diagnostics(self):
        c=lambda args,ch='scale':'motion C{spring(target:fs.target.'+ch+','+args+')->presentation.'+ch+';}'
        for args in ['preset:gentle','preset:snappy','preset:bouncy','preset:slow','frequency:9.75Hz,dampingRatio:3.3']:self.parse(H+c(args))
        self.parse(H+'motion C{spring(preset:Mine,target:fs.target.rotate)->presentation.rotate;}preset Mine{dampingRatio:0.5;frequency:1.25Hz;}')
        for source,code in [(c('preset:gentle,frequency:2Hz'),201),(c('preset:gentle,dampingRatio:1'),201),(c('preset:wobbly'),205),
                            (c('preset:gentle,preset:slow'),201),(c('preset:4Hz'),101),(c('frequency:4Hz'),201),
                            ('preset gentle{frequency:2Hz;dampingRatio:1;}',205),('preset P{frequency:2Hz;dampingRatio:1;}preset P{frequency:2Hz;dampingRatio:1;}',205),
                            ('preset P{frequency:2Hz;}',201),('preset P{frequency:2Hz;dampingRatio:1;frequency:3Hz;}',201),('preset P{frequency:12Hz;dampingRatio:1;}',202),
                            ('preset P{frequency:2px;dampingRatio:1;}',204),('preset P{frequency:2Hz;dampingRatio:5;}',202),('motion preset{}',205),('motion bouncy{}',205),
                            (c('preset:gentle','opacity').replace('presentation.opacity','presentation.scale'),203),
                            (c('frequency:0.4Hz,dampingRatio:1'),202)]:
            self.parse(H+source,code)

    def test_bind_lists_and_one_producer_per_channel(self):
        m='motion A{spring(target:fs.target.scale,preset:gentle)->presentation.scale;}motion B{spring(target:fs.target.scale,preset:slow)->presentation.scale;}'
        self.parse(H+m+'bind #card, .card to A;')
        self.parse(H+m+'bind #card to A; bind .featured to B;',0,301)
        self.parse(H+m+'bind .x, #y, .featured to B; bind .nothing to A;')
        self.parse(H+m+'bind .x, to A;',101)

    def test_example_parses(self):
        self.parse((ROOT/'exemplos/0.2/cartao.sscr').read_text(encoding='utf-8'))

if __name__=='__main__':
    for cls in (ssc01.SanScript,base.Evolution):
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
