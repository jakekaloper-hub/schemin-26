import Foundation
import CoreGraphics
import ImageIO
import CryptoKit

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message+"\n").utf8)); exit(2)
}
let args = CommandLine.arguments
guard args.count >= 4, (args.count-2)%2==0, let doc=CGPDFDocument(URL(fileURLWithPath:args[1]) as CFURL),
      doc.numberOfPages == (args.count-2)/2 else { fail("PDF_PAGE_COUNT_OR_DECODE") }
let cs=CGColorSpace(name:CGColorSpace.sRGB)!
func context(_ w:Int,_ h:Int)->CGContext {
    guard let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue) else { fail("CONTEXT") }
    c.setFillColor(CGColor(gray:0,alpha:1));c.fill(CGRect(x:0,y:0,width:w,height:h));return c
}
func compare(_ page:CGPDFPage,_ im:CGImage,_ w:Int,_ h:Int)->(Double,Double) {
    let c=context(w,h), s=context(w,h)
    c.scaleBy(x:CGFloat(w)/540,y:CGFloat(h)/960);c.drawPDFPage(page)
    let k=min(Double(w)/Double(im.width),Double(h)/Double(im.height)), iw=Double(im.width)*k, ih=Double(im.height)*k
    s.interpolationQuality = .default
    s.draw(im,in:CGRect(x:(Double(w)-iw)/2,y:(Double(h)-ih)/2,width:iw,height:ih))
    // Inspect source without contain-fit margins; wholly uniform artwork is not a folio.
    let check=context(108,192); check.draw(im,in:CGRect(x:0,y:0,width:108,height:192))
    let pixels=check.data!.assumingMemoryBound(to:UInt8.self)
    var lo=[255,255,255],hi=[0,0,0]
    for j in stride(from:0,to:108*192*4,by:4) {
        for k in 0..<3 {lo[k]=min(lo[k],Int(pixels[j+k]));hi[k]=max(hi[k],Int(pixels[j+k]))}
    }
    guard (0..<3).contains(where:{hi[$0]-lo[$0]>2}) else {fail("BLANK_SOURCE")}
    func mae(_ c:CGContext,_ s:CGContext,_ w:Int,_ h:Int)->Double {
    let a=c.data!.assumingMemoryBound(to:UInt8.self), b=s.data!.assumingMemoryBound(to:UInt8.self)
    var sum=0
    for j in stride(from:0,to:w*h*4,by:4) { sum+=abs(Int(a[j])-Int(b[j]))+abs(Int(a[j+1])-Int(b[j+1]))+abs(Int(a[j+2])-Int(b[j+2])) }
    return Double(sum)/Double(w*h*3*255)
    }
    let mc=context(390,693), ms=context(390,693)
    mc.interpolationQuality = .high; ms.interpolationQuality = .high
    let rect=CGRect(x:0,y:0,width:390,height:693)
    mc.draw(c.makeImage()!,in:rect);ms.draw(s.makeImage()!,in:rect)
    return (mae(c,s,w,h),mae(mc,ms,390,693))
}
var rows=[[String:Any]]()
for i in 1...doc.numberOfPages {
    guard let page=doc.page(at:i), let src=CGImageSourceCreateWithURL(URL(fileURLWithPath:args[2+(i-1)*2]) as CFURL,nil), let im=CGImageSourceCreateImageAtIndex(src,0,nil) else { fail("DECODE_PAGE_\(i)") }
    var resources:CGPDFDictionaryRef?, xobjects:CGPDFDictionaryRef?, stream:CGPDFStreamRef?
    guard let dict=page.dictionary, CGPDFDictionaryGetDictionary(dict,"Resources",&resources),
          CGPDFDictionaryGetDictionary(resources!,"XObject",&xobjects),
          CGPDFDictionaryGetStream(xobjects!,"Im0",&stream) else { fail("MISSING_IMAGE_RESOURCE_\(i)") }
    var format=CGPDFDataFormat.raw
    guard let bytes=CGPDFStreamCopyData(stream!,&format), format == .jpegEncoded else { fail("IMAGE_STREAM_FORMAT_\(i)") }
    let digest=SHA256.hash(data:bytes as Data).map{String(format:"%02x",$0)}.joined()
    guard digest == args[3+(i-1)*2] else {fail("EXACT_IMAGE_IDENTITY_\(i)")}
    let box=page.getBoxRect(.mediaBox), crop=page.getBoxRect(.cropBox)
    guard box == CGRect(x:0,y:0,width:540,height:960), crop==box, page.rotationAngle==0 else { fail("PDF_GEOMETRY_\(i)") }
    let (full,mobile)=compare(page,im,1080,1920)
    guard full<=0.025 && mobile<=0.025 else { fail("RASTER_MISMATCH_\(i): \(full),\(mobile)") }
    rows.append(["full_mae":full,"mobile_mae":mobile,"embedded_jpeg_sha256":digest])
}
let bytes=try JSONSerialization.data(withJSONObject:rows,options:[.sortedKeys])
FileHandle.standardOutput.write(bytes)
