import numpy as np, wave, sys
sys.path.insert(0,'.')
import importlib.util
spec=importlib.util.spec_from_file_location("r","render.py"); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
SR=44100; T=r.TOTAL; n=int(SR*T); y=np.zeros(n)
def add(t0,sig):
    i=int(t0*SR); j=min(n,i+len(sig)); 
    if i<n: y[i:j]+=sig[:j-i]
def pluck(f,d=0.5,a=0.12):
    t=np.arange(int(SR*d))/SR; return a*np.sin(2*np.pi*f*t)*np.exp(-t*6)*(1+0.3*np.sin(2*np.pi*2*f*t))
pent=[0,2,4,7,9]; base=261.63; bpm=104; beat=60/bpm
rng=np.random.default_rng(4); step=0
prog=[0,5,3,4]  # semitone-ish roots in scale degrees
for k in range(int(T/(beat/2))):
    t0=k*beat/2; bar=(k//8)%4
    deg=(pent[(rng.integers(0,5))]+[0,-3,-5,-2][bar])
    f=base*2**(deg/12)*(2 if k%3 else 1)
    add(t0,pluck(f,0.45,0.10))
    if k%4==0: add(t0,pluck(base/2*2**([0,-3,-5,-2][bar]/12),0.9,0.22))
# soft tick at each subtitle chunk
for a,b,i,c in r.CH:
    t=np.arange(int(SR*0.09))/SR; add(a,0.18*np.sin(2*np.pi*(700+250*(i%3))*t)*np.exp(-t*45))
y*=min(1,(n/SR)); fade=np.minimum(1,np.minimum(np.arange(n)/SR/1.0,(n-np.arange(n))/SR/2.0))
y=y*fade; y=y/np.max(np.abs(y))*0.8
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
