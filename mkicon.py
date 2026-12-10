from PIL import Image, ImageDraw
def icon(size, maskable=False):
    S=size
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    d=ImageDraw.Draw(im)
    # 배경 (maskable이면 꽉 채움, 일반은 둥근 사각형)
    if maskable:
        d.rectangle([0,0,S,S],fill=(15,61,62,255))
    else:
        r=int(S*0.22)
        d.rounded_rectangle([0,0,S-1,S-1],radius=r,fill=(15,61,62,255))
    # 안전영역 80%
    pad=S*0.14 if maskable else S*0.10
    x0,y0,x1,y1=pad,pad,S-pad,S-pad
    W=x1-x0; H=y1-y0
    # 화면(영상) 사각형
    sx0=x0+W*0.02; sx1=x1-W*0.02
    sy0=y0+H*0.05; sy1=y0+H*0.60
    d.rounded_rectangle([sx0,sy0,sx1,sy1],radius=int(S*0.06),fill=(255,255,255,255))
    # 재생 삼각형
    cx=(sx0+sx1)/2; cy=(sy0+sy1)/2
    t=S*0.085
    d.polygon([(cx-t*0.75,cy-t),(cx-t*0.75,cy+t),(cx+t*1.05,cy)],fill=(229,118,58,255))
    # 아래 글줄(교재)
    lw=(sx1-sx0)
    for i,(frac,wd) in enumerate([(0.74,1.0),(0.855,0.72)]):
        yy=y0+H*frac
        d.rounded_rectangle([sx0,yy,sx0+lw*wd,yy+S*0.035],radius=int(S*0.018),fill=(255,255,255,235))
    return im

for s in (192,512,180):
    icon(s).save(f'icon-{s}.png')
icon(512, maskable=True).save('icon-maskable-512.png')
print('ok')
