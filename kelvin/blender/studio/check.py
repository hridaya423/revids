"""Automated inspection. The projector is evaluated in board space on each finish."""
sc.render.motion_blur_shutter=.33
sc.view_settings.exposure=-.09
sc.cycles.max_bounces=5
world.inputs[1].default_value=.119
world.inputs[0].default_value=(.34,.54,.93,1)
board=solid('Midnight mask','082637',.41,.342,.0011,61,.27)
trace=solid('Masked copper','17455a',.574,.32,.0006,53,.29)
gold=solid('ENIG','f5b361',.916,.237,.00052,60,.21)
bore=solid('Bore','100e0c',.19,.569)
edge=solid('Solder resist','0a1e31',.34,.264,.00065,37,.39)
tin=solid('Terminals','d9d5ca',.908,.286,.00069,40)
ceramic=solid('Ceramic','373640',.2,.383,.0009,43)
nickel=solid('Nickel','826b51',.84,.42,.00061,36)
ink=solid('Silk','b9bbad',.12,.6,.002,37)
def projector(ma,power):
 nt=ma.node_tree
 x,y,z=separate(nt,nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'])
 offset=nt.nodes.new('ShaderNodeValue').outputs[0]
 for f in (219,239):
  offset.default_value=1.54*(f-226)-.24
  offset.keyframe_insert('default_value',frame=f)
 axis=calc(nt,'ADD',y,calc(nt,'MULTIPLY',x,.36))
 axis=calc(nt,'ADD',axis,calc(nt,'MULTIPLY',z,.54))
 t=calc(nt,'ABSOLUTE',calc(nt,'SUBTRACT',axis,offset),0)
 shade=ramp(nt,t,[(0,'ff9c70'),(.042,'ff3414'),(.088,'d51805'),(.162,'670900'),(.4,'290500'),(1,'000000')])
 p=bsdf(ma)
 nt.links.new(shade,p.inputs['Emission Color'])
 p.inputs['Emission Strength'].default_value=power
for ma,power in ((board,1.025),(trace,1.72),(edge,1.2),(gold,7.3),(tin,5),(ceramic,2),(nickel,1.2),(ink,3)):
 projector(ma,power)
box(0,9,-.418,65,70,.8,board,0)
for sign in (-1,1):
 for row in range(-7,24):
  y=row*1.06
  for col in range(6):
   x=sign*(1.758+col*1.06)
   if (col==5 and row%6 in (2,3)) or (col==4 and row%6==3):continue
   cylinder(x,y,-.008,.385,.038,edge,.01,40)
   cylinder(x,y,.009,.317,.055,gold,.014,48)
   dx=x+sign*.511
   bar([(x,y,-.036),(x+sign*.15,y,-.036),(dx,y+.362,-.036),(dx,y+.53,-.036)],.052,trace)
   cylinder(dx,y+.53,.002,.121,.025,nickel,.005,28)
   cylinder(dx,y+.53,.016,.083,.007,bore,.003,24)
 for lane in range(7):
  x=sign*(.114+lane*.188)
  drift=.068*lane
  bar([(x,-16,-.034),(x,-1+drift,-.034),(x+.23*sign,-.77+drift,-.034),(x+.23*sign,2.08-drift,-.034),(x,2.31-drift,-.034),(x,37,-.034)],.049,trace)
 for row in range(-5,18,2):
  y=row*1.06
  x=sign*7.992
  box(x,y,.276,.86,1.437,.581,ceramic,.072)
  for t in (-1,1):
   box(x,y+t*.625,.277,.878,.321,.586,tin,.061)
   box(x,y+t*.672,.012,1.02,.52,.071,gold,.034)
  bar([(x-sign*.62,y-.41,.001),(x-sign*.62,y-1.01,.001),(x+sign*.64,y-1.01,.001),(x+sign*.64,y-.41,.001)],.041,ink)
epoxy=solid('Mould compound','141920',.14,.49,.00085,27)
for sign in (-1,1):
 for col in range(4):
  x=sign*(2.425+col*1.445)
  box(x,21,2.21,1.22,1.244,4.422,epoxy,.082)
  box(x,20.38,1.95,.326,.149,3.93,nickel,.038)
  box(x,20.29,.16,.327,.55,.33,tin,.05)
  box(x,20.22,.025,.432,.95,.091,gold,.019)
 box(sign*5.4,23,2.947,8,3.1,2.44,ceramic,.097)
 box(sign*9.5,15,3.11,1.7,12.076,6.21,epoxy,.138)
box(0,25.5,4.35,28,2,5.432,epoxy,.082)
box(0,33,1.45,22,.9,9.2,epoxy,.091)
box(0,32.52,1,2.755,.12,.63,screen('Rim','ff923d',3),.05)
area((-10,4,5),(0,1,0),783,1.7,21,(.18,.418,1))
area((8,14,7),(2,1,0),625,3.25,9,(1,.671,.305))
area((-5.1,16,2.6),(0,1,0),490,1.2,10,(.33,.697,1))
area((11,-1,3),(.7,2,0),833,2.5,13,(.455,.606,1))
area((-5,-11,4),(-3,1,0),416,2,7,(1,.472,.24))
for f in range(219,241):
 y,dist,height,yaw,tilt,lens,iris=pchip([
  (219,-2.7,10.8,18.5,-6.8,-18,68,.046),
  (224,-1.3,11.3,13.4,-4.9,-13,62,.046),
  (228,.396,11.6,9.1,-2.4,-6.9,57,.054),
  (231,2.5,10.7,4.032,-.73,-2.5,46,.079),
  (234,9.25,8.19,.734,-.06,-.16,34,.13),
  (239,18.47,7.17,.37,0,0,32,.18)],f)
 camera(f,(yaw,y-dist,height),(0,y,.01),lens,iris,roll=tilt)
