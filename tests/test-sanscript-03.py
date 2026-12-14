"""SSC 0.3: bounded physical worlds (gravity, walls, box collisions, drag and throw, rest)."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

_spec=importlib.util.spec_from_file_location('sanscript_01_tests',Path(__file__).with_name('test-sanscript.py'))
ssc01=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ssc01)
ROOT=ssc01.ROOT;base=ssc01.base
PX=65536
H='ssc 0.3;\n'
BENCH=H+'''world Bench {
    gravity: 0px, 900px;
    bounds: contain;
    body .piece { restitution: 0.3; friction: 0.4; draggable: true; }
}
bind #bench to Bench;
'''

class SanScript03(ssc01.SanScript):
    """Region #bench is 400 x 300 px; bodies #a at (20,20) and #b at (200,120) (or (20,120) when stacked), 50 x 50 px."""
    @classmethod
    def setUpClass(cls):
        cls.shared=tempfile.TemporaryDirectory(prefix='assis-ssc03-');cls.drivers=[]
        for mode,flags in [('optimized',[]),('reference',['--no-opt'])]:
            binary=Path(cls.shared.name)/(mode+'.exe')
            r=subprocess.run([str(base.COMPILER),'build',str(ROOT/'tests/fixtures/sanscript-world-driver.assis'),'--safe','--debug','-o',str(binary),*flags],capture_output=True,timeout=60)
            if r.returncode:raise AssertionError(r.stderr.decode(errors='replace'))
            cls.drivers.append((mode,binary))

    def parse(self,source,code=0,binding=0):
        self.run_world('z',source,code)

    def run_world(self,scenario,source=BENCH,code=0):
        outputs=[]
        for mode,binary in self.drivers:
            r=subprocess.run([str(binary)],input=(scenario+'\n'+source).encode(),capture_output=True,timeout=30)
            self.assertEqual((r.returncode,r.stderr),(0,b''),(mode,source[:200]));outputs.append(r.stdout)
        self.assertEqual(outputs[0],outputs[1])
        lines=[l.split() for l in outputs[0].decode().splitlines()];self.assertEqual(int(lines[0][0]),code,(source,lines[0]));return lines

    def states(self,lines):
        return [(int(l[0])/PX,int(l[1])/PX,int(l[2])/PX,int(l[3])/PX,l[4]=='true') for l in lines if len(l)==5 and l[4] in ('true','false')]

    def inside(self,states,bx=200):
        for ax,ay,bx_,by,_ in states:
            self.assertTrue(-20<=ax<=330 and -20<=ay<=230,(ax,ay));self.assertTrue(-bx<=bx_<=350-bx and -120<=by<=130,(bx_,by))

    def test_grammar_and_diagnostics(self):
        self.parse(BENCH);self.parse(H+'world W { body #a { } } bind .x, #y to W;')
        self.parse(H+'world W { gravity: -10px, 0px; } motion M { spring(target: fs.target.offsetY, preset: gentle) -> presentation.offsetY; } bind .a to W; bind .b to M;')
        for source,code in [('world W { gravity: 0, 600px; }',204),('world W { gravity: 0px; }',101),('world W { gravity: 0px, 20000px; }',202),
                            ('world W { gravity: 0px, 1px; gravity: 0px, 1px; }',201),('world W { bounds: open; }',101),('world W { mass: 1; }',201),
                            ('world W { body .a { restitution: 1.5; } }',202),('world W { body .a { friction: 3; } }',202),('world W { body .a { draggable: yes; } }',204),
                            ('world W { body .a { restitution: 0.1; restitution: 0.2; } }',201),('world W { body a { } }',101),('world W {} world W {}',205),
                            ('motion W {} world W {}',205),('world W {} motion W {}',205),('world body {}',205),('motion world {}',205),('body .a {}',101)]:
            self.parse(H+source,code)
        self.parse('ssc 0.2;world W {}',101);self.parse('ssc 0.2;motion M{spring(target:fs.target.offsetY,frequency:4px,dampingRatio:1)->presentation.offsetY;}',204)

    def test_example_parses(self):
        self.parse((ROOT/'exemplos/0.3/bancada.sscr').read_text(encoding='utf-8'))

    def test_region_and_bodies(self):
        lines=self.run_world('z')
        self.assertEqual(lines[1],['0','-1']);self.assertEqual(lines[2],['0'])
        # #a and #b are bodies, #c (class label) is not (1), #a twice is S301; two bodies in the world.
        self.assertEqual(lines[3],['0','0','1','301','2'])
        self.assertEqual(self.run_world('z',H+'world W {} bind .piece to W;')[1],['-1','0'])

    def test_free_fall_lands_bounces_and_sleeps(self):
        states=self.states(self.run_world('f'));self.assertEqual(len(states),360);self.inside(states)
        # Gravity 900 px/s^2: after one step v = 7.5 px/s and the body moved 7.5/120 px.
        self.assertAlmostEqual(states[0][1],7.5/120,places=3)
        # Both bodies reach the floor of the 300 px region (layout y + offset + 50 = 300) and bounce once.
        self.assertEqual(states[-1],(0,230,0,130,True))
        landing=next(i for i,s in enumerate(states) if s[3]>=130);self.assertLess(min(s[3] for s in states[landing:landing+40]),129)
        self.assertTrue(all(s[0]==0 and s[2]==0 for s in states))  # no sideways drift without contact

    def test_settle_opens_the_page_at_rest(self):
        lines=self.run_world('z');steps=int(lines[4][0]);self.assertTrue(0<steps<=1200)
        self.assertEqual(self.states(lines),[(0,230,0,130,True)])

    def test_stack_comes_to_rest(self):
        states=self.states(self.run_world('s'));self.inside(states,20)
        self.assertEqual([round(v,2) for v in states[-1][:4]]+[states[-1][4]],[0,180,0,130,True])  # #a rests on top of #b

    def test_drag_follows_pointer_and_throw_keeps_momentum(self):
        lines=self.run_world('r');states=self.states(lines)
        self.assertEqual(lines[5],['0','0','204'])  # grab #a; #b cannot be grabbed while holding #a
        # Reduced motion: the dragged body follows the pointer exactly and nothing else animates.
        for i,s in enumerate(states[:12],1):self.assertEqual(s[:4],(20*i,155-10*i,0,130))
        self.assertTrue(all(s[:4]==(240,35,0,130) for s in states[12:]))
        thrown=self.states(self.run_world('t'));self.inside(thrown)
        self.assertGreater(thrown[11][0],150);self.assertGreater(max(s[0] for s in thrown[12:]),thrown[11][0]-1)
        self.assertEqual(thrown[-1][1],230);self.assertTrue(thrown[-1][4])

    def test_protected_body_is_an_immovable_obstacle(self):
        lines=self.run_world('p');self.assertEqual(lines[4],['0'])
        states=self.states(lines);self.assertTrue(all(s[2]==0 and s[3]==0 for s in states));self.assertEqual(states[-1][:2],(0,230))

if __name__=='__main__':
    for cls in (ssc01.SanScript,base.Evolution):
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
