import sys
from PIL import Image
src, dst, size = sys.argv[1], sys.argv[2], int(sys.argv[3])
# مسودة لوحة «ليل الصعيد»: ظلال نيلية، وطين وخشب، وذهب، ولازورد، ونار
PAL = ["0b0a12","1a1626","2b2340","3d3357","22324f","2f4f7a","4a78a8",
       "2a1a12","45291a","6b3f22","8f5a2e","b8803f","d9a95b","f0d08a",
       "5e3a0a","9a6312","d18f1c","f2bd3a","fff0a8",
       "3a2f28","5c4c3e","85715c","b09a7c","e8dcc0"]
PAL = [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in PAL]
def near(c):
    r,g,b = c
    return min(PAL, key=lambda p: 2*(p[0]-r)**2 + 4*(p[1]-g)**2 + 3*(p[2]-b)**2)
im = Image.open(src).convert("RGBA").resize((size,size), Image.BOX)
px = im.load(); W,H = im.size
mask = [[px[x,y][3] > 110 for x in range(W)] for y in range(H)]
out = Image.new("RGBA",(W,H),(0,0,0,0)); o = out.load()
for y in range(H):
    for x in range(W):
        if mask[y][x]: o[x,y] = (*near(px[x,y][:3]),255)
OUT = PAL[0]  # حد خارجي داكن
for y in range(H):
    for x in range(W):
        if not mask[y][x] and any(0<=x+dx<W and 0<=y+dy<H and mask[y+dy][x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
            o[x,y] = (*OUT,255)
out.save(dst)
out.resize((W*6,H*6), Image.NEAREST).save(dst.replace(".png","_x6.png"))
