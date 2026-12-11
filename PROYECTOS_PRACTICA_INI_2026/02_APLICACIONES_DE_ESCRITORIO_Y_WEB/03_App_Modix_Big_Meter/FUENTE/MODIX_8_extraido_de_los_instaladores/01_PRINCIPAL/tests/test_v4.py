import math, unittest
from modix_core import DuetClient

class TestLiveControls(unittest.TestCase):
    def setUp(self):
        self.duet=DuetClient('192.168.1.9')
        self.sent=[]
        self.duet.req=lambda path,params=None,timeout=0,**kwargs: (self.sent.append((path,params)) or {'err':0})
    def test_speed_and_flow_validated(self):
        self.assertEqual(self.duet.tune('speed',90)['command'],'M220 S90')
        self.assertEqual(self.duet.tune('flow',105)['command'],'M221 S105')
        with self.assertRaises(ValueError):self.duet.tune('speed',190)
        with self.assertRaises(ValueError):self.duet.tune('flow',20)
        with self.assertRaises(ValueError):self.duet.tune('speed',float('nan'))
        self.assertEqual(len(self.sent),2)
    def test_fan_and_active_tool_limits(self):
        self.assertEqual(self.duet.tune('fan',75)['command'],'M106 P0 S0.750')
        self.assertEqual(self.duet.tune('nozzle_temp',212,2)['command'],'M568 P2 S212')
        with self.assertRaises(ValueError):self.duet.tune('nozzle_temp',220,None)
        with self.assertRaises(ValueError):self.duet.tune('nozzle_temp',300,0)
        with self.assertRaises(ValueError):self.duet.tune('console',100)
        self.assertEqual(len(self.sent),2)

if __name__=='__main__': unittest.main()
