"""Liga os testes deste repositório ao AssisScript e às linguagens de que ele depende.

Cada checkout é procurado primeiro na variável de ambiente, depois numa pasta
oculta dentro deste repositório (a CI usa essas) e por fim numa pasta irmã.
Todas as raízes entram no ASSIS_PATH, que tem prioridade sobre a stdlib
distribuída com o compilador: os testes usam ``std/*.assis`` destes repositórios.
"""
import importlib.util
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# (variável, pasta oculta, pasta irmã, arquivo que identifica o checkout)
CHECKOUTS = {
    'assisscript': ('ASSISSCRIPT_ROOT', '.assisscript', 'AssisScript', 'tests/test-evolution.py'),
    'htdl': ('HTDL_ROOT', '.htdl', 'Hypertext-Div-Language-HTDL-', 'std/htdl.assis'),
    'fluxstyle': ('FLUXSTYLE_ROOT', '.fluxstyle', 'FluxStyle-FS-', 'std/fluxstyle.assis'),
}
DEPENDENCIES = ['htdl', 'fluxstyle']


def find(name):
    variable, hidden, sibling, marker = CHECKOUTS[name]
    for candidate in [os.environ.get(variable), REPO / hidden, REPO.parent / sibling]:
        if candidate and (Path(candidate) / marker).is_file():
            root = Path(candidate).resolve()
            os.environ[variable] = str(root)
            return root
    raise SystemExit(f'{sibling} não encontrado: defina {variable} com um checkout do repositório')


def use_std_root(root):
    paths = [p for p in os.environ.get('ASSIS_PATH', '').split(os.pathsep) if p]
    root = str(Path(root).resolve())
    if root not in paths:
        paths.insert(0, root)
    os.environ['ASSIS_PATH'] = os.pathsep.join(paths)


ASSISSCRIPT = find('assisscript')
if 'ASSIS_BIN' not in os.environ:
    os.environ['ASSIS_BIN'] = str(ASSISSCRIPT / 'bin' / ('assis.exe' if os.name == 'nt' else 'assis'))
ROOTS = {name: find(name) for name in DEPENDENCIES}
for root in ROOTS.values():
    use_std_root(root)
use_std_root(REPO)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dependency_test(dependency, file_name):
    """Carrega um módulo de testes de uma dependência (ex.: ``htdl``, ``test-htdl-catalog.py``)."""
    module = load(Path(file_name).stem.replace('-', '_'), ROOTS[dependency] / 'tests' / file_name)
    use_std_root(REPO)
    return module
