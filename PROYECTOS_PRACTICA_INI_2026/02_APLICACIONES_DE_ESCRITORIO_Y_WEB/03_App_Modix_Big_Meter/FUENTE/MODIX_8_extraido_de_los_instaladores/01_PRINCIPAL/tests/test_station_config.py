"""Regresión: compartir sin AppData ni un respaldo DPAPI descifrable."""
import sys,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import station_config as station

class StationConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.portable=self.root/'estacion_privada.json';self.local=self.root/'nuevo_perfil/bridge.json';self.data={'url':station.DEFAULT_URL,'token':'demo-station-private-key-for-tests-only-123456789'};self.portable.write_text(json.dumps(self.data),encoding='utf-8');self.override=patch.object(station,'PORTABLE',self.portable);self.override.start()
    def tearDown(self):self.override.stop();self.temp.cleanup()
    def test_new_profile_and_unusable_dpapi(self):
        with patch('private_config.load_backup',side_effect=OSError('Otro usuario de Windows')) as dpapi:
            self.assertEqual(station.resolve(self.local),self.data);dpapi.assert_not_called()
        self.assertEqual(station.read(self.local),self.data)
    def test_bundled_configuration_replaces_old_local_key(self):
        self.local.parent.mkdir();self.local.write_text(json.dumps({**self.data,'token':'obsolete-owner-key-for-tests-only-123456789'}),encoding='utf-8');self.assertEqual(station.resolve(self.local),self.data);self.assertEqual(station.read(self.local),self.data)
    def test_no_write_access_does_not_lose_configuration(self):
        with patch.object(station.os,'open',side_effect=PermissionError('No se puede escribir en AppData')):self.assertEqual(station.resolve(self.local),self.data)
    def test_malformed_local_config_does_not_break_bundled_config(self):
        self.local.parent.mkdir();self.local.write_text('[]',encoding='utf-8');self.assertEqual(station.resolve(self.local),self.data)
    def test_missing_bundle_falls_back_to_previous_install(self):
        self.portable.unlink();self.local.parent.mkdir();self.local.write_text(json.dumps(self.data),encoding='utf-8');self.assertEqual(station.resolve(self.local),self.data)
    def test_missing_files_explains_complete_app_folder(self):
        self.portable.unlink()
        with patch('private_config.load_backup',side_effect=OSError('No disponible')):
            with self.assertRaisesRegex(RuntimeError,'01_PRINCIPAL completa'):station.resolve(self.local)
    def test_untrusted_invalid_configuration_rejected(self):
        for bad in ([],None,{'token':1},{**self.data,'url':'http://example.com'},{**self.data,'url':'https://user:password@example.com'},{**self.data,'token':self.data['token']+'\n'}):self.assertIsNone(station.valid(bad))

if __name__=='__main__':unittest.main()
