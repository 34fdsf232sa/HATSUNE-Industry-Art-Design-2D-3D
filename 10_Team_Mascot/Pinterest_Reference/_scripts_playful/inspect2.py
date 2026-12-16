import sys,re
c=open(sys.argv[1],encoding='utf-8',errors='replace').read()
for m in re.finditer(r'<script[^>]*type="application/json"[^>]*>',c):
    e=c.find('</script>',m.end()); print(m.start(),e-m.end(), c[m.end():m.end()+150].replace("\n"," "))
nums=re.findall(r'\b\d{17,19}\b',c); print(len(nums), nums[:5])
for m in list(re.finditer(r'"/pin/|pin/\d|\u002Fpin',c))[:3]: print(c[m.start()-100:m.start()+150])
