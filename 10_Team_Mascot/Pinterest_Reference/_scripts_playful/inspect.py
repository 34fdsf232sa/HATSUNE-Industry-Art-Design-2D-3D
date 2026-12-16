import sys,re
c=open(sys.argv[1],encoding='utf-8',errors='replace').read()
k=sys.argv[2]
for m in list(re.finditer(k,c))[:3]:
    print(m.start(), c[max(0,m.start()-200):m.start()+400].replace("\n"," "))
    print("=====")
print("pin-ish ids:", set(re.findall(r'/pin/(\d{10,})',c)) and list(set(re.findall(r'/pin/(\d{10,})',c)))[:5])
print("scripts json:", len(re.findall(r'<script[^>]*type="application/json"',c)))
