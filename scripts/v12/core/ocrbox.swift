import Foundation
import Vision
import AppKit
// usage: ocrbox <image> ... prints JSON line per image: {"file":..., "obs":[[text,conf,x,y,w,h],...]} (y from top, normalised)
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("{\"file\":\"\(path)\",\"obs\":[]}"); continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try? h.perform([req])
    var obs: [[Any]] = []
    for r in req.results ?? [] {
        guard let c = r.topCandidates(1).first else { continue }
        let b = r.boundingBox
        obs.append([c.string, c.confidence, b.minX, 1.0 - b.maxY, b.width, b.height])
    }
    let obj: [String: Any] = ["file": path, "obs": obs]
    if let d = try? JSONSerialization.data(withJSONObject: obj), let s = String(data: d, encoding: .utf8) { print(s) }
}
