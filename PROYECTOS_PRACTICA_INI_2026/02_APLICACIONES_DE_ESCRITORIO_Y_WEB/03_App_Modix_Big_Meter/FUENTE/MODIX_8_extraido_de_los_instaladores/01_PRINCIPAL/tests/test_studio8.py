import sys,time,unittest,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from print_alerts import PrintAlerts
from vision_monitor import VisionMonitor
from resilient_poll import ResilientPoller
from PyQt5 import QtCore as C

class Studio8Tests(unittest.TestCase):
    def test_confirmed_and_visual_alerts_are_distinct_and_not_repeated(self):
        alerts=PrintAlerts();live={'state':{'status':'processing','currentTool':0},'heat':{'heaters':[{'state':'fault'}]},'sensors':{'filamentMonitors':[{'status':'tooLittleMovement'}]}};tools=[{'number':0,'extruders':[0]}];vision={'state':'suspected_failure'};active,new=alerts.update(live,{},tools,vision=vision);self.assertTrue(next(a for a in active if a['key']=='heater-0')['confirmed']);self.assertFalse(next(a for a in active if a['key']=='vision')['confirmed']);self.assertTrue(next(a for a in active if a['key']=='filament-0')['confirmed']);self.assertTrue(new);self.assertFalse(alerts.update(live,{},tools,vision=vision)[1])
    def test_inactive_extruder_failure_does_not_trigger_active_filament_alarm(self):
        center=PrintAlerts();live={'state':{'status':'processing','currentTool':3},'sensors':{'filamentMonitors':[{'status':'noFilament'},{'status':'ok'}]}};active,_=center.update(live,{},[{'number':3,'extruders':[1]}]);self.assertFalse(any(a['key'].startswith('filament-') for a in active))
    def test_no_connection_error_before_operator_connects(self):
        self.assertFalse(PrintAlerts().update({}, {}, [],{'state':'disconnected'})[0]);self.assertTrue(PrintAlerts().update({}, {}, [],{'state':'offline'})[0])
    def test_aborted_print_stays_visible_until_next_print(self):
        center=PrintAlerts();center.update({'state':{'status':'processing'}},{},[])
        for _ in range(3):self.assertTrue(any(a['key']=='aborted' for a in center.update({'state':{'status':'idle'}},{'lastFileAborted':True},[])[0]))
        self.assertFalse(any(a['key']=='aborted' for a in center.update({'state':{'status':'processing'}},{},[])[0]))
    def test_unknown_tool_mapping_does_not_confirm_active_extruder_fault(self):
        active,_=PrintAlerts().update({'state':{'status':'processing','currentTool':3},'sensors':{'filamentMonitors':[{'status':'noFilament'}]}},{},[])
        self.assertTrue(active);self.assertTrue(all(not a['confirmed'] and a['severity']=='warning' for a in active))
    def test_visual_warning_needs_persistence_and_clears_after_consistent_recovery(self):
        monitor=VisionMonitor(None);self.assertFalse(monitor.observe(.99,0));self.assertFalse(monitor.observe(.99,1));self.assertFalse(monitor.observe(.99,2));self.assertTrue(monitor.observe(.99,4));self.assertTrue(monitor.observe(.1,5))
        for stamp in range(6,10):monitor.observe(.1,stamp)
        self.assertFalse(monitor.flagged)
    def test_visual_noise_is_not_a_persistent_failure(self):
        monitor=VisionMonitor(None)
        for index in range(20):self.assertFalse(monitor.observe(.98 if index%2 else .1,index))
    def test_optional_query_failures_do_not_trigger_reauthentication_or_disconnect(self):
        app=C.QCoreApplication.instance() or C.QCoreApplication([])
        class Duet:
            filament_options={'enabled':False}
            def __init__(self):self.connects=0;self.polls=0
            def connect(self):self.connects+=1
            def model(self,key,*args,**kwargs):
                if key=='':self.polls+=1;return {'state':{'status':'idle'},'job':{},'move':{},'heat':{},'seqs':{}}
                raise TimeoutError('Metadato no esencial')
        duet=Duet();poller=ResilientPoller(duet);packets=[];failed=[];poller.data.connect(packets.append);poller.failed.connect(failed.append);poller.start();deadline=time.monotonic()+2
        while time.monotonic()<deadline:app.processEvents();time.sleep(.01)
        poller.running=False;poller._wake.set();self.assertTrue(poller.wait(2000));self.assertGreaterEqual(len(packets),2);self.assertEqual(duet.connects,1);self.assertFalse(failed);self.assertTrue(any(p['transport']['partial'] for p in packets))
    def test_single_poll_failure_is_a_retry_not_a_disconnect(self):
        app=C.QCoreApplication.instance() or C.QCoreApplication([])
        class Duet:
            filament_options={'enabled':False}
            def __init__(self):self.polls=0;self.connects=0
            def connect(self):self.connects+=1
            def model(self,key,*args,**kwargs):
                if key=='':
                    self.polls+=1
                    if self.polls==2:raise TimeoutError('Breve retraso')
                    return {'state':{'status':'idle'},'job':{},'move':{},'heat':{},'seqs':{}}
                return [] if key in ('tools','sensors.filamentMonitors') else {}
        duet=Duet();poller=ResilientPoller(duet);failed=[];states=[];poller.failed.connect(failed.append);poller.connection.connect(lambda data:states.append(data['state']));poller.start();deadline=time.monotonic()+3
        while time.monotonic()<deadline:app.processEvents();time.sleep(.01)
        poller.running=False;poller._wake.set();self.assertTrue(poller.wait(2000));self.assertIn('retrying',states);self.assertEqual(states[-1],'online');self.assertFalse(failed);self.assertEqual(duet.connects,1)
    def test_slow_filament_query_does_not_block_telemetry(self):
        app=C.QCoreApplication.instance() or C.QCoreApplication([])
        class Duet:
            filament_options={'enabled':True,'interval':15}
            def connect(self):pass
            def model(self,key,*args,**kwargs):
                if key=='':return {'state':{'status':'processing','currentTool':0},'job':{},'move':{},'heat':{},'seqs':{}}
                if key=='tools':return [{'number':0,'extruders':[0]}]
                return [] if key=='sensors.filamentMonitors' else {}
            def query_filament(self,*args):time.sleep(1.5);return ''
        poller=ResilientPoller(Duet());packets=[];poller.data.connect(packets.append);poller.start();deadline=time.monotonic()+2.1
        while time.monotonic()<deadline:app.processEvents();time.sleep(.01)
        poller.running=False;poller._wake.set();self.assertTrue(poller.wait(2000));self.assertGreaterEqual(len(packets),3)

if __name__=='__main__':unittest.main()
