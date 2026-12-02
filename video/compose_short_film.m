#import <Foundation/Foundation.h>
#import <AVFoundation/AVFoundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreMedia/CoreMedia.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>

static CGImageRef LoadCGImage(NSString *path) {
    NSURL *url = [NSURL fileURLWithPath:path];
    CGImageSourceRef src = CGImageSourceCreateWithURL((__bridge CFURLRef)url, NULL);
    if (!src) return NULL;
    CGImageRef img = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    return img;
}

static CGFloat SmoothStep(CGFloat x) {
    CGFloat t = MAX(0.0, MIN(1.0, x));
    return t * t * (3.0 - 2.0 * t);
}

static void DrawCameraFrame(CGImageRef img, CGContextRef ctx, int width, int height, NSString *motion, CGFloat progress, CGFloat alpha) {
    CGContextSaveGState(ctx);
    CGContextSetAlpha(ctx, alpha);
    CGFloat w = (CGFloat)width;
    CGFloat h = (CGFloat)height;
    CGFloat iw = (CGFloat)CGImageGetWidth(img);
    CGFloat ih = (CGFloat)CGImageGetHeight(img);
    CGFloat baseScale = MAX(w / iw, h / ih);

    // Smooth ease across entire shot
    CGFloat p = SmoothStep(progress);
    CGFloat zoom = 1.04;
    CGFloat panX = 0.0; // -0.5..+0.5 of extra slack
    CGFloat panY = 0.0;

    if ([motion isEqualToString:@"push_in"]) {
        zoom = 1.02 + 0.09 * p;
        panY = 0.15 * (p - 0.5);
    } else if ([motion isEqualToString:@"pull_out"]) {
        zoom = 1.11 - 0.08 * p;
        panY = -0.10 * (p - 0.5);
    } else if ([motion isEqualToString:@"pan_right"]) {
        zoom = 1.10;
        panX = -0.45 + 0.90 * p;
    } else if ([motion isEqualToString:@"pan_left"]) {
        zoom = 1.10;
        panX = 0.45 - 0.90 * p;
    } else if ([motion isEqualToString:@"tilt_up"]) {
        zoom = 1.10;
        panY = -0.42 + 0.84 * p;
    } else {
        zoom = 1.03 + 0.07 * p;
        panX = -0.25 + 0.50 * p;
    }

    CGFloat zw = iw * baseScale * zoom;
    CGFloat zh = ih * baseScale * zoom;
    CGFloat slackX = MAX(0.0, zw - w);
    CGFloat slackY = MAX(0.0, zh - h);
    CGFloat ox = (w - zw) * 0.5 - panX * slackX * 0.5;
    CGFloat oy = (h - zh) * 0.5 - panY * slackY * 0.5;

    CGContextSetInterpolationQuality(ctx, kCGInterpolationHigh);
    CGContextDrawImage(ctx, CGRectMake(ox, oy, zw, zh), img);
    CGContextRestoreGState(ctx);
}

static void DrawBottomCinemaGradient(CGContextRef ctx, int width, int height, CGFloat strength) {
    CGContextSaveGState(ctx);
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGFloat locs[3] = {0.0, 0.55, 1.0};
    CGFloat comps[12] = {
        0.02, 0.05, 0.06, 0.86 * strength,
        0.02, 0.05, 0.06, 0.44 * strength,
        0.02, 0.05, 0.06, 0.0
    };
    CGGradientRef grad = CGGradientCreateWithColorComponents(cs, comps, locs, 3);
    // CoreGraphics origin is bottom-left!
    CGContextDrawLinearGradient(ctx, grad, CGPointMake(0, 56), CGPointMake(0, 390), 0);
    CGGradientRelease(grad);
    CGColorSpaceRelease(cs);
    CGContextRestoreGState(ctx);
}

