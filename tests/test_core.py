import os, tempfile, time, unittest, subprocess, sys
from pathlib import Path
from unittest.mock import patch, Mock
from leftover.core import Entry, Monitor, History, group

def row(pid,ppid,name,cwd=None,born=100,user="me"):
    return Entry(pid,ppid,name,1000,1.0,born,user,cwd)
class GroupTests(unittest.TestCase):
    def test_group_and_parent_exit(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d,"package.json").touch()
            a,b=row(10,2,"code.exe",d,99),row(11,10,"node.exe",None)
            old=group([a,b],[],"me",set(),{10,11})
            self.assertTrue(Path(b.project).samefile(d))
            after=row(11,0,"node.exe")
            rest=group([after],old,"me",set(),{11})
            self.assertTrue(rest[0].candidate)
            self.assertTrue(rest[0].can_stop)
            new=row(11,0,"node.exe",None,101)
            self.assertFalse(group([new],old,"me",set(),{11})[0].candidate)
    def test_protected_and_other_user(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d,"pyproject.toml").touch()
            rows=[row(10,1,"python",d),row(12,1,"node",d,user="other"),row(14,1,"system",d)]
            self.assertEqual(group(rows,[],"me",{10},{10,12,14}),[])
    def test_live_child_can_be_attributed_and_stopped(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "pyproject.toml").write_text("[project]\nname='fixture'\n")
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"], cwd=d)
            try:
                monitor=Monitor()
                deadline=time.monotonic()+5
                found=None
                while time.monotonic()<deadline:
                    found=next((x for x in monitor.scan() if x.pid==child.pid),None)
                    if found: break
                    time.sleep(.1)
                self.assertIsNotNone(found)
                self.assertTrue(Path(found.project).samefile(d))
                self.assertTrue(found.can_stop)
                monitor.stop(found.pid,found.born)
                child.wait(timeout=5)
            finally:
                if child.poll() is None: child.terminate(); child.wait(timeout=5)
    def test_history(self):
        h=History(":memory:"); r=row(10,1,"node"); r.project="demo"; h.sample([r]); self.assertEqual(h.read()[0]["rss"],1000)
    def test_identity_change_never_terminates(self):
        m=Monitor(); r=row(998,1,"node"); r.can_stop=True; r.project="demo"; m.rows=[r]
        with patch("leftover.core.psutil.Process") as model:
            p=model.return_value;p.create_time.return_value=101
            with self.assertRaises(ValueError): m.stop(998,100)
            p.terminate.assert_not_called()
    def test_protected_process_refused(self):
        m=Monitor();r=row(os.getpid(),1,"python");r.can_stop=True;m.rows=[r]
        with self.assertRaises(ValueError): m.stop(r.pid,r.born)
if __name__=="__main__":unittest.main()
