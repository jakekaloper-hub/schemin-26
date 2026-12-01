"""Week 12 exact-lettering raster rehearsal (not a final-art renderer).

Uses the current preparation packets and neutral placeholders to test the
most important three page families before shell selection. No provider calls,
no asset uploads, no approvals, no generation of final artwork.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageChops
from compile_png_preflight import compile_packets

ROOT = Path(__file__).resolve().parents[2]
CLOSURE = Path("memo-os/week-12/production-evidence/resume-2026-12-01/editorial-closure")
PACKETS = CLOSURE / "png-preflight-packets.json"
NATIVE = (1080, 1920)
PHONE = (390, 693)
PAGES = ("W12-P01", "W12-P11", "W12-P33")
MIN_DATA = 34
MARGIN = 34
GAP = 19
INK = (28, 32, 36)
BG = (250, 249, 246)
HERO = (221, 222, 224)

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def need(value, reason):
    if not value:
        raise ValueError(reason)

def score_lines(copy):
    result = []
    if "score_panel" in copy:
        x = copy["score_panel"]
        result.append("WEEK 12 FINAL")
        result.append(f"{x['away']} {x['away_points']} — {x['home']} {x['home_points']}")
    if "historical_score_panel" in copy:
        x = copy["historical_score_panel"]
        if x.get("caption"):
            result.append(f"Fictional caption: {x['caption']}")
        result.append(f"Genuine Week {x['week']} scorecard")
        result.append(" — ".join(f"{k} {v}" for k,v in x.items()
                                 if k not in ("week","caption","caption_is_fictional")))
    return result

def exact_groups(packet):
    c = packet["exact_reader_copy"]
    if packet["page_id"] == "W12-P33":
        return {
            "heading": [c["title"], c["editorial_lead"], c["settled_summary"], c["weekly_quote"]],
            "left": [s for g in c["weekly_groups"] for s in [g["heading"], *g["lines"]]],
            "right": ["Overall standings", *c["season_standings"], "House ledger", *c["house_ledger"]],
            "footer": [c["futures_heading"], *c["futures_lines"]]
        }
    return {"heading": ["SCHEMIN’ ’26 · WEEK 12", c["headline"], c["deck"]],
            "body": [c["body"], *score_lines(c)]}

class Canvas:
    def __init__(self, regular, bold):
        self.im = Image.new("RGB", NATIVE, BG)
        self.draw = ImageDraw.Draw(self.im)
        self.fonts = {("regular",size):ImageFont.truetype(str(regular),size) for size in (34,38,40,42,44)}
        self.fonts.update({("bold",size):ImageFont.truetype(str(bold),size) for size in (34,40,52,58,64)})
        self.log = []
        self.rects = []

    def wrap(self, text, font, width):
        need(isinstance(text,str) and text.strip(), "empty exact text")
        words = text.split(" ")
        lines, line = [], ""
        for word in words:
            test = (line+" "+word) if line else word
            if self.draw.textlength(test,font=font)>width:
                need(line, "single token exceeds text zone")
                lines.append(line);line=word
                need(self.draw.textlength(line,font=font)<=width,"token exceeds text zone")
            else:
                line=test
        if line:
            lines.append(line)
        need(" ".join(lines)==text,"exact copy altered during wrapping")
        return lines

    def record(self, box, name):
        l,t,r,b=box
        need(0<=l<r<=NATIVE[0] and 0<=t<b<=NATIVE[1], f"{name} outside native canvas")
        for prev in self.rects:
            x,y,z,w=prev["box"]
            need(not (l<z and r>x and t<w and b>y), f"{name} overlaps {prev['name']}")
        self.rects.append({"name":name,"box":list(box)})

    def text(self,text,x,y,width,weight="regular",size=34,gap=0):
        need(size>=MIN_DATA,"font below phone-scale data floor")
        font=self.fonts[weight,size]
        lines=self.wrap(text,font,width)
        ascent,descent=font.getmetrics()
        leading=35 if size==34 else ascent+descent
        top=y
        for line in lines:
            bbox=self.draw.textbbox((x,y),line,font=font,anchor="lt")
            need(bbox[0]>=x and bbox[2]<=x+width,"horizontal glyph overflow")
            need(bbox[3]<=y+leading,"glyph exceeds line height")
            self.draw.text((x,y),line,font=font,fill=INK,anchor="lt")
            y+=leading
        self.record((x,top,x+width,y),"lettering")
        self.log.append({"text":text,"font_px":size,"lines":lines,"box":[x,top,x+width,y]})
        return y+gap

    def hero(self,x,y,width,height):
        self.record((x,y,x+width,y+height),"neutral art reserve")
        self.draw.rectangle((x,y,x+width-1,y+height-1),fill=HERO)
        return y+height+14

def render(packet, regular, bold):
    page=packet["page_id"]
    need(page in PAGES,"unsupported rehearsal page")
    need(packet["stage"]=="PREPARED_NOT_AUTHORIZED" and not packet["provider_submission_allowed"]
         and not packet["render_authorized"],"unexpected approval state")
    groups=exact_groups(packet)
    c=Canvas(regular,bold)
    x=MARGIN; y=MARGIN; width=NATIVE[0]-2*x
    if page=="W12-P33":
        header=groups["heading"]
        y=c.text(header[0],x,y,width,"bold",52,4)
        y=c.hero(x,y,width,360)
        for t in header[1:]:
            y=c.text(t,x,y,width,size=34,gap=3)
        left=int((width-GAP)*0.64);right=width-GAP-left
        ly=ry=y+5
        headings={g["heading"] for g in packet["exact_reader_copy"]["weekly_groups"]}
        for t in groups["left"]:
            ly=c.text(t,x,ly,left,"bold" if t in headings else "regular",34,1)
        for t in groups["right"]:
            ry=c.text(t,x+left+GAP,ry,right,"bold" if t in ("Overall standings","House ledger") else "regular",34,1)
        y=max(ly,ry)+7
        for n,t in enumerate(groups["footer"]):
            y=c.text(t,x,y,width,"bold" if n==0 else "regular",34,2)
    else:
        for idx,t in enumerate(groups["heading"]):
            y=c.text(t,x,y,width,"bold" if idx==1 else "regular",58 if idx==1 else 38,8)
        y=c.hero(x,y,width,760 if page=="W12-P01" else 740)
        for idx,t in enumerate(groups["body"]):
            y=c.text(t,x,y,width,"regular" if idx==0 else "bold",42 if idx==0 else 40,12)
    need(y<=NATIVE[1]-MARGIN,"content exceeds vertical safe zone")
    actual=[r["text"] for r in c.log]
    expected=[s for g in groups.values() for s in g]
    need(actual==expected,"missing, duplicated or reordered exact text")
    return c.im,{"page_id":page,"source_page_sha256":packet["page_source_sha256"],
                 "exact_copy_sha256":sha256(json.dumps(packet["exact_reader_copy"],sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),
                 "text_block_count":len(actual),"text_blocks":c.log,"reserved_art":[r for r in c.rects if r["name"]=="neutral art reserve"],
                 "lowest_content_y":y,"min_font_px":min(r["font_px"] for r in c.log),
                 "native_dimensions":list(NATIVE),"phone_dimensions":list(PHONE)}

def rehearse(root, regular, bold, scratch):
    root=Path(root);scratch=Path(scratch);scratch.mkdir(parents=True,exist_ok=True)
    data=json.loads((root/PACKETS).read_text())
    need(data == compile_packets(root),"preparation packets are stale or unreviewed")
    need(data["native_render_authorized"]==0,"rehearsal is not a native authorization mechanism")
    by_id={p["page_id"]:p for p in data["packets"]}
    receipts=[]
    for page in PAGES:
        im,r=render(by_id[page],regular,bold)
        native=scratch/(page+"-neutral-rehearsal.png")
        phone=scratch/(page+"-neutral-rehearsal-390.png")
        im.save(native);im.resize(PHONE,Image.Resampling.BICUBIC).save(phone)
        with Image.open(native) as a, Image.open(phone) as b:
            need(a.format==b.format=="PNG" and a.size==NATIVE and b.size==PHONE,"wrong decoded PNG geometry")
            need(not ImageChops.difference(a.convert("RGB").resize(PHONE,Image.Resampling.BICUBIC),b.convert("RGB")).getbbox(),"phone derivative mismatch")
        r.update(native_sha256=digest(native),phone_sha256=digest(phone),synthetic_placeholder=True,final_art=False)
        receipts.append(r)
    return {"status":"REHEARSAL_ONLY__NO_FINAL_ART_APPROVAL","packet_sha256":digest(root/PACKETS),
            "fonts":{"regular_sha256":digest(regular),"bold_sha256":digest(bold)},
            "pages":receipts,"native_render_authorized":0}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--regular",type=Path,required=True);ap.add_argument("--bold",type=Path,required=True)
    ap.add_argument("--root",type=Path,default=ROOT)
    ap.add_argument("--receipt",type=Path)
    args=ap.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="schemin-w12-lettering-rehearsal-") as tmp:
            receipt=rehearse(args.root,args.regular,args.bold,tmp)
        if args.receipt:
            args.receipt.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        print(json.dumps({"state":receipt["status"],"pages":[{k:r[k] for k in ("page_id","text_block_count","lowest_content_y","min_font_px")} for r in receipt["pages"]]},indent=2))
    except (ValueError,OSError,KeyError) as exc:
        ap.exit(2,f"HOLD: {exc}\n")
