#import <Foundation/Foundation.h>
#import <AVFoundation/AVFoundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreMedia/CoreMedia.h>
#import <ImageIO/ImageIO.h>

static CGImageRef LoadCGImage(NSString *path) {
    NSURL *url = [NSURL fileURLWithPath:path];
    CGImageSourceRef src = CGImageSourceCreateWithURL((__bridge CFURLRef)url, NULL);
    if (!src) return NULL;
    CGImageRef raw = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    if (!raw) return NULL;
    size_t iw = CGImageGetWidth(raw);
    size_t ih = CGImageGetHeight(raw);
    // Trim 26px bottom headless-Chrome wrap artifact cleanly while preserving exact aspect ratio
    if (ih >= 1080) {
        CGImageRef cropped = CGImageCreateWithImageInRect(raw, CGRectMake(0, 0, iw, ih - 26));
        CGImageRelease(raw);
        return cropped;
    }
    return raw;
}

static void DrawZoomed(CGImageRef img, CGContextRef ctx, int width, int height, CGFloat zoom, CGFloat alpha) {
    CGContextSaveGState(ctx);
    CGContextSetAlpha(ctx, alpha);
    CGFloat w = (CGFloat)width;
    CGFloat h = (CGFloat)height;
    CGFloat iw = (CGFloat)CGImageGetWidth(img);
    CGFloat ih = (CGFloat)CGImageGetHeight(img);
    CGFloat baseScale = MAX(w / iw, h / ih);
    CGFloat zw = iw * baseScale * zoom;
    CGFloat zh = ih * baseScale * zoom;
    CGFloat ox = (w - zw) * 0.5;
    CGFloat oy = (h - zh) * 0.5;
    CGContextSetInterpolationQuality(ctx, kCGInterpolationHigh);
    CGContextDrawImage(ctx, CGRectMake(ox, oy, zw, zh), img);
    CGContextRestoreGState(ctx);
}

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        if (argc < 2) {
            fprintf(stderr, "Usage: compose_video <manifest.json>\n");
            return 1;
        }
        NSString *manifestPath = [NSString stringWithUTF8String:argv[1]];
        NSError *err = nil;
        NSData *jsonData = [NSData dataWithContentsOfFile:manifestPath options:0 error:&err];
        if (!jsonData) {
            fprintf(stderr, "Failed to read manifest: %s\n", [[err localizedDescription] UTF8String]);
            return 1;
        }
        NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:jsonData options:0 error:&err];
        if (!manifest) {
            fprintf(stderr, "Failed to parse JSON: %s\n", [[err localizedDescription] UTF8String]);
            return 1;
        }

        int width = [manifest[@"width"] intValue];
        int height = [manifest[@"height"] intValue];
        int fps = [manifest[@"fps"] intValue];
        double crossfadeSec = [manifest[@"crossfade_sec"] doubleValue];
        int fadeFrames = MAX(1, (int)llround(crossfadeSec * (double)fps));
        NSString *outputPath = manifest[@"output_path"];
        NSArray<NSDictionary *> *scenes = manifest[@"scenes"];

        NSUInteger sceneCount = scenes.count;
        CGImageRef *images = (CGImageRef *)calloc(sceneCount, sizeof(CGImageRef));
        int *sceneFrames = (int *)calloc(sceneCount, sizeof(int));
        double *sceneStarts = (double *)calloc(sceneCount, sizeof(double));
        double cursorSec = 0.0;

        for (NSUInteger i = 0; i < sceneCount; i++) {
            NSDictionary *sc = scenes[i];
            images[i] = LoadCGImage(sc[@"image_path"]);
            if (!images[i]) {
                fprintf(stderr, "Failed to load image: %s\n", [sc[@"image_path"] UTF8String]);
                return 1;
            }
            double dur = [sc[@"duration_sec"] doubleValue];
            int fCount = MAX(fadeFrames + 5, (int)llround(dur * (double)fps));
            sceneStarts[i] = cursorSec;
            sceneFrames[i] = fCount;
            cursorSec += (double)fCount / (double)fps;
        }

        NSString *tempVideoPath = [outputPath stringByAppendingString:@".video_only.mp4"];
        [[NSFileManager defaultManager] removeItemAtPath:tempVideoPath error:nil];
        NSURL *tempVideoURL = [NSURL fileURLWithPath:tempVideoPath];

        AVAssetWriter *writer = [[AVAssetWriter alloc] initWithURL:tempVideoURL fileType:AVFileTypeMPEG4 error:&err];
        if (!writer) {
            fprintf(stderr, "AVAssetWriter error: %s\n", [[err localizedDescription] UTF8String]);
            return 1;
        }

        NSDictionary *videoSettings = @{
            AVVideoCodecKey: AVVideoCodecTypeH264,
            AVVideoWidthKey: @(width),
            AVVideoHeightKey: @(height),
            AVVideoCompressionPropertiesKey: @{
                AVVideoAverageBitRateKey: @(8000000),
                AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
                AVVideoMaxKeyFrameIntervalKey: @(fps * 2),
            },
        };
        AVAssetWriterInput *videoInput = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeVideo outputSettings:videoSettings];
        videoInput.expectsMediaDataInRealTime = NO;

        NSDictionary *pbAttrs = @{
            (NSString *)kCVPixelBufferPixelFormatTypeKey: @(kCVPixelFormatType_32BGRA),
            (NSString *)kCVPixelBufferWidthKey: @(width),
            (NSString *)kCVPixelBufferHeightKey: @(height),
            (NSString *)kCVPixelBufferCGImageCompatibilityKey: @YES,
            (NSString *)kCVPixelBufferCGBitmapContextCompatibilityKey: @YES,
        };
        AVAssetWriterInputPixelBufferAdaptor *adaptor =
            [AVAssetWriterInputPixelBufferAdaptor assetWriterInputPixelBufferAdaptorWithAssetWriterInput:videoInput
                                                                            sourcePixelBufferAttributes:pbAttrs];
        [writer addInput:videoInput];
        if (![writer startWriting]) {
            fprintf(stderr, "startWriting failed: %s\n", [[writer.error localizedDescription] UTF8String]);
            return 1;
        }
        [writer startSessionAtSourceTime:kCMTimeZero];

        CGColorSpaceRef colorSpace = CGColorSpaceCreateDeviceRGB();
        CGBitmapInfo bitmapInfo = kCGBitmapByteOrder32Little | kCGImageAlphaPremultipliedFirst;

        int64_t globalFrame = 0;
        for (NSUInteger i = 0; i < sceneCount; i++) {
            int fCount = sceneFrames[i];
            CGImageRef img = images[i];
            CGImageRef prevImg = (i > 0) ? images[i - 1] : NULL;
            BOOL isLast = (i == sceneCount - 1);

            for (int f = 0; f < fCount; f++) {
                while (!videoInput.readyForMoreMediaData) {
                    [NSThread sleepForTimeInterval:0.002];
                }
                CVPixelBufferRef pb = NULL;
                CVReturn rc = CVPixelBufferPoolCreatePixelBuffer(kCFAllocatorDefault, adaptor.pixelBufferPool, &pb);
                if (rc != kCVReturnSuccess || !pb) {
                    fprintf(stderr, "Failed to create pixel buffer (%d)\n", rc);
                    return 1;
                }
                CVPixelBufferLockBaseAddress(pb, 0);
                void *base = CVPixelBufferGetBaseAddress(pb);
                size_t bytesPerRow = CVPixelBufferGetBytesPerRow(pb);
                CGContextRef ctx = CGBitmapContextCreate(base, width, height, 8, bytesPerRow, colorSpace, bitmapInfo);
                if (ctx) {
                    CGContextSetRGBFillColor(ctx, 0.035, 0.082, 0.098, 1.0);
                    CGContextFillRect(ctx, CGRectMake(0, 0, width, height));

                    CGFloat progress = (CGFloat)f / (CGFloat)MAX(1, fCount - 1);
                    CGFloat zoom = 1.0 + 0.024 * progress;

                    if (i == 0 && f < fadeFrames) {
                        CGFloat a = (CGFloat)f / (CGFloat)fadeFrames;
                        DrawZoomed(img, ctx, width, height, zoom, a);
                    } else if (prevImg != NULL && f < fadeFrames) {
                        CGFloat a = (CGFloat)f / (CGFloat)fadeFrames;
                        DrawZoomed(prevImg, ctx, width, height, 1.024, 1.0);
                        DrawZoomed(img, ctx, width, height, zoom, a);
                    } else if (isLast && f >= fCount - fadeFrames) {
                        CGFloat rem = (CGFloat)(fCount - 1 - f) / (CGFloat)fadeFrames;
                        DrawZoomed(img, ctx, width, height, zoom, MAX(0.0, rem));
                    } else {
                        DrawZoomed(img, ctx, width, height, zoom, 1.0);
                    }
                    CGContextRelease(ctx);
                }
                CVPixelBufferUnlockBaseAddress(pb, 0);

                CMTime pts = CMTimeMake(globalFrame, fps);
                BOOL ok = [adaptor appendPixelBuffer:pb withPresentationTime:pts];
                CVPixelBufferRelease(pb);
                if (!ok) {
                    fprintf(stderr, "appendPixelBuffer failed: %s\n", [[writer.error localizedDescription] UTF8String]);
                    return 1;
                }
                globalFrame++;
            }
            printf("Rendered scene %lu/%lu: %s (%d frames)\n", (unsigned long)(i + 1), (unsigned long)sceneCount, [scenes[i][@"id"] UTF8String], fCount);
            fflush(stdout);
        }

        CGColorSpaceRelease(colorSpace);
        for (NSUInteger i = 0; i < sceneCount; i++) {
            CGImageRelease(images[i]);
        }
        free(images);
        free(sceneFrames);

        [videoInput markAsFinished];
        dispatch_semaphore_t sem = dispatch_semaphore_create(0);
        [writer finishWritingWithCompletionHandler:^{
            dispatch_semaphore_signal(sem);
        }];
        dispatch_semaphore_wait(sem, DISPATCH_TIME_FOREVER);
        if (writer.status != AVAssetWriterStatusCompleted) {
            fprintf(stderr, "Writer failed: %s\n", [[writer.error localizedDescription] UTF8String]);
            return 1;
        }

        // 2. Mux video + narrated scene audio clips into final MP4
        AVMutableComposition *comp = [AVMutableComposition composition];
        AVURLAsset *videoAsset = [AVURLAsset URLAssetWithURL:tempVideoURL options:nil];
        AVAssetTrack *srcVideoTrack = [[videoAsset tracksWithMediaType:AVMediaTypeVideo] firstObject];
        AVMutableCompositionTrack *compVideoTrack = [comp addMutableTrackWithMediaType:AVMediaTypeVideo preferredTrackID:kCMPersistentTrackID_Invalid];
        if (![compVideoTrack insertTimeRange:CMTimeRangeMake(kCMTimeZero, videoAsset.duration) ofTrack:srcVideoTrack atTime:kCMTimeZero error:&err]) {
            fprintf(stderr, "Video track insert error: %s\n", [[err localizedDescription] UTF8String]);
            return 1;
        }

        AVMutableCompositionTrack *compAudioTrack = [comp addMutableTrackWithMediaType:AVMediaTypeAudio preferredTrackID:kCMPersistentTrackID_Invalid];
        for (NSUInteger i = 0; i < sceneCount; i++) {
            NSURL *audioURL = [NSURL fileURLWithPath:scenes[i][@"audio_path"]];
            AVURLAsset *audioAsset = [AVURLAsset URLAssetWithURL:audioURL options:nil];
            AVAssetTrack *srcAudioTrack = [[audioAsset tracksWithMediaType:AVMediaTypeAudio] firstObject];
            if (srcAudioTrack && CMTimeGetSeconds(audioAsset.duration) > 0.05) {
                CMTime insertAt = CMTimeMakeWithSeconds(sceneStarts[i] + 0.35, 600);
                [compAudioTrack insertTimeRange:CMTimeRangeMake(kCMTimeZero, audioAsset.duration) ofTrack:srcAudioTrack atTime:insertAt error:&err];
            }
        }
        free(sceneStarts);

        [[NSFileManager defaultManager] removeItemAtPath:outputPath error:nil];
        NSURL *finalURL = [NSURL fileURLWithPath:outputPath];
        AVAssetExportSession *exporter = [[AVAssetExportSession alloc] initWithAsset:comp presetName:AVAssetExportPresetHighestQuality];
        exporter.outputURL = finalURL;
        exporter.outputFileType = AVFileTypeMPEG4;
        exporter.shouldOptimizeForNetworkUse = YES;

        dispatch_semaphore_t expSem = dispatch_semaphore_create(0);
        [exporter exportAsynchronouslyWithCompletionHandler:^{
            dispatch_semaphore_signal(expSem);
        }];
        dispatch_semaphore_wait(expSem, DISPATCH_TIME_FOREVER);

        if (exporter.status != AVAssetExportSessionStatusCompleted) {
            fprintf(stderr, "Export failed: %s\n", [[exporter.error localizedDescription] UTF8String]);
            return 1;
        }
        [[NSFileManager defaultManager] removeItemAtPath:tempVideoPath error:nil];
        printf("SUCCESS: Exported %.1fs 1080p MP4 -> %s\n", cursorSec, [outputPath UTF8String]);
        return 0;
    }
}
