"""SSC 0.5: mundos físicos dentro de uma scene 3D (esferas, caixas, planos fixos, gravidade em unidades de cena)."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

_spec=importlib.util.spec_from_file_location('sanscript_01_tests',Path(__file__).with_name('test-sanscript.py'))
ssc01=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ssc01)
ROOT=ssc01.ROOT;base=ssc01.base
U=65536
H='ssc 0.5;\n'
MESA=H+'''world Mesa {
    space: scene;
    gravity: 0, -9.8, 0;
    bounds: 4, 4, 4;
    floor: -0.5;
    body .piece { restitution: 0.3; friction: 0.5; draggable: true; }
    body .ground { fixed: true; }
}
bind #s to Mesa;
'''

class SanScript05(unittest.TestCase):
    """Scene #s: #a sphere (radius 0.5) at y = 2, #b box (half 0.5) at x = 3 (or under #a when stacked), #c plane 8 x 8 at y = 0."""
    @classmethod
    def setUpClass(cls):
        cls.shared=tempfile.TemporaryDirectory(prefix='assis-ssc05-');cls.drivers=[]
        for mode,flags in [('optimized',[]),('reference',['--no-opt'])]:
            binary=Path(cls.shared.name)/(mode+'.exe')
            r=subprocess.run([str(base.COMPILER),'build',str(ROOT/'tests/fixtures/sanscript-space-driver.assis'),'--safe','--debug','-o',str(binary),*flags],capture_output=True,timeout=120)
            if r.returncode:raise AssertionError(r.stderr.decode(errors='replace'))
            cls.drivers.append((mode,binary))

    @classmethod
    def tearDownClass(cls):cls.shared.cleanup()

    def run_space(self,scenario,source=MESA,code=0):
        outputs=[]
        for mode,binary in self.drivers:
            r=subprocess.run([str(binary)],input=(scenario+'\n'+source).encode(),capture_output=True,timeout=60)
            self.assertEqual((r.returncode,r.stderr),(0,b''),(mode,source[:200]));outputs.append(r.stdout)
        self.assertEqual(outputs[0],outputs[1])   # mesmo resultado bit a bit com e sem otimização
        lines=[l.split() for l in outputs[0].decode().splitlines()];self.assertEqual(int(lines[0][0]),code,(source,lines[0]));return lines

    def states(self,lines):
        return [tuple(int(v)/U for v in l[:6])+(l[6]=='true',) for l in lines if len(l)==7 and l[6] in ('true','false')]

    def test_grammar(self):
        self.run_space('z',MESA)
        self.run_space('z',H+'world W { space: scene; } bind #s to W;')
        self.run_space('z',H+'world W { space: page; gravity: 0px, 900px; } bind #s to W;')
        for source,code in [('world W { gravity: 0px, 1px; space: scene; }',201),('world W { space: scene; gravity: 0px, 1px, 0px; }',204),
                            ('world W { space: scene; gravity: 0, 1; }',101),('world W { space: scene; gravity: 0, 2000, 0; }',202),
                            ('world W { space: scene; bounds: 0, 1, 1; }',202),('world W { space: scene; bounds: contain; }',204),
                            ('world W { space: scene; floor: 5; bounds: 4, 4, 4; }',202),('world W { space: scene; floor: -5; }',0),
                            ('world W { space: scene; floor: -9; }',202),('world W { space: volume; }',204),('world W { floor: 0; }',201),
                            ('world W { space: scene; floor: 0; floor: 0; }',201),('world W { body .a { fixed: true; } }',201),
                            ('world W { space: scene; body .a { fixed: maybe; } }',204),('world W { space: scene; space: scene; }',201)]:
            self.run_space('z',H+source,code)
        # space e fixed só existem no 0.5.
        self.run_space('z','ssc 0.4;\nworld W { space: scene; }',201)
        self.run_space('z','ssc 0.6;',101)
        # O exemplo publicado é válido (#s no lugar de #mesa, classes do driver).
        example=(ROOT/'exemplos/0.5/mesa.sscr').read_text(encoding='utf-8')
        self.run_space('z',example.replace('#mesa','#s').replace('.peca','.piece').replace('.tampo','.ground'))

    def test_bodies_and_regions(self):
        lines=self.run_space('z')
        self.assertEqual(lines[1],['0','3']);self.assertEqual(lines[2],['0'])
        self.assertEqual(lines[3],['0','0','0','301','3'])          # a, b, plano fixo; a de novo é 301
        page=self.run_space('z',H+'world W { gravity: 0px, 10px; } bind #s to W;')
        self.assertEqual(page[1],['0','2']);self.assertEqual(page[2],['403'])   # mundo de página não vira Space

    def test_fall_rest_on_floor_and_plane(self):
        # Sem plano: a esfera cai até o floor (-0.5) e para com o centro em 0.
        states=self.states(self.run_space('f',MESA.replace('body .ground { fixed: true; }','')))
        ax,ay,az,bx,by,bz,asleep=states[-1]
        self.assertAlmostEqual(ay,0,delta=0.02);self.assertAlmostEqual(by,0,delta=0.02);self.assertTrue(asleep)
        self.assertEqual((ax,az,bx,bz),(0,0,3,0))
        # Com o plano em y = 0 (fixo, laje embaixo da superfície), os dois repousam em cima dele.
        ax,ay,az,bx,by,bz,asleep=self.states(self.run_space('f'))[-1]
        self.assertAlmostEqual(ay,0.5,delta=0.02);self.assertAlmostEqual(by,0.5,delta=0.02);self.assertTrue(asleep)
        # A queda é contínua e não atravessa o chão.
        for s in self.states(self.run_space('f')):
            self.assertGreaterEqual(s[1],0.5-0.02);self.assertGreaterEqual(s[4],0.5-0.02)

    def test_stack_sphere_on_box(self):
        ax,ay,az,bx,by,bz,asleep=self.states(self.run_space('k'))[-1]
        self.assertAlmostEqual(by,0.5,delta=0.02)          # caixa no plano
        self.assertAlmostEqual(ay,1.5,delta=0.03)          # esfera em cima da caixa
        self.assertTrue(asleep)

    def test_settle_opens_at_rest(self):
        lines=self.run_space('z')
        self.assertLess(int(lines[4][0]),1200)
        ax,ay,az,bx,by,bz,asleep=self.states(lines)[-1]
        self.assertTrue(asleep);self.assertAlmostEqual(ay,0.5,delta=0.02)

    def test_drag_and_throw(self):
        lines=self.run_space('t')
        moves=[l for l in lines if len(l)==2]
        self.assertIn(['0','0','204'],lines)        # b não pode ser agarrado com a na mão
        states=self.states(lines)
        held=states[:12];self.assertAlmostEqual(held[-1][0],12*0.125,delta=0.01)   # segue o ponteiro
        after=states[12:]
        self.assertGreater(after[5][0],held[-1][0])        # continua andando depois de soltar
        self.assertGreater(max(s[3] for s in after),3)    # empurrou a caixa
        for s in after:
            self.assertLessEqual(s[0],3.5+0.01);self.assertLessEqual(s[3],3.5+0.01)   # paredes em x = 4
        self.assertTrue(after[-1][6])

    def test_reduced_motion(self):
        states=self.states(self.run_space('r'))
        held=states[:12];self.assertAlmostEqual(held[-1][0],3-0.5-0.5,delta=0.02)   # vai direto, mas não entra na caixa
        rest=states[12:]
        self.assertTrue(all(s[:6]==rest[0][:6] for s in rest))                         # soltar não arremessa

    def test_spheres_and_deterministic_settle(self):
        src=H+'''world W { space: scene; gravity: 0, -9.8, 0; bounds: 4, 4, 4; floor: -0.5; body .piece { restitution: 0.8; } }
bind #s to W;
'''
        a=self.run_space('f',src);b=self.run_space('f',src)
        self.assertEqual(a,b)
        peaks=[s[1] for s in self.states(a)]
        # Quica (restitution 0.8): sobe de novo depois de tocar o chão.
        low=min(range(len(peaks)),key=lambda i:peaks[i])
        self.assertGreater(max(peaks[low:]),0.5)


if __name__=='__main__':
    unittest.main(verbosity=2)
