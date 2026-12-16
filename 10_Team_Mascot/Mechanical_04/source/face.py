"""Project the drawn facial features onto the same continuous cheek surface as the head."""
def face():
    import numpy as np
    # Height, width radius, forward reach and rear reach of the skull.
    levels=np.array([
        (-236,4,171, -163),(-231,31,183,-121),(-214,70,194,-61),
        (-187,116,202,21),(-150,159,211,102),(-114,188,219,159),
        (-76,203,222,188),(-40,210,220,204),(18,215,222,214),
        (87,217,223,219),(144,198,201,200),(198,143,152,150),
        (224,77,86,84),(237,4,5,5)
    ],dtype=float)
    slopes=np.gradient(levels[:,1:],levels[:,0],axis=0)
    def section(z):
        i=max(0,min(len(levels)-2,int(np.searchsorted(levels[:,0],z))-1))
        h=levels[i+1,0]-levels[i,0]
        t=(z-levels[i,0])/h
        f=t*t*(3-2*t)
        return (1-f)*levels[i,1:]+f*levels[i+1,1:]+h*t*(1-t)*((1-t)*slopes[i]-t*slopes[i+1])
    def surface(x,z):
        width,depth,rear=section(z)
        mid=(rear-depth)*.5
        curve=max(0,1-abs(x/width)**2.4)**(1/2.4)
        y=mid-(depth+mid)*curve
        # Eye sockets, low cheekbones, narrow nose bridge and rounded lip profile.
        y+=6*math.exp(-((abs(x)-86)/61)**2-((z+59)/31)**2)
        y-=4*math.exp(-((abs(x)-109)/60)**2-((z+111)/39)**2)
        y-=15*math.exp(-(x/16)**2-((z+128)/17)**2)
        y-=5*math.exp(-(x/11)**2-((z+104)/29)**2)
        y-=3*math.exp(-(x/32)**2-((z+166)/14)**2)
        return y
    n=144
    points=[]
    polys=[]
    for i,z in enumerate(np.linspace(-236,237,159)):
        w,d,b=section(z)
        for j in range(n):
            a=TAU*j/n
            x=w*sin(a)
            y=surface(x,z) if cos(a)>=0 else (b-d)*.5-(d+b)*.5*cos(a)
            points.append((x,y,z))
            if i:
                k=(i-1)*n+j
                m=(i-1)*n+(j+1)%n
                polys.append((k,m,m+n,k+n))
    polys.extend([tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))])
    mesh('Head • sculpted jaw and sockets',points,polys,skin,True,1)

    def inkline(name,coords,color,width,depth=5):
        return tube(name,[(x,surface(x,z)-depth,z,w) for x,z,w in coords],width,color)
    def fill(name,x1,x2,low,high,material,depth,count=54):
        vs=[]
        fs=[]
        for j in range(count+1):
            x=x1+(x2-x1)*j/count
            bottom,top=low(x),high(x)
            if top<bottom:top=bottom
            for k in range(9):
                z=bottom+(top-bottom)*k/8
                vs.append((x,surface(x,z)-depth,z))
                if k and j:
                    a=len(vs)-1
                    fs.append((a-10,a-1,a,a-9))
        mesh(name,vs,fs,material)
    def oval(name,x,z,w,h,color,depth,tilt=0):
        def offset(u):
            return h*sqrt(max(0,1-((u-x)/w)**2))
        fill(name,x-w,x+w,lambda u:z+tilt*(u-x)-offset(u),lambda u:z+tilt*(u-x)+offset(u),color,depth,32)

    liner=flat('Lash brown','39263F')
    amber=flat('Chestnut','865254')
    lowlight=flat('Lid shadow','E9BEB3')
    for side in (-1,1):
        cx=side*84
        cz=-65 if side==1 else -64
        def span(x):
            t=(x-cx)/49
            return max(0,1-t*t)**.69
        def tilt(x):
            return (x-cx)*side*.115
        def upper(x):
            return cz+28*span(x)+tilt(x)
        def lower(x):
            return cz-24*span(x)+tilt(x)
        fill('Eye white',cx-49,cx+49,lower,upper,flat('Sclera','FFF8EC'),1.65)
        fill('Fringe shadow',cx-49,cx+49,lambda x:upper(x)-9*span(x),upper,flat('Sclera shadow','EDD6D1'),2)
        # Colour bands are clipped to the eye aperture before surface projection.
        ix=cx-(10 if side<0 else 14)
        iz=cz+3
        def iris(name,w,h,material,depth,lo=-50,hi=50):
            def dy(x):return h*sqrt(max(0,1-((x-ix)/w)**2))
            def bottom(x):return max(lower(x),iz-dy(x))
            def top(x):return min(upper(x),iz+dy(x))
            def clip(x,z):return max(bottom(x),min(top(x),z))
            fill(name,ix-w,ix+w,lambda x:clip(x,iz+lo),lambda x:clip(x,iz+hi),material,depth)
        iris('Limbal ring',26.7,31,liner,2.5)
        iris('Jade',24.3,28,flat('jade','759591'),3,-25,28)
        iris('Upper iris',24.2,28,flat('deep jade','4B596C'),3.5,4,28)
        iris('Iris shade',24,28,flat('under lid','3D3B54'),3.8,14,28)
        oval('Pupil',ix-2,iz,6.1,12.6,liner,4.5,-.08)
        inkline('Iris crescent',[(ix-18,iz-13,.06),(ix-7,iz-21,.84),(ix+5,iz-21.7,1),(ix+17,iz-13,.05)],flat('sea glass','BBCEAF'),3,5.2)
        for x,z,r in [(-10,10,4.8),(-4,14,1.55),(13,-11,2.3)]:
            oval('Catchlight',ix+x,iz+z,r,r*.92,chalk,6)
        for x,z in [(-12,-11),(9,-15),(16,-6)]:
            inkline('Iris fleck',[(ix+x*.75,iz+z*.75,.2),(ix+x,iz+z,1)],ivory,1,5.6)
        def stroke(name,pts,color,width,depth=7):
            inkline(name,[(cx+side*x,cz+z,w) for x,z,w in pts],color,width,depth)
        lash=[(-49,-5,.06),(-39,11,.49),(-19,22.5,.95),(5,28.5,1.14),(26,26,1.27),(43,18,1.26),(50,8,.19)]
        stroke('Upper lashes',lash,liner,4)
        stroke('Eyelid', [(-39,22,.05),(-18,34,.64),(1,38,.54),(28,34,.02)],amber,1.65)
        stroke('Wing',[(28,25,.75),(44,22,1.05),(58,29,.01)],liner,3.6)
        stroke('Outer lash',[(40,18,1),(49,17,.78),(57,20,.01)],liner,2.9)
        stroke('Lower lid',[(-26,-21,.05),(-5,-25,.48),(12,-21.9,.76),(32,-13.6,.75),(43,-4,.02)],liner,1.85)
        for j in [17,24,30]:
            z=lower(cx+j*side)-cz
            stroke('Fine lash',[(j,z,1),(j+4,z-5,.02)],liner,1.3)
        stroke('Brow',[(-44,74,.05),(-24,81,1),(-2,85,1.22),(24,81,.63),(40,75,.03)],thread,3.35)
        for j in range(6):
            x=7+j*7
            z=-51+3*abs(j-2.5)
            stroke('Rose hatch',[(x,z-5,.04),(x+3,z+2,1),(x+7,z+10,.06)],flat('rose pencil','F39986'),1.44)
    oval('Nose light',-7,-124,3.3,2.5,chalk,2.9)
    inkline('Nostril',[(-6,-135,.06),(-2,-137,1),(1,-136,.1)],faint,1.43)
    # One corner lifts slightly, as if a small part finally fits.
    inkline('Smile',[(-23,-164,.08),(-15,-167,.93),(-3,-168,1),(8,-167,.85),(20,-163,.34),(22,-162,.01)],amber,1.97)
    inkline('Smile tip',[(15,-165,.2),(20,-162,1),(23,-162,.04)],liner,1.23)
    inkline('Lip light',[(-6,-176,.06),(0,-177,.8),(6,-176,.05)],white,1.65)
