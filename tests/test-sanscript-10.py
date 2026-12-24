"""SSC 1.0: o cabeçalho `ssc 1.0;` congela tudo o que o 0.5 aceita (docs/SSC-1.0.md).

A suíte do 0.5 roda de novo com o cabeçalho 1.0 no lugar do 0.5."""
import importlib.util
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
source=(HERE/'test-sanscript-05.py').read_text(encoding='utf-8')
assert "H='ssc 0.5;\\n'" in source
spec=importlib.util.spec_from_loader('sanscript_10_from_05',loader=None,origin=str(HERE/'test-sanscript-05.py'))
ssc05=importlib.util.module_from_spec(spec);ssc05.__file__=str(HERE/'test-sanscript-05.py')
exec(compile(source.replace("H='ssc 0.5;\\n'","H='ssc 1.0;\\n'"),ssc05.__file__,'exec'),ssc05.__dict__)


class SanScript10(ssc05.SanScript05):
    def test_one_point_zero_header(self):
        self.assertTrue(ssc05.MESA.startswith('ssc 1.0;'))
        self.run_space('z','ssc 1.0;\nworld W { space: scene; body .a { fixed: true; } } bind #s to W;')
        for bad in ['ssc 1.1;','ssc 2.0;','ssc 0.6;','ssc 0.9;']:
            self.run_space('z',bad,101)



if __name__=='__main__':
    unittest.main(verbosity=2)
