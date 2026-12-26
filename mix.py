"""Mischt Sprachaufnahme + selbst erzeugte Geraeuschkulisse zu audio_XX.mp3.
Alle Geraeusche und Musik werden hier rechnerisch erzeugt (keine fremden Samples)."""
import sys,os,re,json,subprocess,tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile
SR=44100
HERE=os.path.dirname(os.path.abspath(__file__))
def ffmpeg():
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: return "ffmpeg"
def load(path):
    p=subprocess.run([ffmpeg(),"-v","error","-i",path,"-ac","1","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True)
    return np.frombuffer(p.stdout,np.float32).astype(np.float64)
def bp(x,lo,hi,n=2):
    if lo: x=signal.sosfilt(signal.butter(n,lo,"high",fs=SR,output="sos"),x,axis=-1)
    if hi: x=signal.sosfilt(signal.butter(n,hi,"low",fs=SR,output="sos"),x,axis=-1)
    return x
def rms(x): return np.sqrt(np.mean(x**2)+1e-15)
def db(v): return 10**(v/20)
def fade(x,a,b):
    x=x.copy(); a=int(a*SR); b=int(b*SR)
    if a: x[...,:a]*=np.sin(np.linspace(0,np.pi/2,a))**2
    if b: x[...,-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2
    return x
def hall(x,sec,seed,wet=1.,lo=200,hi=4500):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR
    ir=bp(r.standard_normal((2,n)),lo,hi)*np.exp(-6.9*t/sec); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    x=np.atleast_2d(x); x=np.vstack([x,x]) if len(x)==1 else x
    return x*(1-wet)+signal.fftconvolve(x,ir,axes=1)[:,:x.shape[1]]*wet
def put(d,x,t):
    i=int(t*SR); x=np.atleast_2d(x); n=min(x.shape[1],d.shape[1]-i)
    if n>0: d[:,i:i+n]+=x[:,:n]
# ---------- Klangbausteine ----------
def note(f,d,kind="brass"):
    n=int(d*SR); t=np.arange(n)/SR
    if kind=="brass":
        v=1+.004*np.sin(2*np.pi*5*t)*np.minimum(1,t*3)
        ph=2*np.pi*np.cumsum(f*v)/SR; e=np.minimum(1,t/.035)*np.minimum(1,(d-t)/.07)
        y=sum(np.sin(k*ph)/k**(1.15+.5*np.exp(-t*7)) for k in range(1,10))
    elif kind=="bell":
        e=np.exp(-t*3.2)*np.minimum(1,t/.004); y=sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in [(1,1,0),(2,.5,2),(3.01,.25,4),(4.2,.12,7)])
    else:
        e=np.minimum(1,t/.02)*np.exp(-t*4); y=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)
    return y*e
def hz(m): return 440*2**((m-69)/12)
def jingle(short=False):
    L=2.6 if short else 5.2; d=np.zeros((2,int(L*SR))); b=.21
    mel=[(0,67),(1,72),(2,76),(3,79),(5,77),(6,76),(7,74),(8,79),(10,84)] if not short else [(0,79),(1,77),(2,74),(3,79),(4,84)]
    for i,(s,m) in enumerate(mel):
        ln=.9 if i==len(mel)-1 else b*1.6
        put(d,np.vstack([note(hz(m),ln)*.10,note(hz(m-12 if i%2 else m-5),ln)*.05]),s*b); put(d,note(hz(m+12),1.4,"bell")*.09,s*b)
    for s in range(0,12 if not short else 5,2):
        put(d,note(hz([36,43][s//2%2]+0),.35,"bass")*.3,s*b)
    end=(10 if not short else 4)*b
    for m in (60,64,67,72): put(d,note(hz(m),1.5)*.05,end)
    return fade(hall(d,1.2,3,.22),0,.6)
def glas(r):
    f=r.uniform(2200,4600); n=int(.7*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for k in range(r.integers(1,3)):
        o=int(k*r.uniform(.03,.09)*SR); g=f*r.uniform(.94,1.08)
        s=sum(a*np.sin(2*np.pi*g*q*t)*np.exp(-t*c) for q,a,c in [(1,1,11),(1.58,.5,17),(2.31,.3,26)]); y[o:]+=s[:n-o]
    return y
def zelt(L,seed,blas=True,hell=2600,glaeser=.35):
    """entferntes Festzelt: rueckwaerts laufendes, unverstaendliches Gemurmel, Blaskapelle, Glaeser"""
    r=np.random.default_rng(seed); n=int(L*SR); d=np.zeros((2,n))
    src=load(os.path.join(HERE,"gemurmel_quelle.wav"))
    for k in range(16):
        sp=r.uniform(.84,1.18); y=np.interp(np.arange(0,len(src)-1,sp),np.arange(len(src)),src)[::-1]
        y=np.tile(np.roll(y,r.integers(len(y))),int(n/len(y))+1)[:n]; p=r.uniform(.15,.85); g=r.uniform(.5,1)
        d+=np.vstack([y*(1-p),y*p])*g
    d=hall(d,1.6,seed,.75); d/=rms(d)
    m=np.zeros((2,n)); b=.29; prog=[48,48,53,55,48,53,55,48]; i=0
    if blas:
        while i*b<L-.5:
            c=prog[(i//8)%8]
            if i%2==0: put(m,note(hz(c-(5 if i%4 else 0)-0),.24),i*b)
            else:
                for q in (12,16,19): put(m,note(hz(c+q),.14)*.35,i*b)
            if i%8 in (0,3,6): put(m,note(hz(c+24+[0,4,7][i%3]),.4)*.45,i*b)
            i+=1
        m=hall(bp(m,90,900),1.8,seed+1,.8); d+=.5*m/rms(m)
    t=r.uniform(.5,2)
    while t<L-1:
        p=r.uniform(.2,.8); g=glas(r)*r.uniform(.4,1)*glaeser*3; put(d,hall(np.vstack([g*(1-p),g*p]),.8,seed+2,.6),t); t+=r.uniform(1.6,4.6)
    d=bp(d,120,hell); return d/rms(d)
def funk(L,seed):
    r=np.random.default_rng(seed); n=int(L*SR); y=bp(r.standard_normal(n),500,3200)
    y*=1+.35*np.interp(np.arange(n),np.linspace(0,n,int(L*4)+2),r.uniform(-1,1,int(L*4)+2)); return np.vstack([y,y])/rms(y)
def squelch(seed,lang=.16):
    r=np.random.default_rng(seed); y=bp(r.standard_normal(int(lang*SR)),700,3800); y=fade(y/rms(y),.004,.05)
    k=note(1250,.05,"bass"); y[:len(k)]+=k; return y
def piep(f,d): t=np.arange(int(d*SR))/SR; return fade(np.sin(2*np.pi*f*t),.008,.02)
def drone(L,seed,loes=None):
    """Spannungsflaeche; ab loes (Sekunden) warme Aufloesung nach Dur"""
    n=int(L*SR); t=np.arange(n)/SR; d=np.zeros((2,n))
    def flaeche(ms,ver):
        y=np.zeros((2,n))
        for i,m in enumerate(ms):
            for c in (0,1):
                f=hz(m)*(1+(c-.5)*.004); lf=.6+.4*np.sin(2*np.pi*(.06+.023*i)*t+i+c)
                y[c]+=sum(np.sin(2*np.pi*f*k*t+i*k)/k**ver for k in range(1,6))*lf
        return y/len(ms)
    a=flaeche((38,45,50,53,57,62),1.5); puls=np.zeros((2,n))
    ende=loes or L
    for s in np.arange(.5,ende-1,1.9): put(puls,note(55,.5,"bass")*.9,s); put(puls,note(52,.5,"bass")*.55,s+.32)
    if loes:
        x=np.clip((t-loes+.8)/2.2,0,1); b=flaeche((38,50,54,57,62,66,69),1.4)
        mel=np.zeros((2,n))
        for i,m in enumerate((74,78,81,86,81,78,74)): put(mel,note(hz(m),2.2,"bell")*.35,loes+.6+i*.95)
        d=a*np.cos(x*np.pi/2)+(b+mel)*np.sin(x*np.pi/2)+puls
    else: d=a+puls
    d=hall(bp(d,45,2600),2.4,seed,.4); return d/rms(d)
# ---------- Sprache ----------
def sprache(x,art):
    x=np.trim_zeros(x); e=np.convolve(np.abs(x),np.ones(800)/800,"same"); ok=np.where(e>e.max()*.02)[0]
    x=x[max(0,ok[0]-2000):ok[-1]+4000]; x=fade(bp(x,75,None),.01,.03); x/=rms(x[np.abs(x)>1e-3])
    env=np.sqrt(signal.sosfiltfilt(signal.butter(1,12,"low",fs=SR,output="sos"),x**2).clip(1e-9)) # sanfter Kompressor
    x=x*np.minimum(1,(env/.9+1e-9)**-.35)
    pr=bp(x,2300,5500,1); x=x+.18*pr
    if art=="telefon": x=.9*bp(x,260,4300,2)+.1*x; x=np.tanh(x*.5)/.5
    if art=="funk": x=.55*bp(x,220,5200,1)+.45*x
    return x/rms(x[np.abs(x)>.03])
def szene(nr,roh,anteil):
    A={"01":"studio","02":"telefon","03":"funk","04":"nah","05":"funk","06":"telefon","07":"funk","08":"nah"}[nr]
    v=sprache(roh,A); S=len(v)/SR; k=int(nr)*17
    start={"01":4.6,"02":1.5,"03":.75,"04":1.4,"05":.75,"06":1.3,"07":1.6,"08":3.0}[nr]; nach={"01":2.6,"08":6.5}.get(nr,1.5)
    L=start+S+nach; n=int(L*SR); bed=np.zeros((2,n)); fx=np.zeros((2,n))
    if nr=="01":
        z=zelt(L,k)*db(-23); z[:,:int(3.2*SR)]*=np.linspace(0,1,int(3.2*SR))**2; bed+=z; put(fx,jingle()*db(1),0); put(fx,jingle(True)*db(-2),start+S+.1)
    if nr=="02": bed+=bp(zelt(L,k,hell=1500,glaeser=.15)*db(-27),260,None); put(fx,piep(880,.28)*db(-13),.6); put(fx,piep(660,.16)*db(-14),start+S+.6); put(fx,piep(520,.22)*db(-14),start+S+.8)
    if nr in("03","05"):
        bed+=funk(L,k)*db(-34); put(fx,squelch(k)*db(-15),.35); put(fx,squelch(k+1,.22)*db(-15),start+S+.25)
    if nr=="04": bed+=zelt(L,k,glaeser=.45)*db(-22.5)
    if nr=="06": bed+=zelt(L,k,blas=False,hell=1300,glaeser=.3)*db(-26); put(fx,piep(740,.12)*db(-14),.45); put(fx,piep(988,.16)*db(-14),.6); put(fx,piep(740,.16)*db(-15),start+S+.7)
    if nr=="07": bed+=funk(L,k)*db(-37)+drone(L,k)*db(-25); put(fx,squelch(k)*db(-16),1.1); put(fx,squelch(k+1,.2)*db(-16),start+S+.25)
    if nr=="08":
        loes=start+S*anteil; bed+=drone(L,k,loes)*db(-23); z=zelt(L,k)*db(-24); t=np.arange(n)/SR; bed+=z*np.clip((t-loes)/3,0,1)
    bed=fade(bed,.8 if nr not in("01",) else 0,1.3)
    env=np.zeros(n); i=int(start*SR); env[i:i+len(v)]=np.abs(v[:n-i]); env=signal.sosfiltfilt(signal.butter(1,1.2,"low",fs=SR,output="sos"),env).clip(0)
    bed*=db(4.5)/(1+.5*np.minimum(env/.7,1)) # Kulisse weicht der Stimme
    out=bed+fx; out[:,i:i+len(v)]+=v[:n-i]
    if A=="nah": out[:,i:i+len(v)]+=hall(v[:n-i],.35,k,1.)*db(-19)
    return out,start,v,bed
def anteil_schluss(text,saetze=3):
    s=re.split(r"(?<=[.!?])\s+",text.strip()); return 1-len(" ".join(s[-saetze:]))/len(text)
def mische(nr,quelle,ziel,text,anteil=None):
    out,start,v,bed=szene(nr,load(quelle),anteil if anteil is not None else anteil_schluss(text))
    i=int(start*SR); b=bed[:,i:i+len(v)]; abst=20*np.log10(rms(v)/rms(b))
    with tempfile.TemporaryDirectory() as d:
        w=os.path.join(d,"x.wav"); wavfile.write(w,SR,(out/np.abs(out).max()*.9).T.astype(np.float32))
        f="loudnorm=I=-16:TP=-1.5:LRA=11"
        j=subprocess.run([ffmpeg(),"-hide_banner","-i",w,"-af",f+":print_format=json","-f","null","-"],stderr=subprocess.PIPE,text=True).stderr
        m=json.loads(j[j.rindex("{"):j.rindex("}")+1])
        f+=f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
        subprocess.run([ffmpeg(),"-y","-v","error","-i",w,"-af",f+f",aresample={SR}","-c:a","libmp3lame","-b:a","128k","-map_metadata","-1","-metadata",f"title=Audio {nr}",ziel],check=True)
    print(nr,"Dauer %.1f s, Stimme %.1f dB ueber Kulisse"%(out.shape[1]/SR,abst),flush=True)
