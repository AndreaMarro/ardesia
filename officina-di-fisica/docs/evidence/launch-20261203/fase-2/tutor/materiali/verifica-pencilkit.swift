// Eseguire su macOS con il framework PencilKit presente. La fixture genera tre punti, senza periferiche.
import AppKit
import Foundation
import PencilKit

guard CommandLine.arguments.count==2 else {exit(2)}
let knots = [(4.0,12.0),(18.0,24.0),(36.0,10.0)].enumerated().map { index, point in
    PKStrokePoint(location:CGPoint(x:point.0,y:point.1),timeOffset:Double(index)*0.03,size:CGSize(width:2,height:2),opacity:1,force:1,azimuth:0,altitude:.pi/2)
}
let strokePath=PKStrokePath(controlPoints:knots,creationDate:Date(timeIntervalSince1970:0)); let stroke=PKStroke(ink:PKInk(.pen,color:.black),path:strokePath)
let drawing=PKDrawing(strokes:[stroke]);let data=drawing.dataRepresentation();let reread=try PKDrawing(data:data)
let points=reread.strokes.first?.path.map{[$0.location.x,$0.location.y]} ?? []
guard reread.strokes.count==1 && points==[[4,12],[18,24],[36,10]] else {exit(1)}
let result:[String:Any]=["sistema":ProcessInfo.processInfo.operatingSystemVersionString,"api":"PencilKit.PKDrawing","punti":points,"tratti":reread.strokes.count,"bytes":data.count,"limite":"Percorso sintetico generato con Swift e riletto sullo stesso Mac. Nessuna Pencil, latenza di penna o prova iPad."]
try JSONSerialization.data(withJSONObject:result,options:[.prettyPrinted,.sortedKeys]).write(to:URL(fileURLWithPath:CommandLine.arguments[1]),options:.atomic)
