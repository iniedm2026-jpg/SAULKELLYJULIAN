import unittest,sys,tempfile,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import native_monitor as n

class NativeMonitorTests(unittest.TestCase):
    def parse(self,text):
        folder=tempfile.TemporaryDirectory();self.addCleanup(folder.cleanup);p=Path(folder.name)/'test.gcode';p.write_bytes(text.encode());return n.parse_gcode(str(p))
    def test_layers_lines_and_bytes(self):
        text='; pieza ñ\r\nG90\r\nM83\r\n;LAYER:0\r\nG1 Z.2\r\nG1 X10 E1\r\n;LAYER:1\r\nG1 Z.4\r\nG1 X20 E1\r\n'
        g=self.parse(text);self.assertEqual(g.nl,2);offset=text.encode().index(b'G1 X20');self.assertEqual(g.line_at(offset),8);self.assertEqual(g.size,len(text.encode()));self.assertEqual(len(g.sha256),64)
    def test_arc_full_circle_and_radius(self):
        g=self.parse('G90\nM83\nG1 X10 Y0 Z.2\nG3 X10 Y0 I-10 J0 E1\nG2 X0 Y10 R10 E1\n')
        self.assertGreater(g.N,60);self.assertAlmostEqual(float(g.segs[-1,1,0]),0);self.assertAlmostEqual(float(g.segs[-1,1,1]),10)
    def test_relative_modes_and_manual_layer_end(self):
        g=self.parse('M83\nG91\nG1 X10 Z.2 E1\nG1 Y10 E1\nG1 Z.2\nG1 X10 E1\n')
        self.assertAlmostEqual(float(g.segs[-1,1,0]),20);self.assertEqual(g.nl,2);self.assertLess(g.layer_end[0],g.N)
    def test_unsupported_inches_rejected(self):
        with self.assertRaises(ValueError):self.parse('G20\nG1 X1 E1\n')
    def test_unverified_active_job_has_no_printed_segments(self):
        from types import SimpleNamespace
        fake=SimpleNamespace(g=SimpleNamespace(N=20),mode=SimpleNamespace(currentIndex=lambda:0),k_live=None,live={'state':{'status':'processing'}})
        self.assertEqual(n.Main.current_k(fake),0)
        fake.live={'state':{'status':'idle'}};self.assertEqual(n.Main.current_k(fake),20)
    def test_heightmap_and_interpolation(self):
        hm=n.HeightMap('RepRapFirmware height map file v2\nxmin,xmax,ymin,ymax,radius,xspacing,yspacing,xnum,ynum\n0,10,0,10,-1,10,10,2,2\n0,1\n2,3\n')
        self.assertAlmostEqual(float(hm.at(5,5)),1.5)
    def test_resume_generation_keeps_source_tail_and_modes(self):
        lines=['G90','M83','T0','M104 S210','M140 S60','G1 X10 Y20 Z1 E2 F1200','G1 X20 E1','G1 Y30 E1']
        state=n.scan_state(lines,6);opt={'bed':60,'temps':{0:210},'tool':0,'home_xy':False,'home_z':False,'z_now':10,'mesh':False,'lift':5,'purge':0}
        result=n.build_resume(lines,6,state,opt,'source.gcode');self.assertIn('M83',result);self.assertIn('G92 Z10.000',result);self.assertTrue(result.endswith('G1 X20 E1\nG1 Y30 E1\n'));self.assertNotIn('G28',result)

if __name__=='__main__':unittest.main()
