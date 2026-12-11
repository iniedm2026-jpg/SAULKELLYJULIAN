import sys,unittest,threading,time
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dynamic_filament import DynamicFilament,active_drive,parse_report,configuration

def report(drive=0,measured='6.453',sample='19.4',old=False):
    return f'Pulse-type filament monitor on pin (e{drive}stop,e{drive}det), enabled when SD printing, sensitivity 1.000mm/pulse, allowed movement 70% to 130%, check every {sample}mm, '+(f'measured sensitivity {measured}mm/pulse, measured minimum 15%, maximum 16% over 25.8mm' if old else f'measured {measured}mm/pulse, min 15%, max 16% over 25.8mm')

class Response:
    def __init__(self,text='',err=0):self.text=text;self.err=err
    def json(self):return {'err':self.err}
class FakeDuet:
    def __init__(self):
        self.filament_options={'enabled':True,'interval':15};self.state={'status':'processing','currentTool':0};self.tools=[{'number':0,'extruders':[0]},{'number':1,'extruders':[1]}];self.queries=[];self.sent=[];self.reply=None;self.sensor_status='ok';self.after_query=None;self.state_reads=0;self.after_first_state=None;self.err=0
    def query_filament(self,drive,matches,running):
        self.queries.append(f'M591 D{drive}');text=self.reply if self.reply is not None else report(drive)
        if self.after_query:self.after_query()
        return text
    def model(self,key,*args,**kwargs):
        if key=='state':
            self.state_reads+=1
            if self.after_first_state and self.state_reads>=2:self.after_first_state()
            return dict(self.state)
        if key=='tools':return self.tools
        if key.startswith('sensors.filamentMonitors['):return {'status':self.sensor_status,'type':'pulsed'}
        raise AssertionError(key)
    def gcode(self,command):self.sent.append(command);return Response(err=self.err)

