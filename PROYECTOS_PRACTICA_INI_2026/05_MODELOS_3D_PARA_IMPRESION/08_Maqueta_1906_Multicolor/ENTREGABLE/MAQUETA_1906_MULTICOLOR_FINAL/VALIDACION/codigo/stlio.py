# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np, struct, hashlib, os
def read_stl(path):
    data = open(path,'rb').read()
    n = struct.unpack('<I', data[80:84])[0]
    if 84 + n*50 == len(data):
        dt = np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
        arr = np.frombuffer(data, dtype=dt, count=n, offset=84)
        return arr['v'].astype(np.float64), data[:80], arr['v'].copy()
    raise ValueError('ascii stl not supported: '+path)
def sha256(path):
    h=hashlib.sha256(); h.update(open(path,'rb').read()); return h.hexdigest()
