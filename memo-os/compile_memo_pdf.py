#!/usr/bin/env python3
"""Replay the proven W12 macOS export, without granting release authority."""
import argparse, hashlib, json, os, re, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
from native_png_contract import validate_png
from reader_handoff import applies, reader_pages, selection


# The release command and pre-assembly checks share the same validators.
sys.path.insert(0, str(Path(__file__).resolve().parent / "tests"))
from validate_character_provenance import validate_selected_page
from validate_evidence import validate_playoff_tables


def check_page_reviews(page, root):
    errors = validate_selected_page(page, root)
    require(not errors, " / ".join(errors))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def replay_dimensions(path):
    data = path.read_bytes()
    require(data[:8] == b"\x89PNG\r\n\x1a\n", "NOT_PNG")
    offset, dims, idat, ended = 8, None, False, False
    while offset + 12 <= len(data):
        size = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset+4:offset+8]
        end = offset + size + 12
        require(end <= len(data), "TRUNCATED_PNG")
        chunk = data[offset+8:end-4]
        require(zlib.crc32(kind+chunk) & 0xffffffff == struct.unpack_from(">I", data, end-4)[0], "PNG_CRC_MISMATCH")
        if kind == b"IHDR":
            require(offset == 8 and size == 13 and dims is None, "INVALID_IHDR")
            dims = struct.unpack_from(">II", chunk)
        elif kind == b"IDAT":
            idat = True
        elif kind == b"IEND":
            require(size == 0 and end == len(data), "INVALID_IEND")
            ended = True
            break
        offset = end
    require(dims and idat and ended, "INCOMPLETE_PNG")
    require(min(dims) > 0 and abs(dims[1] - dims[0]*16/9) / (dims[0]*16/9) <= 0.003, "WRONG_REPLAY_RATIO")
    return dims

def page_lock_evidence(root, entry, week, folio, h, role=None):
    # Pre-assembly evidence, not a replacement for authenticated release review.
    ref=entry.get("page_lock_receipt")
    require(isinstance(ref,dict),"PAGE_LOCK_RECEIPT_REQUIRED")
    name=ref.get("path")
    require(isinstance(name,str) and name and not Path(name).is_absolute(),"UNSAFE_PAGE_LOCK_RECEIPT")
    path=(root/name).resolve()
    require(path.is_relative_to(root) and path.is_file(),"PAGE_LOCK_RECEIPT_MISSING")
    raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==ref.get("sha256"),"PAGE_LOCK_RECEIPT_HASH_MISMATCH")
    lock=json.loads(raw)
    require(isinstance(lock,dict) and lock.get("page_state")=="LOCKED" and lock.get("week")==week
            and lock.get("folio")==folio and lock.get("page_sha256")==h,"PAGE_LOCK_RECEIPT_SCOPE_MISMATCH")
    if role is not None:
        require(lock.get("role") == role, "PAGE_LOCK_ROLE_MISMATCH")
    reviews=lock.get("review_receipts")
    require(isinstance(reviews,list),"PAGE_LOCK_REVIEWS_REQUIRED")
    scopes=set()
    for review in reviews:
        require(isinstance(review,dict),"INVALID_PAGE_LOCK_REVIEW")
        scope=review.get("scope")
        require(scope in {"visual","mobile"} and scope not in scopes,"PAGE_LOCK_REVIEW_SCOPE")
        require(review.get("decision")=="PASS" and review.get("page_sha256")==h
                and all(isinstance(review.get(k),str) and review[k].strip() for k in ("reviewer_id","reviewed_at","evidence_path")),"PAGE_LOCK_REVIEW_UNBOUND")
        relative=Path(review["evidence_path"])
        evidence=(root/relative).resolve()
        require(not relative.is_absolute() and evidence.is_relative_to(root) and evidence.is_file()
                and sha(evidence)==review.get("evidence_sha256"),"PAGE_LOCK_REVIEW_EVIDENCE_MISMATCH")
        if role is not None and "review_receipts" in entry:
            recorded = [r for r in entry["review_receipts"] if isinstance(r, dict) and r.get("scope") == scope]
            require(len(recorded) == 1 and
                    {k: v for k, v in recorded[0].items() if k != "pdf_sha256"} ==
                    {k: v for k, v in review.items() if k != "pdf_sha256"}, "PAGE_LOCK_REVIEW_CHANGED")
        scopes.add(scope)
    require(scopes=={"visual","mobile"},"PAGE_LOCK_REVIEWS_INCOMPLETE")
    return ref["sha256"]

