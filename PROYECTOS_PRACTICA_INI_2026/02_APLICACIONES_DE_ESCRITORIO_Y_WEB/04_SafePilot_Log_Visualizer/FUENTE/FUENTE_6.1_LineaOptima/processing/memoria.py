"""Presupuesto de cachés automático o hasta 10 GiB; no reserva RAM inútil."""
import ctypes, os
GIB=1024**3

def estado():
    class Mem(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ('total','available','pagefile','available_pagefile','virtual','available_virtual','extra')]
    try:
        m=Mem(); m.length=ctypes.sizeof(m)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.total,m.available
    except (AttributeError,OSError): return 8*GIB,2*GIB

def rss():
    try:
        import psutil
        proc=psutil.Process()
        return sum(p.memory_info().rss for p in [proc]+proc.children(recursive=True) if p.is_running())
    except Exception: return 0

def limite():
    total,available=estado()
    try: configured=float(os.environ.get('SAFEPILOT_MEMORY_GB','0'))
    except ValueError: configured=0
    requested=min(10,configured)*GIB if configured>0 else min(10*GIB,total*.55)
    return int(min(requested,max(512*1024**2,rss()+available*.65)))

def presion():
    _,free=estado()
    return free<768*1024**2 or rss()>limite()*.85
