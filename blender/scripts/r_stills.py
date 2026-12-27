from scene import *
k=sys.argv[1]
if k=='hero':
    hero()
    for n_,s_ in (('clean',CLEAN),('dirty',DIRTY)): state(**s_); render('out/hero-%s.png'%n_,2240,1260,40)
if k=='herom':
    herom()
    for n_,s_ in (('clean',CLEAN),('dirty',DIRTY)): state(**s_); render('out/herom-%s.png'%n_,900,1660,36)
if k=='rest':
    look((3.4,-3.2,.75),(.95,-1.3,.42),70)
    for n_,s_ in (('clean',CLEAN),('dirty',DIRTY)): state(**s_); render('out/wheel-%s.png'%n_,1200,900,32)
    state(**CLEAN); topcam(); render('out/top.png',2000,840,32); strip.hide_render=False
    look((1.9,-3.9,.85),(.62,-2.2,.62),75); render('out/light.png',1200,900,32)
    drops(-1.98,.5,.5,2600); dropcam(); render('out/drops.png',1600,1200,48)
