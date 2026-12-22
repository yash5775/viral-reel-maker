import Foundation
import Speech
import AVFoundation

@main
struct Main {
    static func main() async {
        let path = CommandLine.arguments[1]
        let loc = Locale(identifier: CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : "en-US")
        var installed = await SpeechTranscriber.installedLocales
        if !installed.contains(where: { $0.identifier(.bcp47) == loc.identifier(.bcp47) }) {
            // new Mac: fetch Apple's on-device speech model for this language once
            print("Downloading Apple's speech model for", loc.identifier)
            let t = SpeechTranscriber(locale: loc, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
            do {
                if let req = try await AssetInventory.assetInstallationRequest(supporting: [t]) { try await req.downloadAndInstall() }
            } catch { print("MODEL_DOWNLOAD_FAILED:", error) }
            installed = await SpeechTranscriber.installedLocales
        }
        print("INSTALLED:", installed.map { $0.identifier })
        guard installed.contains(where: { $0.identifier(.bcp47) == loc.identifier(.bcp47) }) else {
            print("LOCALE_NOT_INSTALLED"); return
        }
        do {
            let transcriber = SpeechTranscriber(locale: loc, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
            let analyzer = SpeechAnalyzer(modules: [transcriber])
            let file = try AVAudioFile(forReading: URL(fileURLWithPath: path))
            let collector = Task { () -> [String] in
                var out: [String] = []
                for try await r in transcriber.results {
                    var t = ""; for run in r.text.runs { let w = String(r.text[run.range].characters); if let tr = run.audioTimeRange { t += String(format: "[%.2f]", tr.start.seconds) + w } else { t += w } }
                    out.append(String(format: "%.2f-%.2f %@", r.range.start.seconds, r.range.end.seconds, t))
                }
                return out
            }
            if let last = try await analyzer.analyzeSequence(from: file) {
                try await analyzer.finalizeAndFinish(through: last)
            } else {
                await analyzer.cancelAndFinishNow()
            }
            let lines = try await collector.value
            print("SEGMENTS:", lines.count)
            lines.forEach { print($0) }
        } catch {
            print("ERROR:", error)
        }
    }
}
