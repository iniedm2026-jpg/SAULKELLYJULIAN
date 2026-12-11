from PIL import Image
im = Image.open('plano.png').convert('RGB')
partes = [im.crop((462, y0, 832, y0+64)) for y0 in (38, 458, 738, 1298)]
out = Image.new('RGB', (370*4, 64*4*len(partes)), 'white')
for i,p in enumerate(partes): out.paste(p.resize((370*4, 256), Image.NEAREST), (0, i*256))
out.save('plano_pixeles.png')
im = Image.open('zoom.png').convert('RGB')
im.crop((0,1250,900,1700)).save('zoom_a.png'); im.crop((0,4250,900,4800)).save('zoom_c.png')
