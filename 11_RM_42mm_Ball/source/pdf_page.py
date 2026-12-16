import sys
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
r = PdfReader(sys.argv[2])
for k in sys.argv[3:]:
    print("=== page", k); print(r.pages[int(k)-1].extract_text())
