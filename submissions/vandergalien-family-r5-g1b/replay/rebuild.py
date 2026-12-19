"""Run the recorded construction and check the canonical matrix digest."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import numpy as np
import chain_search
import extend
import obligation_search
import roles

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('matrix')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    recipe = json.loads((here / 'recipes.json').read_text())[args.matrix]
    target = args.output.resolve()
    os.environ['CA_REPO'] = str(here.parents[2])
    os.environ['CA_EXPECTED_SHA'] = recipe['sha']
    job = dict(recipe, cap=recipe['n'] + 1)
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        for library in here.glob('*.so'):
            (scratch / library.name).symlink_to(library)
        os.chdir(scratch)
        result = scratch / 'result.txt'
        os.environ['CA_OUTPUT'] = str(result)
        if 'factors' in recipe:
            extend.CAP = {(recipe['k'], v): cap for v, cap in recipe['caps']}
            groups = [[(s, np.array(g, dtype=np.uint8)) for s, g in zip(factors, generators)]
                      for factors, generators in zip(recipe['factors'], recipe['generators'])]
            extend.emit(groups, recipe['seed'], recipe['rep'], recipe['parent']['file'])
        elif 'deleted_symbols' in recipe:
            job['level'] = len(recipe['fixed'])
            chain_search.jobs((job, recipe['rep']))
        elif 'role_sizes' in recipe:
            roles.run((job, recipe['rep']))
        else:
            obligation_search.run((job, recipe['rep'], recipe['attempts']))
        if not result.exists():
            raise RuntimeError('Construction did not produce the reviewed SHA-256')
        import shutil
        shutil.copyfile(result, target)
if __name__ == '__main__':
    main()
