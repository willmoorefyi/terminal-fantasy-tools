import sys
from PIL import Image
R='/Users/wlmmoor/personal/ff-game/assets/maps/ai/overworld/'
T=48
def world_crop(x0,y0,x1,y1):
    out=Image.new('RGBA',((x1-x0)*T,(y1-y0)*T))
    for layer in ('below','above'):
        for cy in range(y0//16,(y1-1)//16+1):
            for cx in range(x0//16,(x1-1)//16+1):
                try: ch=Image.open(f'{R}{layer}_{cy}_{cx}.png').convert('RGBA')
                except FileNotFoundError: continue
                out.alpha_composite(ch,(cx*16*T-x0*T, cy*16*T-y0*T)) if False else out.paste(ch,(cx*16*T-x0*T, cy*16*T-y0*T),ch)
    return out
if __name__=='__main__':
    sites={'volcano':(119,149,3,2),'windmill':(148,11,2,3),'cave_mouth':(105,51,2,2),'buried_hull':(142,157,3,2),'windmill_ert':(35,103,2,3),'cave_snow':(135,147,2,2)}
    for n,(x,y,w,h) in sites.items():
        c=world_crop(x-4,y-3,x+w+4,y+h+3); c.resize((c.width*2,c.height*2),Image.NEAREST).save(f'/tmp/lm-pilot/site_{n}.png')