static void DrawWrappedCenteredText(CGContextRef ctx, NSString *text, NSString *fontName, CGFloat fontSize, CGColorRef color, CGRect box, CGFloat lineSpacing) {
    if (!text || text.length == 0) return;
    CTFontRef font = CTFontCreateWithName((__bridge CFStringRef)fontName, fontSize, NULL);
    if (!font) font = CTFontCreateWithName(CFSTR("HelveticaNeue"), fontSize, NULL);

    CTTextAlignment align = kCTTextAlignmentCenter;
    CTParagraphStyleSetting settings[2] = {
        { kCTParagraphStyleSpecifierAlignment, sizeof(align), &align },
        { kCTParagraphStyleSpecifierLineSpacingAdjustment, sizeof(lineSpacing), &lineSpacing }
    };
    CTParagraphStyleRef pStyle = CTParagraphStyleCreate(settings, 2);

    NSDictionary *attrs = @{
        (NSString *)kCTFontAttributeName: (__bridge id)font,
        (NSString *)kCTForegroundColorAttributeName: (__bridge id)color,
        (NSString *)kCTParagraphStyleAttributeName: (__bridge id)pStyle,
    };
    NSAttributedString *attrStr = [[NSAttributedString alloc] initWithString:text attributes:attrs];
    CTFramesetterRef framesetter = CTFramesetterCreateWithAttributedString((__bridge CFAttributedStringRef)attrStr);
    CGMutablePathRef path = CGPathCreateMutable();
    CGPathAddRect(path, NULL, box);
    CTFrameRef frame = CTFramesetterCreateFrame(framesetter, CFRangeMake(0, 0), path, NULL);

    CGContextSaveGState(ctx);
    // Subtle dark drop shadow for film legibility
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGFloat sc[4] = {0.0, 0.0, 0.0, 0.78};
    CGColorRef shadowColor = CGColorCreate(cs, sc);
    CGContextSetShadowWithColor(ctx, CGSizeMake(0, -2), 16.0, shadowColor);
    CTFrameDraw(frame, ctx);
    CGColorRelease(shadowColor);
    CGColorSpaceRelease(cs);
    CGContextRestoreGState(ctx);

    CFRelease(frame);
    CGPathRelease(path);
    CFRelease(framesetter);
    CFRelease(pStyle);
    CFRelease(font);
}

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        if (argc < 2) {
            fprintf(stderr, "Usage: compose_short_film <manifest.json>\n");
            return 1;
        }
        NSError *err = nil;
        NSData *jsonData = [NSData dataWithContentsOfFile:[NSString stringWithUTF8String:argv[1]] options:0 error:&err];
        if (!jsonData) { fprintf(stderr, "Manifest read error\n"); return 1; }
        NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:jsonData options:0 error:&err];
        if (!manifest) { fprintf(stderr, "Manifest parse error\n"); return 1; }

        int width = [manifest[@"width"] intValue];
        int height = [manifest[@"height"] intValue];
        int fps = [manifest[@"fps"] intValue];
        double crossfadeSec = [manifest[@"crossfade_sec"] doubleValue];
        int fadeFrames = MAX(1, (int)llround(crossfadeSec * (double)fps));
        int barH = [manifest[@"letterbox_px"] intValue];
        NSString *outputPath = manifest[@"output_path"];
        NSString *scorePath = manifest[@"score_path"];
        NSArray<NSDictionary *> *shots = manifest[@"shots"];

        NSUInteger shotCount = shots.count;
        CGImageRef *images = (CGImageRef *)calloc(shotCount, sizeof(CGImageRef));
        int *shotFrames = (int *)calloc(shotCount, sizeof(int));
        double totalSec = 0.0;

        for (NSUInteger i = 0; i < shotCount; i++) {
            images[i] = LoadCGImage(shots[i][@"image_path"]);
            if (!images[i]) {
                fprintf(stderr, "Missing image: %s\n", [shots[i][@"image_path"] UTF8String]);
                return 1;
            }
            int fCount = MAX(fadeFrames + 10, (int)llround([shots[i][@"duration_sec"] doubleValue] * (double)fps));
            shotFrames[i] = fCount;
            totalSec += (double)fCount / (double)fps;
        }

        NSString *tempVideoPath = [outputPath stringByAppendingString:@".video_only.mp4"];
        [[NSFileManager defaultManager] removeItemAtPath:tempVideoPath error:nil];
        NSURL *tempVideoURL = [NSURL fileURLWithPath:tempVideoPath];

        AVAssetWriter *writer = [[AVAssetWriter alloc] initWithURL:tempVideoURL fileType:AVFileTypeMPEG4 error:&err];
        NSDictionary *videoSettings = @{
            AVVideoCodecKey: AVVideoCodecTypeH264,
            AVVideoWidthKey: @(width),
            AVVideoHeightKey: @(height),
            AVVideoCompressionPropertiesKey: @{
                AVVideoAverageBitRateKey: @(10000000),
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

        CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
        CGBitmapInfo bitmapInfo = kCGBitmapByteOrder32Little | kCGImageAlphaPremultipliedFirst;

        int64_t globalFrame = 0;
        for (NSUInteger i = 0; i < shotCount; i++) {
            NSDictionary *shot = shots[i];
            int fCount = shotFrames[i];
            CGImageRef img = images[i];
            CGImageRef prevImg = (i > 0) ? images[i - 1] : NULL;
            NSString *motion = shot[@"motion"] ?: @"push_in";
            NSString *prevMotion = (i > 0) ? (shots[i - 1][@"motion"] ?: @"push_in") : @"push_in";
            NSString *chapter = shot[@"chapter"] ?: @"";
            NSString *caption = shot[@"caption"] ?: @"";
            NSString *endTitle = shot[@"end_title"] ?: @"";
            NSString *endSub = shot[@"end_subtitle"] ?: @"";
            BOOL isLast = (i == shotCount - 1);

            for (int f = 0; f < fCount; f++) {
                while (!videoInput.readyForMoreMediaData) {
                    [NSThread sleepForTimeInterval:0.002];
                }
                CVPixelBufferRef pb = NULL;
                CVPixelBufferPoolCreatePixelBuffer(kCFAllocatorDefault, adaptor.pixelBufferPool, &pb);
                CVPixelBufferLockBaseAddress(pb, 0);
                CGContextRef ctx = CGBitmapContextCreate(
                    CVPixelBufferGetBaseAddress(pb), width, height, 8, CVPixelBufferGetBytesPerRow(pb), cs, bitmapInfo
                );

                // Matte black base
                CGContextSetRGBFillColor(ctx, 0.0, 0.0, 0.0, 1.0);
                CGContextFillRect(ctx, CGRectMake(0, 0, width, height));

                CGFloat progress = (CGFloat)f / (CGFloat)MAX(1, fCount - 1);
                double tSec = (double)f / (double)fps;
                double durSec = (double)fCount / (double)fps;

                // 1. Film image layer with smooth cross-dissolves
                CGFloat sceneAlpha = 1.0;
                if (i == 0 && f < fadeFrames + 15) {
                    sceneAlpha = SmoothStep((CGFloat)f / (CGFloat)(fadeFrames + 15));
                    DrawCameraFrame(img, ctx, width, height, motion, progress, sceneAlpha);
                } else if (prevImg != NULL && f < fadeFrames) {
                    CGFloat mix = SmoothStep((CGFloat)f / (CGFloat)fadeFrames);
                    DrawCameraFrame(prevImg, ctx, width, height, prevMotion, 1.0, 1.0);
                    DrawCameraFrame(img, ctx, width, height, motion, progress, mix);
                } else if (isLast && f >= fCount - (fadeFrames + 25)) {
                    CGFloat rem = (CGFloat)(fCount - 1 - f) / (CGFloat)(fadeFrames + 25);
                    sceneAlpha = SmoothStep(rem);
                    DrawCameraFrame(img, ctx, width, height, motion, progress, sceneAlpha);
                } else {
                    DrawCameraFrame(img, ctx, width, height, motion, progress, 1.0);
                }

                // 2. Cinema bottom scrim + animated poetic caption
                if (caption.length > 0) {
                    double capIn = 0.85;
                    double capOut = isLast ? (durSec * 0.48) : (durSec - 0.95);
                    CGFloat textAlpha = 0.0;
                    CGFloat yDrift = 0.0;
                    if (tSec >= capIn && tSec <= capOut) {
                        CGFloat aIn = SmoothStep((CGFloat)((tSec - capIn) / 0.85));
                        CGFloat aOut = SmoothStep((CGFloat)((capOut - tSec) / 0.80));
                        textAlpha = MIN(aIn, aOut) * sceneAlpha;
                        yDrift = (1.0 - aIn) * 14.0;
                    }
                    if (textAlpha > 0.01) {
                        DrawBottomCinemaGradient(ctx, width, height, textAlpha);

                        CGFloat goldComps[4] = {0.93, 0.79, 0.45, textAlpha};
                        CGColorRef goldColor = CGColorCreate(cs, goldComps);
                        DrawWrappedCenteredText(
                            ctx, chapter, @"HelveticaNeue-Bold", 19.0, goldColor,
                            CGRectMake(200, barH + 138 - yDrift, width - 400, 44), 4.0
                        );
                        CGColorRelease(goldColor);

                        CGFloat whiteComps[4] = {0.97, 0.97, 0.95, textAlpha};
                        CGColorRef whiteColor = CGColorCreate(cs, whiteComps);
                        DrawWrappedCenteredText(
                            ctx, caption, @"Georgia", 37.0, whiteColor,
                            CGRectMake(170, barH + 26 - yDrift, width - 340, 118), 8.0
                        );
                        CGColorRelease(whiteColor);
                    }
                }

                // 3. Final Shot End Title Card (centered, luminous)
                if (isLast && endTitle.length > 0) {
                    double titleStart = durSec * 0.50;
                    double titleEnd = durSec - 0.85;
                    if (tSec >= titleStart && tSec <= titleEnd) {
                        CGFloat aIn = SmoothStep((CGFloat)((tSec - titleStart) / 1.1));
                        CGFloat aOut = SmoothStep((CGFloat)((titleEnd - tSec) / 1.2));
                        CGFloat ta = MIN(aIn, aOut);
                        // Gentle darkening wash so final title glows like cinema credits
                        CGContextSetRGBFillColor(ctx, 0.02, 0.06, 0.08, 0.56 * ta);
                        CGContextFillRect(ctx, CGRectMake(0, barH, width, height - 2 * barH));

                        CGFloat goldC[4] = {0.93, 0.79, 0.45, ta};
                        CGColorRef gCol = CGColorCreate(cs, goldC);
                        DrawWrappedCenteredText(
                            ctx, @"BRITISH COLUMBIA FIRST NATIONS AI & CARE COMMONS", @"HelveticaNeue-Bold", 22.0, gCol,
                            CGRectMake(160, height * 0.5 + 78, width - 320, 46), 4.0
                        );
                        CGColorRelease(gCol);

                        CGFloat wC[4] = {0.98, 0.98, 0.96, ta};
                        CGColorRef wCol = CGColorCreate(cs, wC);
                        DrawWrappedCenteredText(
                            ctx, endTitle, @"Georgia-Bold", 56.0, wCol,
                            CGRectMake(160, height * 0.5 - 12, width - 320, 90), 8.0
                        );
                        CGColorRelease(wCol);

                        CGFloat tC[4] = {0.72, 0.91, 0.88, ta};
                        CGColorRef tCol = CGColorCreate(cs, tC);
                        DrawWrappedCenteredText(
                            ctx, endSub, @"Georgia-Italic", 29.0, tCol,
                            CGRectMake(220, height * 0.5 - 110, width - 440, 86), 6.0
                        );
                        CGColorRelease(tCol);
                    }
                }

                // 4. Crisp widescreen cinema letterbox bars
                if (barH > 0) {
                    CGContextSetRGBFillColor(ctx, 0.0, 0.0, 0.0, 1.0);
                    CGContextFillRect(ctx, CGRectMake(0, 0, width, barH));
                    CGContextFillRect(ctx, CGRectMake(0, height - barH, width, barH));
                }

                CGContextRelease(ctx);
                CVPixelBufferUnlockBaseAddress(pb, 0);

                CMTime pts = CMTimeMake(globalFrame, fps);
                BOOL ok = [adaptor appendPixelBuffer:pb withPresentationTime:pts];
                CVPixelBufferRelease(pb);
                if (!ok) {
                    fprintf(stderr, "appendPixelBuffer failed\n");
                    return 1;
                }
                globalFrame++;
            }
            printf("Rendered cinema shot %lu/%lu: %s (%d frames)\n", (unsigned long)(i + 1), (unsigned long)shotCount, [shot[@"id"] UTF8String], fCount);
            fflush(stdout);
        }

        CGColorSpaceRelease(cs);
        for (NSUInteger i = 0; i < shotCount; i++) CGImageRelease(images[i]);
        free(images);
        free(shotFrames);

        [videoInput markAsFinished];
        dispatch_semaphore_t sem = dispatch_semaphore_create(0);
        [writer finishWritingWithCompletionHandler:^{ dispatch_semaphore_signal(sem); }];
        dispatch_semaphore_wait(sem, DISPATCH_TIME_FOREVER);

        // 5. Mux with stereo ambient film score
        AVMutableComposition *comp = [AVMutableComposition composition];
        AVURLAsset *videoAsset = [AVURLAsset URLAssetWithURL:tempVideoURL options:nil];
        AVAssetTrack *srcVideo = [[videoAsset tracksWithMediaType:AVMediaTypeVideo] firstObject];
        AVMutableCompositionTrack *compVideo = [comp addMutableTrackWithMediaType:AVMediaTypeVideo preferredTrackID:kCMPersistentTrackID_Invalid];
        [compVideo insertTimeRange:CMTimeRangeMake(kCMTimeZero, videoAsset.duration) ofTrack:srcVideo atTime:kCMTimeZero error:&err];

        if (scorePath && scorePath.length > 0) {
            AVURLAsset *audioAsset = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:scorePath] options:nil];
            AVAssetTrack *srcAudio = [[audioAsset tracksWithMediaType:AVMediaTypeAudio] firstObject];
            if (srcAudio) {
                AVMutableCompositionTrack *compAudio = [comp addMutableTrackWithMediaType:AVMediaTypeAudio preferredTrackID:kCMPersistentTrackID_Invalid];
                CMTime useDur = CMTimeMinimum(videoAsset.duration, audioAsset.duration);
                [compAudio insertTimeRange:CMTimeRangeMake(kCMTimeZero, useDur) ofTrack:srcAudio atTime:kCMTimeZero error:&err];
            }
        }

        [[NSFileManager defaultManager] removeItemAtPath:outputPath error:nil];
        AVAssetExportSession *exporter = [[AVAssetExportSession alloc] initWithAsset:comp presetName:AVAssetExportPresetHighestQuality];
        exporter.outputURL = [NSURL fileURLWithPath:outputPath];
        exporter.outputFileType = AVFileTypeMPEG4;
        exporter.shouldOptimizeForNetworkUse = YES;

        dispatch_semaphore_t expSem = dispatch_semaphore_create(0);
        [exporter exportAsynchronouslyWithCompletionHandler:^{ dispatch_semaphore_signal(expSem); }];
        dispatch_semaphore_wait(expSem, DISPATCH_TIME_FOREVER);

        if (exporter.status != AVAssetExportSessionStatusCompleted) {
            fprintf(stderr, "Export failed: %s\n", [[exporter.error localizedDescription] UTF8String]);
            return 1;
        }
        [[NSFileManager defaultManager] removeItemAtPath:tempVideoPath error:nil];
        printf("SUCCESS: Exported %.1fs Cinematic Short Film -> %s\n", totalSec, [outputPath UTF8String]);
        return 0;
    }
}
