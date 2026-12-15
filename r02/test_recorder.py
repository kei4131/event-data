import unittest,tempfile
from recorder import *
from settle import backfill
from unittest.mock import patch
class RecorderTest(unittest.TestCase):
 def setUp(self):
  self.s=State(dict(t=100,end=400,condition='X',tokens=['up','dn']))
  self.temp=tempfile.TemporaryDirectory()
  self.addCleanup(self.temp.cleanup)
  self.root=Path(self.temp.name)
 def snap(self,tok='up',seq=40):
  return self.s.accept(dict(event_type='book',timestamp=100000,asset_id=tok,seq=seq,epoch='e' if seq else None,bids=[],asks=[]),100000)
 def delta(self,seq,epoch='e',ms=100100):
  return self.s.accept(dict(event_type='price_change',timestamp=100100,price_changes=[dict(asset_id=t,seq=seq,epoch=epoch) for t in ['up','dn']]),ms)
 def test_cursor(self):
  self.assertFalse(self.delta(40)['usable'])
  self.assertFalse(self.snap()['synced'])
  self.assertTrue(self.snap('dn')['usable'])
  self.assertEqual([v[-1] for v in self.delta(41)['entries']],['update']*2)
  self.assertEqual(self.snap(seq=37)['entries'][0][-1],'old_snapshot')
  self.assertEqual(self.delta(41)['entries'][0][-1],'duplicate')
  self.assertTrue(self.delta(43)['gap'])
  self.assertFalse(self.snap()['synced'])
  self.snap('dn')
  self.assertTrue(self.delta(41,'other')['gap'])
 def test_clock(self):
  self.snap(seq=None);self.snap('dn',None)
  self.assertTrue(self.delta(None,None)['usable'])
  self.assertTrue(self.delta(700)['usable'])
  self.assertFalse(self.delta(701,ms=103000)['usable'])
  self.assertTrue(self.delta(None,None)['gap'])
 def test_restart(self):
  s=Store(self.root);s.write('market',ns=1,t=100);s.write('stop',ns=86400*10**9);s.seal()
  self.assertEqual(verify(self.root),({100},0))
  with patch.object(Polymarket,'lookup',return_value=dict(t=100,payout=['0','1'])) as lookup:
   backfill(self.root);backfill(self.root);lookup.assert_called_once()
  self.assertEqual(verify(self.root),(set(),0))
  with s.path.open('ab') as f:f.write(b'x')
  with self.assertRaises(ValueError):verify(self.root)
 def test_unsealed(self):
  s=Store(self.root);s.write('start');s.file.close()
  self.assertEqual(verify(self.root)[1],1)
 def test_disabled(self):
  for a in [Predict,Gate]:
   with self.assertRaises(PermissionError):a.connect([])
if __name__=='__main__':unittest.main()
