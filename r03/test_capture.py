import tempfile,unittest,subprocess
from recover import *
class Test(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
  self.base=Path(tmp.name);self.p=self.base/'data'
 def test_quota(self):
  s=Store(self.p,6000)
  with self.assertRaises(Full):
   for i in range(1000):s.write('market',t=i)
  self.assertLessEqual(size(self.p),6000)
  self.assertTrue(list(self.p.glob('*.limit')))
  scan(self.p)
 def test_crash(self):
  code="from capture import *;s=Store(Path(sys.argv[1]));s.write('start');s.write('market',t=123);s.write('frame',raw='{}');os._exit(9)"
  self.assertEqual(subprocess.run([sys.executable,'-c',code,str(self.p)]).returncode,9)
  self.assertEqual(scan(self.p)[0],{123})
  s=Store(self.p);s.write('start');s.write('resolution',t=123);s.write('stop')
  self.assertEqual(scan(self.p)[0],set())
 def test_damaged(self):
  s=Store(self.p);s.write('start');s.write('market',t=22);s.write('stop')
  p=sorted((self.p/'raw').glob('*/*.zst'))[-1]
  with p.open('ab') as f:f.write(b'X')
  with self.assertRaises(ValueError):scan(self.p)
  dst=self.base/'recovered';recover(self.p,dst);self.assertEqual(scan(dst)[0],{22})
  with self.assertRaises(ValueError):recover(self.p,dst)
 def test_orphan(self):
  s=Store(self.p);s.write('start')
  exclusive(self.p/'raw'/'2000-01-01'/'x.zst',b'x')
  with self.assertRaises(ValueError):scan(self.p)
 def test_day(self):
  s=Store(self.p);s.write('a',ns=1);s.write('b',ns=86400*10**9);s.seal()
  self.assertEqual(len(list((self.p/'raw').iterdir())),2);scan(self.p)
 def test_bounds(self):
  with self.assertRaises(ValueError):run(self.p,61,32,False)
  with self.assertRaises(ValueError):run(self.p,10,999,False)
if __name__=='__main__':unittest.main()
