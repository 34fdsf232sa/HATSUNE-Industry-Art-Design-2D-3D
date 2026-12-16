for f in ('Thumb','Index','Middle'):
 print(f,[(round(px(before@pt).x),round(px(before@pt).y)) for pt in chains[f]])
print('axes',[(px(before@(center+V(v)))-px(world))[:] for v in [(50,0,0),(0,50,0),(0,0,50)]])
print('wrist authority')
for o in [glove,D['Wrist • pronation'],D['Raised cuff']]:print(o.name,o.parent.name,o.parent_bone)
