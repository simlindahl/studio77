import bpy as b, os
from math import *
s=b.context.scene; O=b.data.objects
s.frame_set(258)
for obj in s.objects: obj.animation_data_clear()
for m in b.data.materials:
 if m.node_tree:m.node_tree.animation_data_clear()
s.camera.data.animation_data_clear()
s.render.use_sequencer=False;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=8;s.cycles.max_bounces=2;s.cycles.use_animated_seed=False
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=8
s.camera.data.lens=60;s.camera.location.x-=.54
def pair(n):return [O[n],O[n+'.001']]
# STUDIO 77. Units in seconds. All three performances cut back to the same neutral pose.
def ease(t,a,z):
 x=max(0,min(1,(t-a)/(z-a)))
 return x*x*(3-2*x)
def hold(t,a,c,d,e):
 return ease(t,a,c)-ease(t,d,e)
def ring(t,a):
 x=max(0,t-a)
 return sin(17*x)*exp(-5*x)
def pose(k,t,T):
 def bell(a,w):return exp(-((t-a)/w)**2)
 H=lambda *a:hold(t,*a)
 read=k=='blick'; ok=k=='nick'; joke=k=='blink'
 edge=ease(t,0,.2)*(1-ease(t,T-.42,T-.12))
 breath=.5-.5*cos(2*pi*t/T)
 # Eyes find the cue before the head. A tiny second read, then audience contact.
 gaze=read*(H(.15,.26,1.51,1.66)-.29*H(.84,.93,1.12,1.22))
 card=read*(H(.25,.68,1.34,2.02)+.15*bell(1.13,.1))
 tip=read*(H(.36,.79,1.48,1.92)-.12*bell(2.03,.15))
 arc=read*H(.5,.91,1.36,1.85)
 closed=read*H(1.53,1.61,1.65,1.76)
 lift=read*H(1.65,1.92,2.35,2.82)
 # One assent with a small recovery, keep the microphone planted.
 nod=ok*(-.28*H(.16,.42,.46,.66)+H(.46,.76,.87,1.34)-.10*bell(1.42,.15))
 # The tilted head waits for the wink to finish.
 lean=joke*(H(.22,.74,1.42,1.96)-.14*bell(.19,.12))
 wink=joke*H(.76,.86,1.10,1.23)
 cue=joke*H(.34,.75,1.22,1.72)
 smile=ok*H(.72,1.12,1.72,2.10)+joke*H(.55,.88,1.52,2.06)+lift
 bounce=edge*(ok*(ring(t,.71)-.55*ring(t,1.25))+read*(ring(t,.72)-.9*ring(t,1.84))+joke*(ring(t,.66)-.7*ring(t,1.79)))
 head=O['Huvud']
 head.location.z=2.38+.046*breath-.207*nod+.096*lean-.052*tip+.045*lift
 head.rotation_euler=(.016+.245*nod+.105*tip-.05*lean-.051*lift,.014-.126*tip+.21*lean+.038*smile,-.086-.28*tip+.105*lean+.03*smile)
 O['Rune'].rotation_euler.y=.012-.046*arc+.051*cue
 O['Blink'].scale=(max(.001,wink),)*3
 O['Mustasch'].rotation_euler.y=.053*lean-.025*nod+.06*bounce+.034*smile
 O['Leende'].scale.x=1+.13*smile
 for i,eye in enumerate(pair('Öga')):
  opened=1-i*wink
  eye.scale=(max(.001,opened),1,max(.014,opened*(1-closed)*(1-.13*max(nod,0)+.064*lift)))
  pupil=pair('Pupill')[i]
  pupil.location.x=.06+.036*gaze-.052*lift-.028*smile
  pupil.location.z=-.05-.059*gaze+.036*lift+.031*smile+.025*nod
  white=O['Vanilj.003' if i else 'Vanilj']
  white.location.x=.009-.039*gaze
  white.location.z=-.022-.016*gaze
  glint=O['Vanilj.004' if i else 'Vanilj.001']
  glint.location.x=pupil.location.x-.021
  glint.location.z=pupil.location.z+.097
  brow=pair('Bryn')[i]
  brow.location.z=.51+.015*breath+(.091 if i==0 else -.035)*arc-.147*i*wink+.063*lean-.026*nod+(.102 if i else .018)*lift+.045*ok*bell(.39,.17)
  brow.rotation_euler.y=(1 if i else -1)*(.185*arc-.135*lean-.079*lift)
  hand=pair('Hand')[i]
  u=.025*breath+(.26 if i else .061)*cue-(.051 if i else .019)*nod+(.187 if i else -.028)*card
  hand.location.z=[.95,.77][i]+u
  hand.rotation_euler.y=.04+(.17 if i else -.06)*cue+(.115 if i else 0)*card
  pair('Ärm')[i].rotation_euler.y=u*(-.56 if i else .56)
  pair('Antenn')[i].rotation_euler.y=(.121 if i else -.09)*bounce
 for n in range(11):
  mat=b.data.materials.get('Nivå '+str(n))
  if mat:mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.035+1.6*max(0,min(1,1.2+1.3*breath+cue*5+abs(nod)*3-n))
shots={'blick':84,'nick':60,'blink':60}
def render(k,i):
 path=os.path.abspath(f'frames/{k}/{i:03}.png')
 if os.path.exists(path):return
 pose(k,i/24,shots[k]/24)
 s.render.filepath=path
 b.ops.render.render(write_still=True)
for k,i in [('blick',0),('blick',24),('blick',48),('nick',19),('blink',23),('blink',31)]:render(k,i)
for k,n in shots.items():
 for i in range(n):render(k,i)
