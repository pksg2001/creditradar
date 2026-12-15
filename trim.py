import sys
from pypdf import PdfReader, PdfWriter

# Usage: python trim.py input.pdf output.pdf "3-6,52-60,84-96"
src, out, ranges = sys.argv[1], sys.argv[2], sys.argv[3]
reader, writer = PdfReader(src), PdfWriter()
for part in ranges.split(","):
    start, end = (part.split("-") + [part])[:2]
    for p in range(int(start), int(end) + 1):
        writer.add_page(reader.pages[p - 1])
writer.write(out)
print(f"Saved {out}")