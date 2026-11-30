import fitz

doc = fitz.open(r'C:\Users\suman\.gemini\antigravity\brain\4e3cb5e9-def8-4ce5-af29-c0466c203084\.user_uploaded\media_1796068240401_39957902.pdf')

for s in [1, 2, 4, 6, 7, 11, 14]:
    page = doc[s - 1]
    print(f'================ SLIDE {s} ================')
    text_page = page.get_text('dict')
    for b in text_page.get('blocks', []):
        if b.get('type') == 0:
            for line in b.get('lines', []):
                for span in line.get('spans', []):
                    c = span.get('color', 0)
                    hex_color = f'#{c:06x}'
                    bbox = [round(x, 1) for x in span.get('bbox', [])]
                    print(f'  bbox={bbox} [{hex_color}] size={span.get("size", 0):.1f} font={span.get("font")}: {repr(span.get("text"))}')
