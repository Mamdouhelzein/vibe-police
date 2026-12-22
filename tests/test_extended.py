"""Offline acceptance checks for the installed skill and published examples."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'vibe-police'
IDS = [f'{group}{n:02d}' for group in 'ID AB IN WEB DATA INT OPS SAFE'.split() for n in range(1,11)]
MARKER = 'PRIVATE_TEST_NOTE_123'
STATES = ['supported','unknown','gap','na']

class Extended(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(prefix='Vibe Police checks ')
        cls.addClassCleanup(cls.t.cleanup)
        cls.project = Path(cls.t.name)
        cls.installed = cls.project / '.agents' / 'skills' / 'vibe-police'
        shutil.copytree(SKILL,cls.installed)
        cls.helper = cls.installed / 'scripts' / 'coverage.py'

    def cli(self,*args,exitcode=0,helper=None):
        r = subprocess.run([sys.executable,'-B',str(helper or self.helper),*args],
                           cwd=self.project, capture_output=True,timeout=10)
        self.assertNotIn(MARKER.encode(),r.stderr+r.stdout)
        self.assertNotIn(b'Traceback',r.stderr+r.stdout)
        self.assertEqual(r.returncode,exitcode)
        return r.stdout.decode()

    def setUp(self):
        self.sheet = {'scope':'Synthetic sample '+MARKER,'controls':{
            k:{'status':STATES[i%4],'note':'مثال • test '+MARKER} for i,k in enumerate(IDS)}}
        self.rows = self.sheet['controls']

    def check(self,raw=None,valid=False):
        file = self.project / 'private test.json'
        content = json.dumps(self.sheet,ensure_ascii=False).encode() if raw is None else raw
        file.write_bytes(content)
        result = self.cli('check',str(file),exitcode=0 if valid else 2)
        self.assertEqual(file.read_bytes(),content)
        return result

    def test_init_exact_catalog_and_blank_rejection(self):
        raw=self.cli('init')
        data=json.loads(raw)
        self.assertEqual(list(data['controls']),IDS)
        self.assertEqual(data['scope'],'')
        self.assertTrue(all(v=={'status':'','note':''} for v in data['controls'].values()))
        self.check(raw.encode())

    def test_unicode_and_mixed_status_totals(self):
        result=self.check(valid=True)
        for state in STATES:
            self.assertIn(state+'=20',result)

    def test_each_control_required(self):
        for key in IDS:
            with self.subTest(key=key):
                row=self.rows.pop(key)
                self.check()
                self.rows[key]=row

    def test_each_note_required(self):
        for key in IDS:
            with self.subTest(key=key):
                prior=self.rows[key]['note']
                self.rows[key]['note']=' \t\n'
                self.check()
                self.rows[key]['note']=prior

    def test_all_statuses_for_every_id(self):
        for state in STATES:
            with self.subTest(state=state):
                for row in self.rows.values():
                    row['status']=state
                self.assertIn(state+'=80',self.check(valid=True))

    def test_row_types(self):
        for bad in [None,[],True,1,{},MARKER,{'status':'gap'},{'note':MARKER},
                    {'note':MARKER,'status':'gap','other':MARKER}]:
            with self.subTest(kind=type(bad).__name__):
                self.rows['ID01']=bad
                self.check()

    def test_fields(self):
        for field,bad_values in [('status',[None,1,True,{},[],MARKER,'GAP','open','']),
                                 ('note',[None,False,{},[],12,'','\u2002'])]:
            for bad in bad_values:
                with self.subTest(field=field,kind=type(bad).__name__):
                    self.rows['ID01']={'status':'gap','note':MARKER}
                    self.rows['ID01'][field]=bad
                    self.check()

    def test_document_types(self):
        for bad in [None,[],{},12,{'scope':MARKER,'controls':[]},dict(self.sheet,extra=True),
                    dict(self.sheet,scope=False),dict(self.sheet,scope=' \n')]:
            self.check(json.dumps(bad).encode())

    def test_unexpected_id(self):
        self.rows[MARKER]=self.rows['ID01']
        self.check()

    def test_duplicate_keys_at_every_level(self):
        raw=json.dumps(self.sheet)
        for key in ['scope','controls','ID01','note','status']:
            pattern=json.dumps(key)+':'
            self.assertIn(pattern,raw)
            self.check(raw.replace(pattern,pattern+'"'+MARKER+'",'+pattern,1).encode())

    def test_bad_files(self):
        for bad in [b'',b'\xff\xfe',b'{',b'[] trailing',b'['*2000+b']'*2000]:
            self.check(bad)
        self.cli('check',str(self.project/'absent.json'),exitcode=2)
        self.cli('check',str(self.project),exitcode=2)

    def test_usage(self):
        self.cli('--help')
        self.cli(exitcode=2)
        self.cli('check',exitcode=2)
        self.cli('unknown-command',exitcode=2)

    def test_corrupt_catalog(self):
        clone=self.project/'broken'
        shutil.copytree(self.installed,clone)
        catalog=clone/'references/controls.md'
        original=catalog.read_text(encoding='utf-8')
        for broken in ['',original.replace('| ID02 |','| ID01 |'),original.replace('| ID02 |','| invalid |'),original+'\n| AB50 | no evidence |']:
            catalog.write_text(broken,encoding='utf-8')
            self.cli('init',exitcode=2,helper=clone/'scripts/coverage.py')

    def test_documentation_and_links(self):
        refs=self.installed/'references'
        for path in [*self.installed.rglob('*.md'),ROOT/'README.md']:
            doc=path.read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)',doc):
                if not target.startswith('https://'):
                    self.assertTrue((path.parent/target.split('#')[0]).is_file(),target)
            mentioned=set(re.findall(r'\b(?:ID|AB|IN|WEB|DATA|INT|OPS|SAFE)\d{2}\b',doc))
            self.assertFalse(mentioned-set(IDS))
        research=(refs/'research.md').read_text(encoding='utf-8')
        self.assertEqual(len(set(re.findall(r'\]\((https://[^)]+)\)',research))),70)
        self.assertEqual(set(re.findall(r'^\| (A\d\d) ',research,re.M)),{f'A{i:02}' for i in range(1,11)})
        self.assertEqual(set(re.findall(r'\| (API\d+) ',research)),{f'API{i}' for i in range(1,11)})

    def test_published_sql_example(self):
        # Execute only the exact, manually inspected example in the tested revision.
        raw=(self.installed/'references/decisions.md').read_bytes().replace(b'\r\n',b'\n')
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'77cd2ae7b8fda9c180f0072460277697817979abb5fdc9a32ff3d7da6f98a658')
        snippet=raw.decode().split('```python\n')[1].split('```')[0]
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE notes(title TEXT, tenant_id INTEGER, author TEXT, created_at INTEGER)')
        db.executemany('INSERT INTO notes VALUES (?,?,?,?)',
                       [('B',1,"O\'Neil",1),('A',1,"O\'Neil",2),('C',2,"O\'Neil",0),('D',1,'Another',3)])
        def query(sort):
            scope={'tenant_id':1,'author':"O\'Neil",'sort':sort,'connection':db,
                   '__builtins__':{'ValueError':ValueError}}
            exec(snippet,scope)
            return scope['rows']
        self.assertEqual(query('recent'),[('B',),('A',)])
        self.assertEqual(query('title'),[('A',),('B',)])
        statements=[]
        db.set_trace_callback(statements.append)
        with self.assertRaises(ValueError):
            query('unsupported')
        self.assertEqual(statements,[])

if __name__=='__main__':
    unittest.main(verbosity=2)
