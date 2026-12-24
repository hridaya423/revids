key,rim,card,edge=studio_set('cinema')
sc.cycles.max_bounces=7
sc.render.motion_blur_shutter=.45
sc.view_settings.exposure=.18
wire=solid('Enamelled magnet wire','bb612d',.922,.254,.00251,64,.563)
bsdf(wire).inputs['Coat Tint'].default_value=rgba('f6b17f')
bsdf(wire).inputs['Coat Roughness'].default_value=.162
cut=solid('Tinned tail','bacadb',.949,.304,.0017,72)
core=solid('Painted iron powder','214336',.24,.51,.014,9,.164)
pitch=solid('Potting compound','141d20',.077,.466,.008,22,.144)
gold=solid('Metal plane','bc8c54',.94,.332,.002,32)
silk=solid('Registration','b8bba1',.042,.557,.003,47)
solder=solid('Dark green solder mask','102525',.16,.479,.007,34,.117)
traces=solid('High current path','17635a',.44,.326,.003,38,.421)
ceramic=solid('SMD epoxy','443638',.136,.382,.005,35)
R=9.24
core_profile=frame_rect(R,0,4.99,6.29,.75,14)
revolve('Toroid',0,0,core_profile,core,236)
count=41
pitchAngle=m.radians(351)/count
rand=random.Random(113)
wire_profile=frame_rect(R,0,6.009,7.342,1.251,15)
top=min(range(len(wire_profile)),key=lambda i:abs(wire_profile[i][0]-R)+2*abs(wire_profile[i][1]+3.672))
wire_profile=wire_profile[top:]+wire_profile[:top]
profile=[]
for j,point in enumerate(wire_profile):
    nextpoint=wire_profile[(j+1)%len(wire_profile)]
    d=m.dist(point,nextpoint);N=max(1,m.ceil(d/.163))
    for k in range(N):
        profile.append(tuple(np.array(point)+(np.array(nextpoint)-np.array(point))*k/N))
v=[]
for i in range(count):
    error=rand.uniform(-.018,.018)
    twist=rand.uniform(-.056,.056)
    for j,(r,z) in enumerate(profile):
        k=j/len(profile)
        tilt=twist*.28*m.sin(m.tau*k)
        r+=error+twist*.54*m.sin(m.tau*k)**3
        z+=.043*m.sin(i*2.97+k*3.11)
        phi=-m.pi/2+m.radians(4.5)+(i+k)*pitchAngle+tilt
        v.append((m.cos(phi)*r,m.sin(phi)*r,z))
for s in (-1,1):
    p=np.array(v[0] if s<0 else v[-1])
    q=np.array((-s*1.124,-10.56,-5.27))
    first=p+np.array((s*.191,0,-.08))
    second=q+np.array((0,.11,.82))
    tail=[tuple(p*(1-u)**3+3*first*u*(1-u)**2+3*second*u*u*(1-u)+q*u**3) for u in np.linspace(0,1,28)]
    v=tail[::-1]+v if s<0 else v+tail
    cylinder(*q,.676,.441,cut,.061,52)
    cylinder(*q,1.034,.21,gold,.025,52,.68)
bar(v,.428,wire,'Continuous winding',5)
box(0,0,-6.17,79,79,1.587,solder,.116)
cylinder(0,0,-4.96,11.73,.723,pitch,.09,144,6.54)
cylinder(0,0,-5.316,13.664,.067,silk,.013,196,13.554)
for i in range(42):
    a=i*m.tau/42
    x,y=14.54*m.cos(a),14.54*m.sin(a)
    cylinder(x,y,-5.337,.243,.105,gold,.024,34,.106)
    cylinder(x,y,-5.367,.094,.052,pitch,0,24)
for s in [-1,1]:
    for j in range(11):
        q=15.44+j*.645
        bar([(s*q,-23,-5.356),(s*q,6,-5.356),(s*(q+6.3),12.3,-5.356),(s*(q+6.3),21,-5.356)],.193,traces)
    for j in range(6):
        y=(j-3)*3.15
        x=s*(17.66+.83*m.sin(j*.4))
        box(x,y,-4.741,3.22,1.51,1.203,ceramic,.062)
        for d in [-1,1]:
            box(x+d*1.54,y,-4.741,.605,1.55,1.271,cut,.061)
    for j in range(12):
        y=16.78+j*.536
        bar([(-32,s*y,-5.36),(-13,s*y,-5.36),(-3,s*(y+10),-5.36),(31,s*(y+10),-5.36)],.14,traces)
for i in range(14):
    j=i%7;s=2*(i//7)-1
    y=(j-3)*3.65
    x=s*(15.906+1.59*m.sin(j*.916))
    marking('R'+str(i+1),x+1.63*s,y-1.38,-5.334,.862,silk)
    for k in range(7):
        y2=y+k*.421
        x2=x+1.49*s
        bar([(x2,y2,-5.361),(x2+j*.043,y2-.21,-5.361),(x2+(1+k*.55)*s,y2-1.38,-5.361),(x2+(1+k*.55)*s,13,-5.361)],.103,traces)
keep_group(body)
key.data.energy=21300;key.data.size_y=12
rim.data.energy=19100;rim.data.color=(.287,.593,1)
card.data.size_y=1.61;card.data.energy=11407
area((-16,3,11),(0,0,0),1180,5.2,21,(.781,.943,1))
for f in range(1095,1121):
    t=(f-1100)/16
    roll=-6-26*t
    view(f,(0,0,1.07),38.62-5.81*t,(-19.5+19*t,-9+17*t,roll),.026,-2.209,0,96)
    loc=(-39+68*t,26-4*t,21)
    key_transform(key,f,loc,(-Vector(loc)).to_track_quat('-Z','Y').to_euler())
