import importlib.util, io, json, math, os, sys, tempfile, threading, time, unittest, urllib.error, urllib.request, zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from modix_advanced import read_gcode, LineIndex, Journal, parse_heightmap, USBCamera

class AnalysisTests(unittest.TestCase):
    def test_arcs_units_and_full_circle(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'arcs.gcode';path.write_text('G90\nM83\nG1 X10 Y0 Z.2\nG3 X0 Y10 I-10 J0 E1\nG2 X0 Y10 I0 J-10 E2\nG20\nG1 X1 Y1 E.1\n')
            g=read_gcode(path);self.assertGreater(g['total_segments'],60);self.assertAlmostEqual(g['extrusion_mm'],5.54);self.assertAlmostEqual(g['bounds'][1][0],25.4)
            self.assertEqual(len(g['sha256']),64)
    def test_sampling_keeps_end_of_model(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'large.gcode';path.write_text('M83\nG1 Z.2\n'+''.join(f'G1 X{i} E1\n' for i in range(2001)))
            g=read_gcode(path,100);self.assertLessEqual(len(g['segments']),100);self.assertGreater(g['segments'][-1][3],1900)
    def test_byte_line_index_crlf_utf8(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.gcode';first='; pieza ñ\r\n'.encode();p.write_bytes(first+b'G1 X2\r\nG1 X3\r\n')
            index=LineIndex();self.assertEqual(index.locate(p,len(first))['line'],2);self.assertEqual(index.locate(p,10**8)['line'],3)
    def test_heightmap_versions_and_missing_measurement(self):
        a=parse_heightmap('RepRapFirmware height map file v2\nxmin,xmax,ymin,ymax,radius,xspacing,yspacing,xnum,ynum\n0,10,0,10,-1,10,10,2,2\n0.1,0.2\n0.3,nan\n')
        self.assertIsNone(a['grid'][1][1]);self.assertAlmostEqual(a['range'],.2)
        b=parse_heightmap('RepRapFirmware height map file v3\naxis0,min0,max0,spacing0,num0,axis1,min1,max1,spacing1,num1\nX,0,10,10,2,Y,0,10,10,2\n0,.1\n.2,.3\n')
        self.assertEqual(b['nx'],2)
        with self.assertRaises(ValueError):parse_heightmap('invalid')
    def test_persistent_events_filament_disconnect_and_checkpoint(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'cube.gcode';p.write_text('M83\nG1 X10 Z.2 E1\n');g=read_gcode(p);j=Journal(Path(td)/'logs')
            s={'connected':True,'status':'processing','file':'0:/gcodes/cube.gcode','size':p.stat().st_size,'position':5,'progress':20,'filament_sensors':[]}
            j.observe(s,p,g,None);paused={**s,'status':'paused','filament_sensors':[{'sensor':0,'status':'noFilament'}]};j.observe(paused,p,g,None)
            j.observe({**paused,'connected':False},p,g,None)
            kinds=[e['kind'] for e in j.records];self.assertIn('PAUSA',kinds);self.assertIn('FILAMENTO',kinds);self.assertIn('CONEXIÓN PERDIDA',kinds)
            self.assertEqual(j.records[0]['snapshot']['line'],2);self.assertTrue((j.directory/'ultimo_estado.json').exists())
            self.assertEqual(len(Journal(j.directory).records),len(j.records));self.assertIn(b'PAUSA',j.export_csv())
            bad=j.snapshot({**s,'size':1},p,g,None);self.assertFalse(bad['verified_file']);self.assertNotIn('line',bad)
    def test_camera_worker_with_simulated_usb_and_release(self):
        import cv2,numpy as np
        captures=[];frames=[]
        class Capture:
            def __init__(self,*a):self.released=False;captures.append(self)
            def isOpened(self):return True
            def set(self,*a):return True
            def read(self):return True,np.zeros((120,160,3),dtype=np.uint8)
            def release(self):self.released=True
        camera=USBCamera(frames.append)
        with patch.object(cv2,'VideoCapture',Capture):
            camera.start(1)
            deadline=time.time()+5
            while not frames and time.time()<deadline:time.sleep(.02)
            self.assertTrue(camera.status()['live']);self.assertTrue(frames[0].startswith(b'\xff\xd8'))
            camera.stop();self.assertFalse(camera.status()['live']);self.assertTrue(all(c.released for c in captures))

class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();os.environ['MODIX_DATA_DIR']=cls.tmp.name
        import server
        cls.s=server;cls.http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        threading.Thread(target=cls.http.serve_forever,daemon=True).start();cls.base=f'http://127.0.0.1:{cls.http.server_port}'
        cls.old_journal=server.JOURNAL;server.JOURNAL=Journal(Path(cls.tmp.name)/'logs')
    @classmethod
    def tearDownClass(cls):
        cls.s.stop_remote();cls.http.shutdown();cls.http.server_close();cls.s.JOURNAL=cls.old_journal;cls.tmp.cleanup()
    def request(self,path,body=None,headers=None,base=None):
        hdr={'X-Modix-Token':self.s.TOKEN};hdr.update(headers or {})
        req=urllib.request.Request((base or self.base)+path,data=json.dumps(body).encode() if body is not None else None,headers=hdr)
        return urllib.request.urlopen(req,timeout=5)
    def test_main_host_origin_token_and_raw_ingress(self):
        with self.request('/api/bootstrap') as r:self.assertEqual(len(json.load(r)['token']),len(self.s.TOKEN))
        for path,body,headers in [('/api/bootstrap',None,{'Host':'attacker.test'}),('/api/camera/start',{'index':0},{'X-Modix-Token':'bad'}),('/api/settings',{}, {'Origin':'https://attacker.test'})]:
            with self.assertRaises(urllib.error.HTTPError) as exc:self.request(path,body,headers)
            self.assertIn(exc.exception.code,(400,403))
        with self.request('/api/camera/status') as r:self.assertFalse(json.load(r)['live'])
    def test_heightmap_and_recovery_export(self):
        with self.request('/api/heightmap/load',{'text':'xmin,xmax,ymin,ymax,xspacing,yspacing,xnum,ynum\n0,1,0,1,1,1,2,2\n0,0\n0,1'}) as r:self.assertEqual(json.load(r)['heightmap']['range'],1)
        with self.request('/api/recovery/download') as r:
            z=zipfile.ZipFile(io.BytesIO(r.read()));self.assertIn('LEER.txt',z.namelist())
    def test_remote_auth_readonly_camera_rotation(self):
        info=self.s.start_remote();key=self.s.REMOTE_SECRET;base=f'http://127.0.0.1:{info["port"]}'
        for path,body in [('/api/live',None),('/api/settings?key='+key,{}),('/api/bootstrap?key='+key,None)]:
            with self.assertRaises(urllib.error.HTTPError) as exc:self.request(path,body,base=base)
            self.assertIn(exc.exception.code,(403,404,405))
        with self.request('/api/live?key='+key,base=base) as r:self.assertIn('camera',json.load(r))
        self.s.receive_frame(b'\xff\xd8test\xff\xd9')
        with self.request('/camera.jpg?key='+key,base=base) as r:self.assertEqual(r.headers['Content-Type'],'image/jpeg')
        self.s.stop_remote();self.s.start_remote();self.assertNotEqual(key,self.s.REMOTE_SECRET)
        with self.assertRaises(urllib.error.HTTPError) as exc:self.request('/api/live?key='+key,base=f'http://127.0.0.1:{self.s.REMOTE_PORT}')
        self.assertEqual(exc.exception.code,403);self.s.stop_remote()

if __name__=='__main__':unittest.main()