def load_reader_inputs(root, manifest, week, count):
    require(manifest.get("expected_pages") == count, "WRONG_PAGE_COUNT")
    root = root.resolve()
    files, hashes = [], set()
    pages = reader_pages(manifest)
    errors = validate_playoff_tables(manifest, root)
    require(not errors, " / ".join(errors))
    for page in pages:
        name = page.get("asset_path")
        require(isinstance(name, str) and name and not Path(name).is_absolute(), "MISSING_OR_UNSAFE_SOURCE")
        path = (root / name).resolve()
        require(path.is_relative_to(root) and path.is_file(), "MISSING_OR_UNSAFE_SOURCE")
        metadata = validate_png(path)
        digest = sha(path)
        require(digest == page.get("asset_sha256"), "SOURCE_HASH_MISMATCH")
        require(digest not in hashes, "DUPLICATE_SOURCE_HASH")
        hashes.add(digest)
        folio = f"P{page['slot']:02d}"
        page_lock_evidence(root, page, week, folio, digest, page.get("role"))
        check_page_reviews(page, root)
        files.append((path, digest, (metadata["width"], metadata["height"])))
    return files


def load_inputs(root, manifest, week, count, replay=False):
    require(type(week) is int and 1 <= week <= 18 and type(count) is int and 1 <= count <= 99, "INVALID_ISSUE")
    require(type(manifest.get("week")) is int and manifest["week"] == week, "WRONG_WEEK")
    if not replay and applies(week, manifest.get("season", 2026)):
        return load_reader_inputs(root, manifest, week, count)
    entries = manifest.get("selected")
    require(isinstance(entries, list) and len(entries) == count, "WRONG_PAGE_COUNT")
    require(not manifest.get("missing"), "MANIFEST_MISSING_PAGES")
    files, hashes = [], set()
    root = root.resolve()
    for i, entry in enumerate(entries, 1):
        folio = f"P{i:02d}"
        require(entry.get("folio") == folio, "FOLIO_ORDER_OR_DUPLICATE")
        name = entry.get("filename", "")
        require(isinstance(name,str) and re.fullmatch(rf"W{week:02d}-{folio}-[A-Za-z0-9 _.-]+\.png",name), "INVALID_FILENAME_OR_FOLIO")
        path = root/name
        require(path.is_file() and not path.is_symlink() and path.resolve().parent == root, "MISSING_OR_UNSAFE_SOURCE")
        require(entry.get("status") == "approved" or (replay and entry.get("status") == "selected_candidate"), "UNAPPROVED_PAGE")
        h = sha(path)
        require(h == entry.get("sha256"), "SOURCE_HASH_MISMATCH")
        require(h not in hashes, "DUPLICATE_SOURCE_HASH")
        hashes.add(h)
        if not replay: page_lock_evidence(root,entry,week,folio,h)
        if replay:
            dims = replay_dimensions(path)
        else:
            meta = validate_png(path)
            dims = (meta["width"], meta["height"])
        require(list(dims) == entry.get("dimensions"), "DIMENSION_RECEIPT_MISMATCH")
        require(path.stat().st_size == entry.get("bytes"), "SOURCE_SIZE_MISMATCH")
        files.append((path, h, dims))
    actual = {x.name for x in root.iterdir() if x.is_file() and x.suffix.lower()==".png"}
    require(actual == {x[0].name for x in files}, "UNREGISTERED_TOP_LEVEL_PNG")
    return files

