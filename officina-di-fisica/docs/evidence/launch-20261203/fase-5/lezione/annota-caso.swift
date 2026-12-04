// swift annota-caso.swift originale.pdf annotato.pdf ricevuta.json
import Foundation
import PDFKit
import AppKit

struct Failure: Error {
    let message: String
    init(_ message: String) { self.message = message }
}

func extractedText(_ document: PDFDocument) -> String {
    (0..<document.pageCount).compactMap { document.page(at: $0)?.string }.joined(separator: " ")
}

func findValues(_ values: [String], in text: String) -> [String: Bool] {
    func compact(_ value: String) -> String {
        value.filter { !$0.isWhitespace && $0 != "\u{200b}" }
    }
    let normalized = compact(text)
    return Dictionary(uniqueKeysWithValues: values.map { ($0, normalized.contains(compact($0))) })
}

func boundsError(_ expected: CGRect, _ actual: CGRect?) -> Double {
    guard let rect = actual else { return Double.greatestFiniteMagnitude }
    return [abs(expected.minX - rect.minX), abs(expected.minY - rect.minY),
            abs(expected.width - rect.width), abs(expected.height - rect.height)].max()!
}

func run() throws {
    let args = CommandLine.arguments
    guard args.count == 4 else { throw Failure("Indicare originale, copia e ricevuta.") }
    let source = URL(fileURLWithPath: args[1]), target = URL(fileURLWithPath: args[2])
    let original = try Data(contentsOf: source)
    guard let pdf = PDFDocument(data: original), let page = pdf.page(at: 0) else {
        throw Failure("PDF illeggibile.")
    }
    let box = page.bounds(for: .mediaBox), originalText = extractedText(pdf)
    let originalMarkups = (0..<pdf.pageCount).flatMap { pdf.page(at: $0)?.annotations.compactMap { $0.type } ?? [] }
    let example = source.lastPathComponent.hasPrefix("E007")
    let newCase = source.lastPathComponent.hasPrefix("Caso-900")
    let density = newCase ? "900 kg/m³" : "800 kg/m³"
    let volumes = example ? ["360", "90"] : (newCase ? ["405 cm³", "45 cm³"] : ["360 cm³", "90 cm³"])
    let values = ["450 cm³", density, "1000 kg/m³"] + volumes
    let noteAnchor = pdf.findString("Appunti", withOptions: []).first
    let notePage = noteAnchor?.pages.first ?? page
    let label = noteAnchor?.bounds(for: notePage)
    let frame = CGRect(x: (label?.minX ?? 45) + 10, y: (label?.minY ?? 100) - 36, width: 240, height: 23)
    let free = PDFAnnotation(bounds: frame, forType: .freeText, withProperties: nil)
    free.contents = "Confronto il volume emerso."
    free.font = NSFont.systemFont(ofSize: 10)
    free.fontColor = .black
    free.color = .clear
    let line = PDFAnnotation(bounds: frame.offsetBy(dx: 250, dy: 0), forType: .ink, withProperties: nil)
    let stroke = NSBezierPath()
    stroke.move(to: NSPoint(x: 3, y: 9))
    stroke.line(to: NSPoint(x: 13, y: 4))
    stroke.line(to: NSPoint(x: 28, y: 16))
    line.add(stroke)
    line.contents = "Controllo del tutor"
    line.color = .black
    notePage.addAnnotation(free)
    notePage.addAnnotation(line)
    guard pdf.write(to: target), let after = PDFDocument(url: target) else {
        throw Failure("Copia non riaperta.")
    }
    let annotations = (0..<after.pageCount).flatMap { after.page(at: $0)?.annotations ?? [] }
    let freeFound = annotations.first { $0.contents == free.contents }
    let inkFound = annotations.first { $0.contents == line.contents }
    let error = max(boundsError(free.bounds, freeFound?.bounds), boundsError(line.bounds, inkFound?.bounds))
    let restored = findValues(values, in: extractedText(after)), before = findValues(values, in: originalText)
    let selection = after.findString(density, withOptions: []).first?.string
    let inkCount = inkFound?.paths?.count ?? 0
    let sameSource = try Data(contentsOf: source) == original
    let facts: [String: Any] = [
        "sistema": ProcessInfo.processInfo.operatingSystemVersionString,
        "originaleImmutato": sameSource, "pagine": pdf.pageCount, "mediaBoxPt": [box.width, box.height],
        "areaAppuntiTrovata": label != nil, "valoriSelezionabiliPrima": before, "valoriSelezionabiliDopo": restored,
        "selezioneTestualeConUnita": selection ?? "", "annotazioniRilette": annotations.compactMap { $0.type },
        "posizioniConservate": error < 0.02, "scartoMassimoCoordinatePt": error, "trattiRiletti": inkCount,
        "coordinateNota": [free.bounds.minX, free.bounds.minY, free.bounds.width, free.bounds.height],
        "coordinateTratto": [line.bounds.minX, line.bounds.minY, line.bounds.width, line.bounds.height],
        "testoNota": free.contents!, "testoTratto": line.contents!,
        "annotazioniOriginali": originalMarkups,
        "PDFKit": Bundle(for: PDFDocument.self).object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? "sistema",
        "limite": "Tratto e nota sintetici, PDFKit e AppKit macOS. Nessuna osservazione con penna fisica.",
    ]
    try JSONSerialization.data(withJSONObject: facts, options: [.prettyPrinted, .sortedKeys]).write(
        to: URL(fileURLWithPath: args[3]))
    if !(sameSource && before.values.allSatisfy { $0 } && restored.values.allSatisfy { $0 }
         && error < 0.02 && inkCount == 1) {
        throw Failure("Una quantità, un’annotazione o la posizione è cambiata. Leggere la ricevuta.")
    }
}

do { try run() }
catch { FileHandle.standardError.write(Data("\(error)\n".utf8)); exit(1) }
