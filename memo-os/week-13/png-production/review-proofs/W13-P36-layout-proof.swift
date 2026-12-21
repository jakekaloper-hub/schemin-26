import AppKit
let dir = CommandLine.arguments[1], W:CGFloat=1080, H:CGFloat=1920
let rep=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:Int(W),pixelsHigh:Int(H),bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.saveGraphicsState(); NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:rep)!
func col(_ h:UInt32)->NSColor{NSColor(calibratedRed:CGFloat((h>>16)&255)/255,green:CGFloat((h>>8)&255)/255,blue:CGFloat(h&255)/255,alpha:1)}
func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat)->NSRect{NSRect(x:x,y:H-y-h,width:w,height:h)}
func fill(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ color:UInt32){col(color).setFill();rect(x,y,w,h).fill()}
func stroke(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ color:UInt32,_ width:CGFloat=2){let p=NSBezierPath(rect:rect(x,y,w,h));col(color).setStroke();p.lineWidth=width;p.stroke()}
func text(_ s:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ size:CGFloat,_ font:String,_ color:UInt32,_ align:NSTextAlignment = .center){let p=NSMutableParagraphStyle();p.alignment=align;p.lineBreakMode = .byWordWrapping;let a:[NSAttributedString.Key:Any]=[.font:NSFont(name:font,size:size) ?? NSFont.systemFont(ofSize:size),.foregroundColor:col(color),.paragraphStyle:p];(s as NSString).draw(in:rect(x,y,w,h),withAttributes:a)}
let gold:UInt32=0xD3AF68, light:UInt32=0xF6E6C6, dark:UInt32=0x130E0B
let bg=NSGradient(starting:col(0x38271A),ending:col(0x100D0A))!;bg.draw(in:rect(0,0,W,H),angle:90)
stroke(24,24,1032,1872,gold,3);stroke(34,34,1012,1852,0x795735,1)
fill(45,45,990,180,0x17120E);text("SCHEMIN’ ’26   •   WEEK 13",60,59,960,54,33,"Georgia-Bold",light)
fill(174,115,732,54,0x72502A);stroke(174,115,732,54,gold,2);text("WEEK 14  •  GAME OF THE WEEK",182,124,716,40,27,"Georgia-Bold",light)
text("The Last Road to the Island",48,192,984,76,58,"Georgia-BoldItalic",light)
text("Red Leopards at Slob on my Dobb",54,273,972,50,32,"Georgia-Italic",gold)
let imgs=[("CHAR-KEVIN-ZEEK.png",56.0,"6–7  |  SEED 7"),("CHAR-JORDAN-HOLLINGSHEAD.png",554.0,"9–4  |  SEED 2")]
for (name,x,record) in imgs {let image=NSImage(contentsOfFile:dir+"/"+name)!;image.draw(in:rect(x,340,470,376),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:false,hints:nil);stroke(x,340,470,376,gold,2);fill(x,720,470,61,0x251C14);stroke(x,720,470,61,gold,2);text(record,x+4,734,462,40,28,"Georgia-Bold",light)}
text("SLOB FOOTHILL CAMP   •   WINGS DIVISION",60,801,960,48,25,"Georgia-Bold",gold)
fill(56,864,968,219,0xD6BA88);stroke(56,864,968,219,gold,3);stroke(65,873,950,201,0x85613D,1)
text("Red won their Week 3 meeting 158.44–141.86. Now seventh-place Red visits Slob, the league’s scoring leader on five straight wins. One is fighting for a place on Playoff Island; the other is fighting for the best seat.",84,895,912,166,33,"Georgia-Italic",dark)
fill(56,1112,968,596,0x21160F);stroke(56,1112,968,596,gold,3)
fill(72,1127,936,63,0x672E25);stroke(72,1127,936,63,gold,2);text("WEEK 14 FIXTURES",75,1140,930,45,36,"Georgia-Bold",light)
text("VISITOR",75,1207,464,42,27,"Georgia-Bold",gold);text("HOME",541,1207,464,42,27,"Georgia-Bold",gold)
let fixtures=[("ObiWan Jacoby","Three Dreaded Snake"),("D0nkey K0ng","Mud Dogs"),("Dr. Duckhook","The Chili Cheesers"),("Red Leopards","Slob on my Dobb"),("His Majesty’s Blood","Seven Deadly Chins"),("The LLC","El Niño")]
for (i,t) in fixtures.enumerated(){let y:CGFloat=1255+CGFloat(i)*70;fill(72,y,936,67,i==3 ? 0x694321 : (i%2==0 ? 0x2D2117 : 0x231A12));stroke(72,y,936,67,i==3 ? gold : 0x5C472B,i==3 ? 3 : 1);text(t.0,80,y+17,450,45,29,"Georgia-Bold",light);text(t.1,550,y+17,448,45,29,"Georgia-Bold",light)}
fill(54,1735,972,2,gold);text("ESPN / FLAIM",60,1760,400,48,27,"Georgia-Italic",light,.left);text("P36",440,1750,200,65,48,"Georgia-Bold",gold);text("WEEK 14 PREVIEW",690,1760,330,48,24,"Georgia-Bold",light,.right)
text("LAYOUT PROOF • Existing approved presentation crops • Not final scene artwork",60,1830,960,40,19,"HelveticaNeue-Medium",gold)
NSGraphicsContext.restoreGraphicsState();let data=rep.representation(using:.png,properties:[:])!;try data.write(to:URL(fileURLWithPath:dir+"/W13-P36-W14-GOTW-LAYOUT-PROOF.png"))
