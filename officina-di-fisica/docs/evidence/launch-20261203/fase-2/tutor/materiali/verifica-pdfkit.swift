// Uso: swiftc verifica-pdfkit.swift -o /tmp/cric-pdfkit && /tmp/cric-pdfkit dispensa.pdf copia-annotata.pdf ricevuta.json
import Foundation
import AppKit
import PDFKit

struct ProbeFailure: Error { let message: String; init(_ text: String) { message = text } }
func require(_ value: Bool, _ why: String) throws { if !value {throw ProbeFailure(why)} }
func run() throws {
    guard CommandLine.arguments.count == 4 else {throw ProbeFailure("Indicare PDF sorgente, copia PDF e ricevuta JSON")}
    let source = URL(fileURLWithPath: CommandLine.arguments[1]); let target = URL(fileURLWithPath: CommandLine.arguments[2]); let receipt = URL(fileURLWithPath: CommandLine.arguments[3]); let clock = ProcessInfo.processInfo
    var timings = [[String:Any]](); var previous = clock.systemUptime
    func mark(_ operation: String) { let t=clock.systemUptime;timings.append(["azione":operation,"ms":((t-previous)*100000).rounded()/100]);previous=t }
    let original = try Data(contentsOf: source)
    guard let document=PDFDocument(data: original),let page=document.page(at:0) else {throw ProbeFailure("PDF illeggibile")}
    let text=page.string ?? ""; let compact=text.filter{!$0.isWhitespace}; try require(document.pageCount==1 && compact.contains("900kg/m³405cm³45cm³") && compact.contains("800kg/m³360cm³90cm³"),"Manca la tabella scientifica o il PDF non è A4 singolo")
    let plainCopy=PDFDocument(data:original)?.dataRepresentation().flatMap{ PDFDocument(data:$0)?.page(at:0)?.string }
    let plainCompact=plainCopy?.filter{!$0.isWhitespace} ?? ""
    let plainTable=plainCompact.contains("900kg/m³405cm³45cm³") && plainCompact.contains("800kg/m³360cm³90cm³")
    let originalAnnotations=page.annotations.count; mark("Richiama la dispensa A4 F2")
    let bounds=page.bounds(for:.mediaBox)
    let publicNote="Consegna sintetica. Esamina la parte sotto il livello dell’acqua."
    let comment=PDFAnnotation(bounds:NSRect(x:bounds.minX+49,y:bounds.minY+71,width:bounds.width-100,height:34),forType:.freeText,withProperties:nil)
    comment.contents=publicNote;comment.font=NSFont.systemFont(ofSize:11);comment.fontColor=NSColor.black;comment.color=NSColor(white:0.93,alpha:1)
    page.addAnnotation(comment)
    let gesture=NSBezierPath();gesture.move(to:NSPoint(x:49,y:108));gesture.line(to:NSPoint(x:79,y:101));gesture.line(to:NSPoint(x:107,y:114))
    let ink=PDFAnnotation(bounds:bounds,forType:.ink,withProperties:nil);ink.add(gesture);ink.color=NSColor.systemPurple;ink.contents="Tratto sintetico a margine";page.addAnnotation(ink);mark("Aggiungi inchiostro e annotazione condivisibile")
    try require(document.write(to:target),"Scrittura PDF fallita");mark("Salva copia PDF locale")
    guard let readback=PDFDocument(url:target),let reopened=readback.page(at:0) else {throw ProbeFailure("Riapertura copia fallita")}
    let annotations=reopened.annotations;try require(annotations.contains(where:{$0.contents==publicNote}) && annotations.contains(where:{$0.type=="Ink" && ($0.paths?.count ?? 0)>0}),"Annotazioni perdute")
    let resultText=(reopened.string ?? "").filter{!$0.isWhitespace}
    let textSurvives=resultText.contains("900kg/m³405cm³45cm³") && resultText.contains("800kg/m³360cm³90cm³")
    try require((try Data(contentsOf:source))==original,"La sorgente è stata modificata");mark("Riapri la copia e misura testo e annotazioni")
    let result:[String:Any]=["sistema":clock.operatingSystemVersionString,"api":"PDFKit e AppKit, invocazione CLI, nessun servizio esterno","pagine":readback.pageCount,"mediaBoxPt":[bounds.width,bounds.height],"annotazioniOriginali":originalAnnotations,"annotazioniRiapertura":annotations.compactMap{$0.type},"notaRiaperta":publicNote,"gestiInchiostro":annotations.filter{$0.type=="Ink"}.map{$0.paths?.count ?? 0},"tabellaSelezionabilePrima":true,"tabellaSelezionabileDopo":textSurvives,"tabellaDopoRiscritturaSenzaAnnotazioni":plainTable,"esito":textSurvives ? "ANNOTAZIONI E TABELLA" : "PERDITA DEL TESTO DELLA TABELLA","estrazioneTesto":"Controllo della sequenza di celle dopo normalizzazione degli spazi. PDFKit inserisce alcuni ritorni a capo tra misura e unità.","azioni":timings,"limiti":"Inchiostro costruito con NSBezierPath. Nessuna misura di latenza di Apple Pencil, vista videolezione, permessi Core o ripristino simulazione da PDF."]
    let data=try JSONSerialization.data(withJSONObject:result,options:[.prettyPrinted,.sortedKeys]);try data.write(to:receipt,options:.atomic);try require(textSurvives,"La tabella non è più estraibile dalla copia PDFKit annotata. Dettagli nella ricevuta.")
}
do {try run()} catch {FileHandle.standardError.write(Data("Errore: \(error)\n".utf8));exit(1)}
