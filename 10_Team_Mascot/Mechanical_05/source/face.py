"""Project the drawn facial features onto the same continuous cheek surface as the head."""
def face():
    import numpy as np
    # Height, width radius, forward reach and rear reach of the skull.
    levels=np.array([
        (-231,3,189,-183),(-228,13,195,-155),(-218,30,198,-119),
        (-203,55,200,-69),(-184,87,202,-7),(-161,125,206,65),
        (-147,145,209,101),(-135,155,212,122),(-113,168,216,156),
        (-76,184,221,188),(-40,198,220,204),(18,212,222,214),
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
        height=min(1,max(0,(z+216)/124))
        exponent=1.89+.51*height*height*(3-2*height)
        curve=max(0,1-abs(x/width)**exponent)**(1/exponent)
        y=mid-(depth+mid)*curve
        # Eye sockets, low cheekbones, narrow nose bridge and rounded lip profile.
        y+=6*math.exp(-((abs(x)-86)/61)**2-((z+59)/31)**2)
        y-=2.5*math.exp(-((abs(x)-103)/54)**2-((z+98)/30)**2)
        y-=13*math.exp(-(x/15)**2-((z+127)/15)**2)
        y-=5*math.exp(-(x/11)**2-((z+104)/29)**2)
        y-=3*math.exp(-(x/32)**2-((z+170)/14)**2)
        y+=1.5*math.exp(-(x/29)**2-((z+188)/11)**2)
        y-=2.6*math.exp(-(x/28)**2-((z+212)/13)**2)
        return y
    n=144
    points=[]
    polys=[]
    for i,z in enumerate(np.linspace(levels[0,0],levels[-1,0],201)):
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
    crease=flat('Fine graphite','98696C')
    for side in (-1,1):
        cx=side*81
        cz=-67 if side==1 else -66
        def span(x):
            t=(x-cx)/49
            return max(0,1-t*t)**.59
        def tilt(x):
            return (x-cx)*side*.135
        def upper(x):
            return cz+20.5*span(x)+tilt(x)
        def lower(x):
            return cz-19.5*span(x)+tilt(x)
        fill('Eye white',cx-49,cx+49,lower,upper,flat('Sclera','FFF8EC'),1.65)
        fill('Fringe shadow',cx-49,cx+49,lambda x:upper(x)-9*span(x),upper,flat('Sclera shadow','EDD6D1'),2)
        # Colour bands are clipped to the eye aperture before surface projection.
        ix=cx-(9 if side<0 else 14)
        iz=cz+2
        def iris(name,w,h,material,depth,lo=-50,hi=50):
            def dy(x):return h*sqrt(max(0,1-((x-ix)/w)**2))
            def bottom(x):return max(lower(x),iz-dy(x))
            def top(x):return min(upper(x),iz+dy(x))
            def clip(x,z):return max(bottom(x),min(top(x),z))
            fill(name,ix-w,ix+w,lambda x:clip(x,iz+lo),lambda x:clip(x,iz+hi),material,depth)
        iris('Limbal ring',24.8,27,liner,2.5)
        iris('Jade',22.6,25,flat('jade','759591'),3,-22,25)
        iris('Upper iris',22.5,25,flat('deep jade','4B596C'),3.5,1,25)
        iris('Iris shade',22.4,25,flat('under lid','3D3B54'),3.8,10,25)
        oval('Pupil',ix-1.5,iz+1,5.6,10.9,liner,4.5,-.08)
        inkline('Iris crescent',[(ix-15,iz-10,.06),(ix-5,iz-15.4,.84),(ix+5,iz-16,1),(ix+16,iz-10,.05)],flat('sea glass','BBCEAF'),2.4,5.2)
        for x,z,r in [(-10,7,4.25),(-4,10,1.35),(12,-8,2.0)]:
            oval('Catchlight',ix+x,iz+z,r,r*.92,chalk,6)
        for x,z in [(-12,-9),(8,-11),(15,-5)]:
            inkline('Iris fleck',[(ix+x*.75,iz+z*.75,.2),(ix+x,iz+z,1)],ivory,1,5.6)
        def stroke(name,pts,color,width,depth=7):
            inkline(name,[(cx+side*x,cz+z,w) for x,z,w in pts],color,width,depth)
        lash=[(-49,-6,.04),(-41,5,.43),(-19,16.8,.94),(5,21.5,1.16),(27,21.5,1.28),(44,14,1.22),(49,6,.24)]
        stroke('Upper lashes',lash,liner,3.9)
        stroke('Eyelid',[(-40,15,.05),(-20,26,.68),(4,31,.55),(34,29,.02)],amber,1.55)
        stroke('Lid accent',[(-35,18,.03),(-26,24,1),(-11,29,.01)],crease,.72)
        stroke('Wing',[(25,21,.73),(44,19,1.09),(58,25,.01)],liner,3.5)
        stroke('Outer lash',[(39,15,1),(50,14,.77),(56,17,.01)],liner,2.7)
        stroke('Lower lid',[(-34,-19.3,.04),(-12,-20.9,.44),(13,-17.1,.78),(33,-9.3,.86),(46,.7,.02)],liner,1.75)
        stroke('Lower fold',[(-20,-26,.04),(1,-25,.72),(26,-18,.05)],crease,.93)
        for j in [20,27,33]:
            z=lower(cx+j*side)-cz
            stroke('Fine lash',[(j,z,1),(j+4,z-5,.02)],liner,1.3)
        stroke('Brow',[(-44,63,.05),(-23,70,.95),(-2,73,1.13),(24,72,.63),(40,66,.03)],thread,3.05)
        for j in range(5):
            x=6+j*7.2
            z=-43+2*abs(j-2.5)
            stroke('Rose hatch',[(x,z-5,.04),(x+3,z+1,1),(x+7,z+9-j%2*3,.06)],flat('rose pencil','E98F83'),1.05)
    oval('Nose light',-7,-124,3.3,2.5,chalk,.75)
    inkline('Nostril',[(-6,-135,.06),(-2,-137,1),(1,-136,.1)],faint,1.32,.66)
    # One corner lifts slightly, as if a small part finally fits.
    inkline('Smile',[(-18,-170,.06),(-11,-171.5,.86),(-2,-172,1),(9,-171,.8),(18,-168,.03)],amber,1.78,.8)
    inkline('Smile tip',[(12,-170,.2),(16,-168,.86),(19,-167,.04)],liner,1.1,1.2)
    inkline('Lip light',[(-5,-179,.06),(1,-180,.75),(6,-179,.05)],white,1.44,.6)
