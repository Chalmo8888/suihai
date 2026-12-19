"""Avoid sustained use beyond the thermal envelope of the laptop.
Only the current worker idles. Does not change system or graphics settings."""
from time import monotonic,sleep
import os,ctypes
_nv=None
_dev=ctypes.c_void_p()
_prev=0.
def temp():
    global _nv
    if _nv is False:return 0
    if _nv is None:
        try:
            _nv=ctypes.CDLL('nvml.dll')
            if _nv.nvmlInit_v2()!=0 or _nv.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(_dev))!=0:raise RuntimeError
        except Exception:
            _nv=False
            return 0
    result=ctypes.c_uint()
    _nv.nvmlDeviceGetTemperature(_dev,0,ctypes.byref(result))
    return result.value
def pace(interval=2.3):
    global _prev
    if monotonic()-_prev>interval:
        _prev=monotonic()
        t=temp()
        if t>=85:
            sleep(.85 if t==85 else 1.83 if t==86 else 3.8 if t<89 else 7.5)
            _prev=monotonic()
        return t
    return None
if __name__=='__main__':print(temp())

def cool_gate(force=False,park=False):
    """Idle our own rendering thread between camera gates. No global settings."""
    t=temp()
    if not t:return
    hot=t
    started=monotonic()
    mark=started+20.
    if t>=90:sleep(7.5)
    elif t>=87:sleep(3.8)
    elif t>=85:sleep(1.54)
    elif t>=83:sleep(.81)
    elif not force or t<80:return
    while True:
        t=temp()
        hot=max(hot,t)
        if t<=(79 if force or hot>=85 else 80):break
        elapsed=monotonic()-started
        if park:
            if monotonic()>mark:
                print('PAUSE',int(elapsed),'s waiting for cooler GPU',t,flush=True)
                mark=monotonic()+120.
        else:
            if t<=82 and elapsed>23.:break
            if elapsed>73.:raise RuntimeError('Camera gate waiting for cooling')
        sleep(.91 if elapsed>10. else .28)
    if hot>=87 or monotonic()-started>3.:
        print('COOLDOWN',hot,'to',t,'in',round(monotonic()-started,2),flush=True)
