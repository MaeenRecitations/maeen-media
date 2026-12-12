import sys
from PIL import Image, ImageDraw, ImageFilter
def make(bottom, out_m, out_t, col=(15,55,53), al=.60):
    W,H=1080,1920; box=(70,268,1010,bottom)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle(box,24,fill=255); m.save(out_m)
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((box[0],box[1]+10,box[2],box[3]+10),24,fill=64); sh=sh.filter(ImageFilter.GaussianBlur(20))
    t=Image.new('RGBA',(W,H),(0,0,0,0)); t.putalpha(sh)
    tint=Image.new('RGBA',(W,H),col+(0,)); tint.putalpha(m.point(lambda v:int(v*al))); t.alpha_composite(tint); t.save(out_t)
if __name__=='__main__': make(int(sys.argv[1]),sys.argv[2],sys.argv[3])
