import Foundation
import AVFoundation
import CoreGraphics
import CoreImage
import ImageIO

struct SceneSpec: Codable {
    let id: String
    let image_path: String
    let audio_path: String
    let duration_sec: Double
}

struct Manifest: Codable {
    let width: Int
    let height: Int
    let fps: Int
    let crossfade_sec: Double
    let output_path: String
    let scenes: [SceneSpec]
}

func loadCGImage(path: String) -> CGImage? {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func makePixelBuffer(width: Int, height: Int, pool: CVPixelBufferPool?) -> CVPixelBuffer? {
    var pb: CVPixelBuffer?
    if let pool = pool {
        CVPixelBufferPoolCreatePixelBuffer(kCFAllocatorDefault, pool, &pb)
    } else {
        let attrs: [String: Any] = [
            kCVPixelBufferCGImageCompatibilityKey as String: true,
            kCVPixelBufferCGBitmapContextCompatibilityKey as String: true,
        ]
        CVPixelBufferCreate(kCFAllocatorDefault, width, height, kCVPixelFormatType_32BGRA, attrs as CFDictionary, &pb)
    }
    return pb
}

func drawZoomed(image: CGImage, into ctx: CGContext, width: Int, height: Int, zoom: CGFloat, alpha: CGFloat) {
    ctx.saveGState()
    ctx.setAlpha(alpha)
    let w = CGFloat(width)
    let h = CGFloat(height)
    let zw = w * zoom
    let zh = h * zoom
    let ox = (w - zw) * 0.5
    let oy = (h - zh) * 0.5
    ctx.interpolationQuality = .high
    ctx.draw(image, in: CGRect(x: ox, y: oy, width: zw, height: zh))
    ctx.restoreGState()
}

func buildVideo(manifestPath: String) throws {
    let data = try Data(contentsOf: URL(fileURLWithPath: manifestPath))
    let manifest = try JSONDecoder().decode(Manifest.self, from: data)

    let width = manifest.width
    let height = manifest.height
    let fps = manifest.fps
    let fadeFrames = max(1, Int(round(manifest.crossfade_sec * Double(fps))))

    var images: [CGImage] = []
    for scene in manifest.scenes {
        guard let img = loadCGImage(path: scene.image_path) else {
            throw NSError(domain: "VideoComposer", code: 1, userInfo: [NSLocalizedDescriptionKey: "Failed to load image: \(scene.image_path)"])
        }
        images.append(img)
    }

    // 1. Write video-only track to temp mp4
    let tempVideoURL = URL(fileURLWithPath: manifest.output_path + ".video_only.mp4")
    try? FileManager.default.removeItem(at: tempVideoURL)

    let writer = try AVAssetWriter(outputURL: tempVideoURL, fileType: .mp4)
    let videoSettings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: 8_000_000,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
            AVVideoMaxKeyFrameIntervalKey: fps * 2,
        ]
    ]
    let videoInput = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings)
    videoInput.expectsMediaDataInRealTime = false

    let pbAttrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height,
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true,
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: videoInput, sourcePixelBufferAttributes: pbAttrs)
    writer.add(videoInput)

    guard writer.startWriting() else {
        throw writer.error ?? NSError(domain: "VideoComposer", code: 2, userInfo: nil)
    }
    writer.startSession(atSourceTime: .zero)

    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let bitmapInfo = CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue

    // Calculate frame count per scene and exact start offsets for audio alignment
    var sceneFrameCounts: [Int] = []
    var sceneStartTimes: [Double] = []
    var cursorSec: Double = 0.0
    for scene in manifest.scenes {
        let frames = max(fadeFrames + 5, Int(round(scene.duration_sec * Double(fps))))
        sceneStartTimes.append(cursorSec)
        sceneFrameCounts.append(frames)
        cursorSec += Double(frames) / Double(fps)
    }

    var globalFrame: Int64 = 0
    for (idx, frames) in sceneFrameCounts.enumerated() {
        let img = images[idx]
        let prevImg: CGImage? = idx > 0 ? images[idx - 1] : nil
        let isLast = idx == sceneFrameCounts.count - 1

        for f in 0..<frames {
            while !videoInput.isReadyForMoreMediaData {
                Thread.sleep(forTimeInterval: 0.002)
            }
            guard let pb = makePixelBuffer(width: width, height: height, pool: adaptor.pixelBufferPool) else {
                throw NSError(domain: "VideoComposer", code: 3, userInfo: [NSLocalizedDescriptionKey: "Failed to create pixel buffer"])
            }
            CVPixelBufferLockBaseAddress(pb, [])
            if let base = CVPixelBufferGetBaseAddress(pb) {
                let bytesPerRow = CVPixelBufferGetBytesPerRow(pb)
                if let ctx = CGContext(data: base, width: width, height: height, bitsPerComponent: 8, bytesPerRow: bytesPerRow, space: colorSpace, bitmapInfo: bitmapInfo) {
                    ctx.setFillColor(CGColor(red: 0.04, green: 0.09, blue: 0.10, alpha: 1.0))
                    ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))

                    let progress = CGFloat(f) / CGFloat(max(1, frames - 1))
                    let zoom = 1.0 + 0.025 * progress

                    if idx == 0 && f < fadeFrames {
                        // Gentle fade-in from dark cedar-teal on Scene 1
                        let a = CGFloat(f) / CGFloat(fadeFrames)
                        drawZoomed(image: img, into: ctx, width: width, height: height, zoom: zoom, alpha: a)
                    } else if let pImg = prevImg, f < fadeFrames {
                        // Smooth cross-dissolve from previous scene
                        let a = CGFloat(f) / CGFloat(fadeFrames)
                        drawZoomed(image: pImg, into: ctx, width: width, height: height, zoom: 1.025, alpha: 1.0)
                        drawZoomed(image: img, into: ctx, width: width, height: height, zoom: zoom, alpha: a)
                    } else if isLast && f >= frames - fadeFrames {
                        // Gentle fade-out at end of final scene
                        let rem = CGFloat(frames - 1 - f) / CGFloat(fadeFrames)
                        drawZoomed(image: img, into: ctx, width: width, height: height, zoom: zoom, alpha: max(0.0, rem))
                    } else {
                        drawZoomed(image: img, into: ctx, width: width, height: height, zoom: zoom, alpha: 1.0)
                    }
                }
            }
            CVPixelBufferUnlockBaseAddress(pb, [])

            let pts = CMTime(value: globalFrame, timescale: CMTimeScale(fps))
            if !adaptor.append(pb, withPresentationTime: pts) {
                throw writer.error ?? NSError(domain: "VideoComposer", code: 4, userInfo: [NSLocalizedDescriptionKey: "Failed to append frame"])
            }
            globalFrame += 1
        }
        print("Rendered scene \(idx + 1)/\(sceneFrameCounts.count): \(manifest.scenes[idx].id) (\(frames) frames)")
    }

    videoInput.markAsFinished()
    let finishGroup = DispatchGroup()
    finishGroup.enter()
    writer.finishWriting {
        finishGroup.leave()
    }
    finishGroup.wait()
    if writer.status != .completed {
        throw writer.error ?? NSError(domain: "VideoComposer", code: 5, userInfo: [NSLocalizedDescriptionKey: "Video writer failed"])
    }

    // 2. Mux video + narrated scene audio clips into final MP4
    let composition = AVMutableComposition()
    let videoAsset = AVURLAsset(url: tempVideoURL)
    guard let srcVideoTrack = videoAsset.tracks(withMediaType: .video).first,
          let compVideoTrack = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else {
        throw NSError(domain: "VideoComposer", code: 6, userInfo: [NSLocalizedDescriptionKey: "Missing video track"])
    }
    try compVideoTrack.insertTimeRange(CMTimeRange(start: .zero, duration: videoAsset.duration), of: srcVideoTrack, at: .zero)

    guard let compAudioTrack = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid) else {
        throw NSError(domain: "VideoComposer", code: 7, userInfo: [NSLocalizedDescriptionKey: "Cannot create audio track"])
    }

    for (idx, scene) in manifest.scenes.enumerated() {
        let audioURL = URL(fileURLWithPath: scene.audio_path)
        let audioAsset = AVURLAsset(url: audioURL)
        if let srcAudio = audioAsset.tracks(withMediaType: .audio).first {
            // Start narration 0.35s into each scene so visual transition breathes
            let insertAt = CMTime(seconds: sceneStartTimes[idx] + 0.35, preferredTimescale: 600)
            try compAudioTrack.insertTimeRange(CMTimeRange(start: .zero, duration: audioAsset.duration), of: srcAudio, at: insertAt)
        }
    }

    let finalURL = URL(fileURLWithPath: manifest.output_path)
    try? FileManager.default.removeItem(at: finalURL)

    guard let exporter = AVAssetExportSession(asset: composition, presetName: AVAssetExportPresetHighestQuality) else {
        throw NSError(domain: "VideoComposer", code: 8, userInfo: [NSLocalizedDescriptionKey: "Cannot create AVAssetExportSession"])
    }
    exporter.outputURL = finalURL
    exporter.outputFileType = .mp4
    exporter.shouldOptimizeForNetworkUse = true

    let exportGroup = DispatchGroup()
    exportGroup.enter()
    exporter.exportAsynchronously {
        exportGroup.leave()
    }
    exportGroup.wait()

    if exporter.status != .completed {
        throw exporter.error ?? NSError(domain: "VideoComposer", code: 9, userInfo: [NSLocalizedDescriptionKey: "Audio/video mux export failed"])
    }

    try? FileManager.default.removeItem(at: tempVideoURL)
    print("Exported final MP4 (\(String(format: "%.1f", cursorSec))s) -> \(manifest.output_path)")
}

guard CommandLine.arguments.count >= 2 else {
    fputs("Usage: compose_video <manifest.json>\n", stderr)
    exit(1)
}

do {
    try buildVideo(manifestPath: CommandLine.arguments[1])
} catch {
    fputs("ERROR: \(error)\n", stderr)
    exit(1)
}
