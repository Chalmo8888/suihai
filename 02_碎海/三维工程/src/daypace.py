"""Pace only this renderer's work. Use the high-resolution process timer
to space short shader calls smoothly without changing any camera samples.
"""
from time import perf_counter,sleep
from pace import temp,cool_gate
class Gate:
    def __init__(self,profile=False):
        self.stamp=perf_counter()
        self.total=0.
        self.level=0.
        self.t0=temp()
        self.span=[]
        self.profile=profile
        self.maxT=0
        self.minT=99
        self.last=0.
        self.warn=0
    def __call__(self):
        now=perf_counter()
        dt=now-self.stamp
        if dt<.0046:return
        t=temp()
        self.maxT=max(t,self.maxT);self.minT=min(t,self.minT)
        if t>=84:
            self.warn+=1
            self.level=min(self.level+.63,2.42)
            cool_gate(force=True,park=True)
        elif t:
            work=min(.056,dt)
            # Measured temperature changes on a much coarser clock than
            # dispatch times. Keep a decaying memory of recent peaks.
            decay=max(0.,now-self.last) if self.last else 0.
            if t<=76:self.level=max(.0,self.level-.138*min(.7,decay))
            elif t<=78:self.level=max(.0,self.level-.059*min(.7,decay))
            if t>self.t0+1 and t>=79:self.level=min(2.42,self.level+.066)
            if t>=82:self.level=min(2.42,self.level+.05)
            # On an idle desktop the GPU can be in a much slower clock
            # state. Shorten our voluntary pauses when comfortably cool.
            ratio=(.37 if t<61 else .57 if t<64 else .86 if t<66 else 1.31 if t<68
                   else 1.74 if t<71 else 2.07 if t<74 else 2.49 if t<76 else 2.85 if t<78
                   else 3.43 if t<79 else 3.96 if t<80 else 4.95 if t<81 else 6.67 if t<82 else 8.31)
            wait=(ratio+self.level)*work
            if t>=82:wait=max(.185,wait)
            sleep(wait)
        if self.profile:
            import sys
            place=sys._getframe(1)
            if place.f_code.co_name=='pause':place=place.f_back
            self.span.append([dt,t,place.f_code.co_name+str(place.f_lineno)])
        self.last=now;self.t0=t
        self.stamp=perf_counter()
        self.total+=self.stamp-now
