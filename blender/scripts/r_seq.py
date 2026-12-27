from scene import *
NF=44; f=make_foam(); c.adaptive_threshold=.06; c.transparent_max_bounces=64
os.makedirs('out/seq',exist_ok=True)
order=sorted(range(NF),key=lambda i:(i%4!=0,i%2!=0,i))
for i in order:
    p='out/seq/%02d.png'%i
    if os.path.exists(p): continue
    t=i/(NF-1); seqstate(t); seqcam(t); f.hide_render=not(.05<t<.72); render(p,1200,900,20)