def encode_jpeg(f, jpg, quality):
    subprocess.run(["sips","-s","format","jpeg","-s","formatOptions",str(quality),str(f),"--out",str(jpg)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60)
    j=jpg.read_bytes()
    require(j[:2]==b"\xff\xd8" and j[-2:]==b"\xff\xd9","INVALID_JPEG")
    return j

def build(files, path, quality, scratch):
    offsets=[0]
    with path.open("wb") as w:
        def obj(n,body):
            require(n==len(offsets),"PDF_OBJECT_ORDER")
            offsets.append(w.tell());w.write(f"{n} 0 obj\n".encode()+body+b"\nendobj\n")
        def stream(dictionary,data):
            return f"<< {dictionary} /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream"
        w.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        obj(1,b"<< /Type /Catalog /Pages 2 0 R /PageLayout /SinglePage >>")
        kids=" ".join(f"{3+i*3} 0 R" for i in range(len(files)))
        obj(2,f"<< /Type /Pages /Count {len(files)} /Kids [{kids}] >>".encode())
        for i,(f,_,(x,y)) in enumerate(files):
            jpg=scratch/f"{i:02}.jpg"
            j=encode_jpeg(f,jpg,quality)
            n=3+i*3
            scale=min(540/x,960/y);iw=x*scale;ih=y*scale;dx=(540-iw)/2;dy=(960-ih)/2
            obj(n,f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 540 960] /Resources << /XObject << /Im0 {n+2} 0 R >> >> /Contents {n+1} 0 R >>".encode())
            cmd=f"0 0 0 rg 0 0 540 960 re f\nq {iw:.6f} 0 0 {ih:.6f} {dx:.6f} {dy:.6f} cm /Im0 Do Q\n".encode()
            obj(n+1,stream("",cmd))
            obj(n+2,stream(f"/Type /XObject /Subtype /Image /Width {x} /Height {y} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode",j))
        start=w.tell()
        w.write(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
        w.write(b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets[1:]))
        w.write(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())

def verify(pdf, files, scratch, quality=97):
    exe=scratch/"verify"
    subprocess.run(["swiftc","-O",str(Path(__file__).with_name("verify_memo_pdf.swift")),"-o",str(exe)],check=True,capture_output=True)
    # Independently encode each expected source in manifest order, not the builder order.
    expected=[]
    for i,(f,_,_) in enumerate(files):
        j=encode_jpeg(f,scratch/f"expected-{i:02}.jpg",quality)
        expected.extend([str(f),hashlib.sha256(j).hexdigest()])
    output=subprocess.run([str(exe),str(pdf),*expected],check=True,capture_output=True,text=True,timeout=180)
    rows=json.loads(output.stdout)
    require(len(rows)==len(files), "VERIFICATION_COUNT")
    return rows

def compile_issue(root, manifest_path, output, week, count, replay=False, limit=95_000_000):
    require(0 < limit <= 95_000_000, "INVALID_BYTE_LIMIT")
    require(not output.exists() and not output.is_symlink(),"OUTPUT_EXISTS")
    receipt=output.with_suffix(".receipt.json")
    require(not receipt.exists() and not receipt.is_symlink(),"RECEIPT_EXISTS")
    manifest_digest=sha(manifest_path)
    manifest = json.loads(manifest_path.read_text())
    if applies(week, manifest.get("season", 2026)) and not replay:
        require(root.resolve() == manifest_path.resolve().parent, "USE_RELEASE_CANDIDATE_ROOT")
    files=load_inputs(root,manifest,week,count,replay)
    with tempfile.TemporaryDirectory(prefix=".memo-export-",dir=output.parent) as d:
        scratch=Path(d);candidate=scratch/"compiled.pdf"
        attempts=[]
        for quality in (97,94,90,85):
            build(files,candidate,quality,scratch)
            size=candidate.stat().st_size
            attempts.append({"quality":quality,"bytes":size})
            if size < limit: break
        else: raise ValueError("DELIVERY_SIZE_LIMIT")
        rows=verify(candidate,files,scratch,quality)
        require(sha(manifest_path)==manifest_digest and all(sha(f)==h for f,h,_ in files),"SOURCE_CHANGED_DURING_EXPORT")
        # Recheck all approval evidence and selected source identities immediately before commit.
        load_inputs(root,json.loads(manifest_path.read_text()),week,count,replay)
        record={"week":week,"mode":"historical_replay" if replay else "candidate_export",
                "release_authority":"HOLD_REQUIRES_EXISTING_RELEASE_GATE",
                "historical_aspect_tolerance":0.003 if replay else 0,
                "manifest_sha256":manifest_digest,"approval_evidence":"HISTORICAL_UNCERTIFIED" if replay else "STRUCTURALLY_BOUND_NOT_AUTHENTICATED","pdf_sha256":sha(candidate),"pdf_bytes":size,
                "quality_attempts":attempts,"page_count":count,"pages":[{"folio":f"P{i:02d}","source":f.name,"sha256":h,"dimensions":list(dim),**row} for i,((f,h,dim),row) in enumerate(zip(files,rows),1)]}
        if applies(week, manifest.get("season", 2026)) and not replay:
            record["season"] = manifest.get("season", 2026)
            record["issue_id"] = manifest.get("issue_id")
            record["reader_selection"] = selection(manifest)
        temp_receipt=scratch/"receipt.json"
        temp_receipt.write_text(json.dumps(record,indent=2)+"\n")
        # Receipt first: interruption can leave an orphan receipt, never an unreceipted
        # PDF. Existing receipts/outputs are not overwritten. An orphan is a HOLD;
        # retry using a fresh output name, preserving previous evidence.
        for f in (candidate,temp_receipt):
            with f.open("rb") as stream: os.fsync(stream.fileno())
        os.link(temp_receipt,receipt)
        try: os.link(candidate,output)
        except Exception:
            receipt.unlink()
            raise
    return record

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("root","manifest","output"): parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--week",type=int,required=True)
    parser.add_argument("--expected-pages",type=int,required=True)
    parser.add_argument("--historical-replay",action="store_true")
    parser.add_argument("--max-bytes",type=int,default=95_000_000)
    args=parser.parse_args()
    try:
        r=compile_issue(args.root,args.manifest,args.output,args.week,args.expected_pages,args.historical_replay,args.max_bytes)
        print(json.dumps({k:v for k,v in r.items() if k!="pages"},indent=2))
    except (ValueError,OSError,subprocess.CalledProcessError) as e:
        parser.exit(2,f"BLOCKED: {e}; {getattr(e,'stderr','') or ''}\n")
