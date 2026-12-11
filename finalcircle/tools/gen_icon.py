# アプリアイコン：霞んだ空と丘のシルエットに、白い安全地帯の円と照準
import cairocffi as cairo, math, os
D=os.path.join(os.path.dirname(__file__),'..','icons')
def icon(n,path,mask=False):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n);c=cairo.Context(s);c.scale(n/512,n/512)
    g=cairo.LinearGradient(0,0,0,512);g.add_color_stop_rgb(0,.33,.42,.52);g.add_color_stop_rgb(.62,.70,.74,.76);g.add_color_stop_rgb(.63,.24,.29,.17);g.add_color_stop_rgb(1,.13,.16,.10)
    c.rectangle(0,0,512,512);c.set_source(g);c.fill()
    # 丘
    c.move_to(0,330);c.curve_to(120,270,220,300,300,315);c.curve_to(380,330,440,290,512,300);c.line_to(512,512);c.line_to(0,512);c.close_path()
    c.set_source_rgb(.19,.23,.14);c.fill()
    # 青いブルーゾーンの帯と白い円
    k=.78 if mask else 1
    c.translate(256,256);c.scale(k,k)
    c.set_line_width(14);c.set_source_rgba(.25,.5,1,.85);c.arc(0,0,190,0,2*math.pi);c.stroke()
    c.set_line_width(9);c.set_source_rgb(1,1,1);c.arc(0,0,120,0,2*math.pi);c.stroke()
    c.set_line_width(10);c.set_line_cap(cairo.LINE_CAP_ROUND)
    for a in range(4):
        c.save();c.rotate(a*math.pi/2);c.move_to(0,-150);c.line_to(0,-62);c.stroke();c.restore()
    c.set_source_rgb(.95,.69,.23);c.arc(0,0,13,0,2*math.pi);c.fill()
    s.write_to_png(path)
icon(512,f'{D}/icon-512.png');icon(192,f'{D}/icon-192.png');icon(180,f'{D}/apple-touch-icon.png');icon(512,f'{D}/icon-maskable-512.png',True)
print('icons ok')
