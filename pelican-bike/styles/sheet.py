import sys; from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
S = [('cartoon','Cartoon (first video)'),('real','Realistic 3D (second video)'),('anime','Anime'),('clay','Claymation'),('papercut','Paper cut-out'),('watercolor','Watercolour'),
     ('oil','Oil painting'),('pencil','Pencil sketch'),('comic','Comic book'),('pixel','Pixel art'),('lowpoly','Low-poly 3D'),('neon','Neon synthwave'),
     ('flat','Flat minimal'),('film','1930s film'),('woodblock','Woodblock print'),('blueprint','Blueprint')]
F = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
def sheet(items, cols, w, out):
    h = w * 9 // 16; g = w // 32; cap = w // 9; f = ImageFont.truetype(F, w // 17)
    im = Image.new('RGB', (cols * (w + g) + g, -(-len(items) // cols) * (h + cap + g) + g), '#17151d'); d = ImageDraw.Draw(im)
    for k, (n, i) in enumerate(items):
        x, y = g + k % cols * (w + g), g + k // cols * (h + cap + g)
        im.paste(Image.open(f'{D}/{i[0]}.png').convert('RGB').resize((w, h), 3), (x, y)); d.text((x + 4, y + h + cap * .45), f'{n}  {i[1]}', font=f, fill='#f3efe6', anchor='lm')
    im.save(out, quality=90)
L = list(enumerate(S, 1)); sheet(L, 4, 800, 'all_styles.jpg')
for p in range(2): sheet(L[p * 8:p * 8 + 8], 2, 960, f'styles_{p * 8 + 1}-{p * 8 + 8}.jpg')
