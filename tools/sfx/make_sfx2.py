# أصوات الفصل الأول: ريح (حلقة)، ثغاء، جرس، طقّة باب، نقرة عود، نفخة. تركيب محلي بالأرقام فقط.
import numpy as np, wave, sys, os
SR=22050
out=sys.argv[1]
rng=np.random.default_rng(3)
def save(name,x):
    x=np.clip(x/ (np.max(np.abs(x))+1e-9)*0.85,-1,1)
    with wave.open(os.path.join(out,name+'.wav'),'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def lp(x,a):  # مرشح تمرير منخفض بسيط
    y=np.zeros_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
t=lambda d: np.arange(int(SR*d))/SR
# ريح: ضجيج مرشّح بموجة سعة بطيئة، حلقة بلا قطع (طول بعدد صحيح من دورات التعديل)
d=12.0; n=rng.standard_normal(int(SR*d)); w=lp(n,0.02)*0.6+lp(n,0.006)*1.6
env=0.6+0.4*np.sin(2*np.pi*t(d)/6.0)*np.sin(2*np.pi*t(d)/4.0+1)
w=w*env; fade=int(SR*1.0); w[:fade]=w[:fade]*np.linspace(0,1,fade)+w[-fade:]*np.linspace(1,0,fade); w=w[:-fade]
save('wind',w)
# ثغاء: موجة منشارية مع اهتزاز (vibrato) ونطاقات صوتية
d=0.7; tt=t(d); f=310+25*np.sin(2*np.pi*7*tt)*np.minimum(1,tt*4); ph=np.cumsum(f)/SR
saw=2*(ph%1)-1; v=lp(saw,0.25)+0.3*lp(saw,0.6); env=np.minimum(1,tt*20)*np.exp(-tt*2.2)*(1+0.3*np.sin(2*np.pi*11*tt))
save('baa',v*env)
# جرس نحاسي صغير
d=1.4; tt=t(d); b=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in [(880,1,3),(1320*1.01,0.5,4),(2010,0.35,6),(2760,0.2,8)])
save('bell',b)
# طقّة خشب + شد حبل
d=0.35; tt=t(d); k=rng.standard_normal(len(tt))*np.exp(-tt*60)+0.8*np.sin(2*np.pi*180*tt)*np.exp(-tt*25)
save('gate',k)
# نقرة عود (Karplus-Strong) على ري؛ اللعبة ترفع الطبقة لكل نعجة
def ks(freq,d):
    N=int(SR/freq); buf=rng.uniform(-1,1,N); y=np.zeros(int(SR*d))
    for i in range(len(y)):
        y[i]=buf[i%N]; buf[i%N]=0.5*(buf[i%N]+buf[(i+1)%N])*0.996
    return y*np.exp(-np.arange(len(y))/SR*1.5)
save('pluck',ks(293.66,1.2))
# نفخة تبديل قصيرة
d=0.12; tt=t(d); save('swap',lp(rng.standard_normal(len(tt)),0.3)*np.sin(np.pi*tt/d))
