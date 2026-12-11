import importlib, sys, tempfile, unittest, os, struct, threading, json, urllib.parse, urllib.request
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from modix_core import analyze_mesh,export_stl,iter_triangles,transformed_bounds,validate_scene,read_gcode,normalize_status,DuetClient,host_url

def make_stl(path):
    tris=[((0,0,0),(10,0,0),(0,10,0)),((0,0,3),(10,0,3),(0,10,3))]
    with open(path,'wb') as f:
        f.write(b'Mock'.ljust(80,b'\0'));f.write(struct.pack('<I',len(tris)))
        for t in tris:f.write(struct.pack('<12fH',*( (0,0,1)+t[0]+t[1]+t[2]),0))

class MockDuet(BaseHTTPRequestHandler):
    messages=[]
    def log_message(self,*args):pass
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path);q=urllib.parse.parse_qs(u.query)
        if u.path=='/rr_connect': data={'err':0,'sessionKey':99}
        elif u.path=='/rr_gcode':data={'buff':512};self.messages.append(q.get('gcode',[''])[0])
        elif u.path=='/rr_model':
            keys={'state':{'status':'processing','currentTool':1},'job':{'layer':17,'filePosition':250,'duration':900,'file':{'fileName':'cubo.gcode','numLayers':200,'size':1000,'height':40,'layerHeight':.2},'timesLeft':{'file':3000}},'move.axes':[{'letter':'X','min':0,'max':980,'machinePosition':111},{'letter':'Y','min':0,'max':1000,'machinePosition':222},{'letter':'Z','min':0,'max':1000,'machinePosition':3.4}], 'heat':{'heaters':[{'current':60,'active':65},{'current':205,'active':210},{'current':220,'active':225}],'bedHeaters':[0]},'tools':[{'number':0,'name':'Principal','heaters':[1]},{'number':1,'name':'Segundo','heaters':[2]}], 'fans':[{'actualValue':.45}]}
            data={'result':keys.get(q.get('key',[''])[0],{})}
        else:data={'err':0}
        body=json.dumps(data).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
    def do_POST(self):
        _=self.rfile.read(int(self.headers.get('Content-Length','0')))
        b=b'{"err":0}';self.send_response(200);self.end_headers();self.wfile.write(b)

class TestCore(unittest.TestCase):
    def test_models(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'test.stl';make_stl(p)
            info=analyze_mesh(p);self.assertEqual(info['triangles'],2)
            o={'path':str(p),**info,'name':'prueba','scale':[1,1,1],'rot':[0,0,0],'pos':[10,12,0]}
            self.assertEqual(transformed_bounds(o),[[10,12,0],[20,22,3]])
            self.assertFalse(validate_scene([o],[980,1000,1000]))
            output=Path(temp)/'out.stl';export_stl([o,o],output);self.assertEqual(analyze_mesh(output)['triangles'],4)
            o['pos']=[1000,1000,1000];self.assertTrue(validate_scene([o],[980,1000,1000]))
    def test_gcode(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.gcode';p.write_text('G90\nM82\nG1 X10 Y0 Z0.2 F1500\nG1 X20 Y10 E1\nG1 Z0.4\nG1 X30 E2\nG92 E0\nM83\nT1\nG1 X40 E1\n',encoding='utf8')
            result=read_gcode(p);self.assertEqual(result['layers'],2);self.assertAlmostEqual(result['extrusion_mm'],3);self.assertIn(1,result['tools'])
    def test_status(self):
        raw={'state':{'status':'processing','currentTool':1},'job':{'layer':4,'file':{'size':100,'numLayers':30},'filePosition':25}, 'move.axes':[{'letter':'X','min':0,'max':980,'machinePosition':77}], 'heat':{'heaters':[{'current':202,'active':210}], 'bedHeaters':[]},'tools':[{'number':1,'name':'Griffin','heaters':[0]}]}
        s=normalize_status(raw);self.assertEqual(s['progress'],25);self.assertEqual(s['layer'],4);self.assertEqual(s['nozzle']['current'],202);self.assertEqual(s['axes'][0]['travel'],980)
    def test_duet_http(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),MockDuet);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            client=DuetClient('127.0.0.1:'+str(server.server_port));client.connect();status=client.status()
            self.assertEqual(status['layer'],17);self.assertEqual(status['progress'],25);self.assertEqual(status['tool'],1)
            self.assertEqual(status['nozzle']['current'],220);self.assertEqual(status['beds'][0]['current'],60)
            client.command('pause');self.assertIn('M25',MockDuet.messages)
        finally:server.shutdown();server.server_close()
    def test_mock_slicer_arguments_and_output(self):
        import server
        with tempfile.TemporaryDirectory() as td:
            old_cfg=server.CFG.copy();old_objects=server.OBJECTS[:]
            old_data=server.DATA;old_file=server.ACTIVE_FILE;old_gcode=server.ACTIVE_GCODE
            try:
                folder=Path(td)
                model=folder/'test.stl';make_stl(model)
                exe=folder/'fake-prusa-slicer.exe';exe.write_bytes(b'FAKE')
                profile=folder/'modix.ini';profile.write_text('[printer]\n')
                server.DATA=folder
                server.CFG.update({'plate':[980,1000,1000], 'slicer':'PrusaSlicer',
                    'slicer_exe':str(exe),'slicer_profile':str(profile),'layer_height':.3,
                    'infill':15,'perimeters':3,'supports':False,'brim':0})
                server.OBJECTS[:]=[server.create_model(model,'test.stl')]
                calls=[]
                def mock_run(args,**kwargs):
                    calls.extend(args)
                    output=Path(args[args.index('--output')+1]);output.write_text(
                      'G90\nM82\nG1 X10 Y0 Z0.3 F1800\nG1 X20 E1\nG1 Z0.6\nG1 X40 E2\n'+'; MODIX FAKE TEST\n'*7)
                    return type('FakeCompleted',(),{'returncode':0,'stdout':'Mock slicer completed'})()
                with patch.object(server.subprocess,'run',side_effect=mock_run):
                    result=server.slice_job()
                self.assertIn('--export-gcode',calls)
                self.assertIn('--load',calls)
                self.assertEqual(result['gcode']['layers'],2)
                self.assertTrue(Path(result['path']).exists())
            finally:
                server.CFG.clear();server.CFG.update(old_cfg);server.OBJECTS[:]=old_objects
                server.DATA=old_data;server.ACTIVE_FILE=old_file;server.ACTIVE_GCODE=old_gcode

    def test_invalid_settings_leave_config_intact(self):
        import server
        old=server.CFG.copy()
        try:
            with self.assertRaises(ValueError):
                server.changed_settings({'plate':[-10,100,100],'layer_height':.1})
            self.assertEqual(server.CFG['plate'],old['plate'])
        finally:
            server.CFG.clear();server.CFG.update(old)

    def test_sanitize(self):
        with self.assertRaises(ValueError):host_url('http://user:pass@evil/')
        with self.assertRaises(ValueError):host_url('http://example.com/rr_gcode')
if __name__=='__main__':unittest.main()