class DynamicFilamentTests(unittest.TestCase):
    def setUp(self):self.now=0;self.engine=DynamicFilament(lambda:self.now);self.duet=FakeDuet();self.job={'file':{'fileName':'print.gcode','size':1000}}
    def step(self):return self.engine.step(self.duet,{'state':dict(self.duet.state)},self.duet.tools,self.job)
    def test_current_and_legacy_measurement_and_keep_E(self):
        for old in (False,True):
            parsed=parse_report(report(old=old),0);self.assertEqual(parsed['measured'],6.453);self.assertEqual(parsed['sample_distance'],19.4);self.assertEqual(configuration(parsed),'M591 D0 P7 C"e0stop" S1 L6.453 E19.4 R5:800')
    def test_no_configured_sensitivity_used_as_measurement(self):
        text='Pulse-type filament monitor on pin e0stop, enabled, 9.333mm/pulse, allowed movement 5% to 800%, check every 5.0mm, no calibration data';self.assertIsNone(parse_report(text,0)['measured']);self.duet.reply=text;self.assertEqual(self.step()['state'],'waiting');self.assertFalse(self.duet.sent)
    def test_15_second_interval_and_updated_sensitivity(self):
        self.assertEqual(self.step()['state'],'sent');self.now=14.99;self.step();self.assertEqual(len(self.duet.queries),1);self.now=15;self.duet.reply=report(measured='7.125',sample='19.4');self.step();self.assertIn('L7.125 E19.4',self.duet.sent[-1]);self.assertEqual(len(self.duet.sent),2)
    def test_10_second_interval(self):
        self.duet.filament_options['interval']=10;self.step();self.now=9;self.step();self.assertEqual(len(self.duet.sent),1);self.now=10;self.step();self.assertEqual(len(self.duet.sent),2)
    def test_extruder_changes_are_checked_immediately(self):
        self.step();self.now=1;self.duet.state['currentTool']=1;self.step();self.assertEqual(self.duet.queries,['M591 D0','M591 D1']);self.assertIn('D1 P7 C"e1stop"',self.duet.sent[-1]);self.duet.state['currentTool']=0;self.now=2;self.step();self.assertEqual(len(self.duet.sent),3)
    def test_sparse_tool_uses_actual_extruder(self):
        self.duet.tools=[{'number':7,'extruders':[1]}];self.duet.state['currentTool']=7;self.step();self.assertEqual(self.duet.queries,['M591 D1'])
    def test_no_writes_when_idle_paused_simulating_or_unknown_mapping(self):
        for status in ('idle','paused','pausing','simulating','resuming','changingTool'):
            self.duet.state['status']=status;self.step()
        self.duet.state['status']='processing';self.duet.tools=[{'number':0}];self.step();self.assertFalse(self.duet.queries);self.assertFalse(self.duet.sent)
    def test_mixing_only_when_one_actual_drive_is_active(self):
        state={'status':'processing','currentTool':2};self.assertIsNone(active_drive(state,[{'number':2,'extruders':[0,1],'mix':[.5,.5]}]));self.assertEqual(active_drive(state,[{'number':2,'extruders':[0,1],'mix':[0,1]}]),(2,1))
    def test_change_or_pause_while_query_is_running_discards_measurement(self):
        for mutation in (lambda:self.duet.state.update(currentTool=1),lambda:self.duet.state.update(status='paused')):
            self.setUp();self.duet.after_query=mutation;result=self.step();self.assertEqual(result['state'],'skipped');self.assertFalse(self.duet.sent)
    def test_late_pause_and_disabled_option_abort_write(self):
        self.duet.after_first_state=lambda:self.duet.state.update(status='paused');self.assertEqual(self.step()['state'],'skipped');self.assertFalse(self.duet.sent)
        self.setUp();self.duet.after_query=lambda:self.duet.filament_options.update(enabled=False);self.assertEqual(self.step()['state'],'skipped');self.assertFalse(self.duet.sent)
    def test_fault_is_not_reset_or_recalibrated(self):
        for status in ('noFilament','tooLittleMovement','tooMuchMovement','sensorError','noDataReceived'):
            self.setUp();self.duet.sensor_status=status;self.assertEqual(self.step()['state'],'skipped');self.assertFalse(self.duet.sent)
    def test_wrong_sensor_ambiguous_and_invalid_numeric_reports(self):
        self.assertIsNone(parse_report(report(1),0));self.assertIsNone(parse_report(report()+report(),0))
        for value in ('0','-1','NaN','inf','1e999'):
            parsed=parse_report(report(measured=value),0);self.assertFalse(parsed and parsed['measured'])
        self.duet.reply=report(sample='0');self.step();self.assertFalse(self.duet.sent)
    def test_disabled_option_and_stopped_poller_never_send(self):
        self.duet.filament_options['enabled']=False;self.step();self.assertFalse(self.duet.queries);self.duet.filament_options['enabled']=True;self.engine.step(self.duet,{'state':self.duet.state},self.duet.tools,self.job,lambda:False);self.assertFalse(self.duet.queries)
    def test_firmware_rejection_is_reported(self):
        self.duet.err=1;self.assertEqual(self.step()['state'],'error')
    def test_operator_pause_invalidates_in_flight_measurement(self):
        self.duet.after_query=lambda:setattr(self.duet,'interrupt_epoch',1);self.assertEqual(self.step()['state'],'skipped');self.assertFalse(self.duet.sent)
    def test_emergency_pause_and_cancel_do_not_wait_for_query_lock(self):
        from native_monitor import Duet
        duet=Duet('127.0.0.1');sent=[];duet._get=lambda path,params=None,*args,**kwargs:sent.append(params['gcode']) or Response()
        with duet.command_lock:
            thread=threading.Thread(target=lambda:[duet.gcode(code) for code in ('M112','M25','M0')]);thread.start();thread.join(.5);self.assertFalse(thread.is_alive())
        self.assertEqual(sent,['M112','M25','M0']);self.assertEqual(duet.interrupt_epoch,3)
    def test_real_transport_serializes_reply_consumers_and_preserves_messages(self):
        from native_monitor import Duet
        duet=Duet('127.0.0.1');responses=[Response('Mensaje pendiente del operador'),Response(''),Response(report())];requested=threading.Event();rival_done=threading.Event();calls=[]
        def request(path,params=None,timeout=5,retry=True):
            calls.append(path)
            if path=='rr_gcode':requested.set();time.sleep(.03);return Response()
            if path=='rr_reply':return responses.pop(0) if responses else Response()
            raise AssertionError(path)
        duet._get=request
        def rival():requested.wait(1);duet.get('rr_reply');rival_done.set()
        thread=threading.Thread(target=rival);thread.start();text=duet.query_filament(0,lambda text:parse_report(text,0) is not None);thread.join(1);self.assertTrue(rival_done.is_set());self.assertIsNotNone(parse_report(text,0));saved=duet.take_saved_replies();self.assertIn('Mensaje pendiente',saved);self.assertIn('measured',saved)

if __name__=='__main__':unittest.main()
