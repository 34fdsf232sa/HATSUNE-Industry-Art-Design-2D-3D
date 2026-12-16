from pathlib import Path
s=Path(__file__).with_name('pose.py').read_text()
exec(compile(s.split('args=sys.argv')[0],'pose.py','exec'))
samples=[
 ((1440,1800),(630,-1780,-160),(-192,-130,-168),976,7,(12,-19,-23),(7,12,3),(-6,-16,-8),(.16,.16),.42),
 ((1440,1800),(720,-2050,-540),(-185,-113,-184),927,-14,(15,-8,-23),(18,12,-5),(-8,-23,-2),(.19,.15),.25),
 ((1440,1800),(50,-1870,-320),(-216,-108,-157),948,13,(14,-18,-29),(11,12,-5),(-13,-18,-12),(.162,.17),.5),
 ((1440,1800),(615,-2240,-478),(-185,-113,-128),926,0,(16,-23,-15),(9,12,-8),(-6,-12,10),(.18,.174),.26)]
for index in map(int,sys.argv[sys.argv.index('--')+1:]):
    charge()
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    key='03_Trial'+str(index)
    shots[key]=samples[index]
    frame(key,False)
