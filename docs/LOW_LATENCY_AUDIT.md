# 低延遲程式碼審查（第一輪）

目標裝置：Galaxy A55 5G / Exynos 1480 / Xclipse 530 / Android 17 / One UI 9 / 非 Root。

## 已找到的延遲累積風險

### 1. Pending capture queue 原本至少保留 3 張

Native applyPacingParamsImpl() 將 queueDepth 最小值限制為 3，Java 初始化也固定傳入 3。這個 queue 是等待 native worker 處理的來源影格佇列，不是 LSFG 計算運動時需要的兩張歷史影格。

當 worker 被 GPU 或 WSI 阻塞時，3 張 pending frame 會讓舊畫面繼續等待。即使 FPS 回升，畫面也可能落後於當下遊戲狀態。

**已改：**
- queueDepth 預設值改為 1。
- native clamp 下限改為 1。
- Java 初始化改為 queue=1。
- queue 滿時保留最新來源，讓新鮮度優先。

風險：GPU 忙碌時會更積極丟棄來源影格，可能降低補幀穩定性。需要和 queue=2/3 做 A/B 測試，不能只看平均 FPS。

### 2. Vulkan command-ring 原本可能阻塞最多 500 ms

android_vk_session.cpp 的 acquireCommandRing() 原本使用 vkWaitForFences(..., 500 ms) 等待 ring slot。若該 slot 尚未完成，render worker 可能長時間停住；capture thread 仍會繼續送入新的影格。

**已改：**
- 改用 vkGetFenceStatus() 非阻塞查詢。
- VK_NOT_READY 時跳過這次輸出，不重設未完成的 fence。
- ring index 繼續輪轉，讓後續輸出嘗試其他 slot。
- 增加 COMMAND_RING_BUSY 訊息。

這會以丟棄部分輸出換取不阻塞 worker。必須在實機觀察 busy skip 次數、呈現 FPS、input age 與畫面連續性。

### 3. JNI capability marker 不一致

Java 只有在 nativeVersion() 包含 capture-admission 時，才會呼叫 pushFrameLeasedWithHash()。JNI 原本匯出的版本字串缺少這個標記，即使 native 函式已存在，hashedLeaseSupported 仍會是 false。

結果是 Java 已經計算過 8x8 signature，native 卻可能再次對 AHardwareBuffer 執行 captureContentHash()。這可能引入不必要的 AHB lock / producer synchronization 工作。

**已改：** nativeVersion() 加入 capture-admission 標記，讓 Java 與 JNI 的能力協商一致。需在實機 log 確認 hashedLeaseSupported=true，並比較 capture callback 耗時。

## 暫時不改的同步路徑

### Producer fence 最多等待 75 ms

Direct AHB 路徑會呼叫 CapturedImageLease.awaitProducer(75)。這可能造成單次長等待，但它保護來源 buffer 不被 GPU 在 producer 尚未完成寫入時讀取。

不能為了追求低延遲直接移除。下一步先加上等待時間分布與 timeout 次數統計，再決定是否改為非阻塞 admission / drop-and-retry。

### ImageReader maxImages=8

Direct AHB 需要保留 Image lease 到 GPU 消費完成，因此 maxImages 比一般複製路徑大。過早降到 2 或 3 可能讓 acquireLatestImage() 因 outstanding image 太多而失敗。先量測 lease lifetime、backpressure 與 buffer starvation。

### WSI / SurfaceFlinger

程式會在支援時優先使用 MAILBOX，否則使用 FIFO。FIFO 可能因 SurfaceFlinger latch 而增加延遲；A55 是否支援並實際採用 MAILBOX，必須由 log 確認，不能由程式碼的 fallback 設定推斷。

## 建置驗證結果

GitHub Actions Run #9 已成功完成：
- NDK 27.0.12077973、CMake 3.22.1、JDK 17、Gradle 9.6.1。
- CMake 成功編譯 arm64-v8a 原生 Vulkan library。
- Gradle 成功完成 :app:assembleDebug。
- Debug APK artifact 已上傳：[Run #9](https://github.com/billaSDWQA/MingChao-FrameGen/actions/runs/51034316805)。

這是編譯驗證，不是 A55 裝置驗證。尚未在 SM-A5560 安裝或量測觸控到畫面的端到端延遲。

## 下一輪工作順序

1. 先讓 Android CMake/Gradle CI 成功，確認程式碼可編譯。
2. 在 A55 讀取 log，確認 queue=1 是否生效、direct AHB 是否啟用、WSI present mode 與 external semaphore 路徑。
3. 增加 producer fence wait histogram、queue wait、command-ring busy skip、WSI acquire/present timing。
4. 比較 queue=1、2、3 的 end-to-end latency 與掉幀。
5. 若 A55 direct AHB fence wait 常常接近 75 ms，再設計非阻塞 producer-fence admission。
6. 若 WSI FIFO 成為主要延遲來源，再評估 SurfaceControl/獨立 presenter；但不假設 Shizuku 擷取能讀到遊戲原始 Vulkan swapchain。

## 不可混淆的限制

- MediaProjection / ImageReader 是應用畫面擷取，不是遊戲 swapchain hook。
- Shizuku ScreenCapture / raw_cast 是系統合成畫面擷取，不會自動消除 SurfaceFlinger 延遲。
- 非 Root 一般 App 無法任意注入商業遊戲的 Vulkan process。
- 沒有實機時間戳與呈現量測，就不能宣稱延遲已降低。
