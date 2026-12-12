# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(run(E)["conflicts"],[])
    def test_conflict(self):
        d=copy.deepcopy(E);d["observations"][1]["state"]="active";self.assertEqual(run(d)["conflicts"][0]["nodes"],["node-a","node-b"])
    def test_stale(self):
        self.assertFalse(run(dict(E,as_of=200))["observations"][0]["fresh"])
    def test_duplicate(self):
        self.assertRaises(ValueError,run,dict(E,observations=E["observations"]*2))
    def test_future(self):
        self.assertRaises(ValueError,run,dict(E,as_of=90))
    def test_persist(self):
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/"registry.sqlite");run(E,db);d=dict(E,observations=[dict(E["observations"][0],sequence=2,at=98,state="standby")]);self.assertEqual(run(d,db)["observations"][0]["state"],"standby")
