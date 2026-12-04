import AppKit
import Foundation
import PDFKit

// swift annota.swift <originale> <copia> <marcatura>
struct Invalid: Error { let reason: String; init(_ text: String) {reason = text} }
func contents(_ doc: PDFDocument) -> String {
    (0..<doc.pageCount).compactMap { doc.page(at: $0)?.string }.joined(separator: " ")
}
func compact(_ value: String) -> String { value.filter { !$0.isWhitespace && $0 != "\u{200b}" } }
func array(_ r: CGRect) -> [Double] { [r.minX, r.minY, r.width, r.height] }
func run() throws {
    guard CommandLine.arguments.count == 4 else {throw Invalid("Indicare originale, copia e marcatura.")}
    let source = URL(fileURLWithPath: CommandLine.arguments[1]), target = URL(fileURLWithPath: CommandLine.arguments[2]), mark = CommandLine.arguments[3]
    guard source != target, let doc = PDFDocument(url: source), doc.pageCount == 1,
          let page = doc.page(at: 0), let note = doc.findString("Appunti", withOptions: []).first else {throw Invalid("Non trovo una pagina e spazio Appunti nel PDF.")}
    let box = page.bounds(for: .mediaBox), heading = note.bounds(for: page)
    let frame = CGRect(x: heading.minX+6, y: heading.minY-25, width: 200, height: 18)
    guard box.contains(frame) else {throw Invalid("Marcatura fuori dalla pagina.")}
    let annotation = PDFAnnotation(bounds: frame, forType: .freeText, withProperties: nil)
    annotation.font = NSFont.systemFont(ofSize: 10); annotation.fontColor = .black
    annotation.color = .clear; annotation.contents = mark
    let inkFrame = frame.offsetBy(dx: 225, dy: 0)
    let ink = PDFAnnotation(bounds: inkFrame, forType: .ink, withProperties: nil)
    let curve = NSBezierPath(); curve.move(to: NSPoint(x: 4, y: 8)); curve.line(to: NSPoint(x: 15, y: 2)); curve.line(to: NSPoint(x: 30, y: 14))
    ink.add(curve); ink.contents = "Segno di revisione"; ink.color = .black
    page.addAnnotation(annotation); page.addAnnotation(ink)
    guard doc.write(to: target), let restored = PDFDocument(url: target), restored.pageCount==1, let actual = restored.page(at: 0) else {throw Invalid("La copia non si riapre.")}
    let text = compact(contents(restored)), quantities = ["450 cm³", "405 cm³", "45 cm³", "Tavola 2D", "Appunti"]
    guard quantities.allSatisfy({text.contains(compact($0))}),
          let str = actual.annotations.first(where: {$0.contents==mark}),
          let line = actual.annotations.first(where: {$0.contents=="Segno di revisione"}),
          str.type == "FreeText", line.type == "Ink" else {throw Invalid("Annotazioni o quantità non rilette.")}
    let report: [String:Any] = ["pagine":restored.pageCount,"testoOriginaleLeggibile":true,"testoDopoAnnotazione":true,"quantita":quantities,"marcatura":mark,
        "annotazioni":[str.type ?? "",line.type ?? ""],"paginaPt":array(box),"notaPt":array(str.bounds),"trattoPt":array(line.bounds)]
    FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject:report,options:[.sortedKeys]));print("")
}
do {try run()} catch {FileHandle.standardError.write(Data("\(error)\n".utf8));exit(1)}
