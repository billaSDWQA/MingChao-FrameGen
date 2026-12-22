# 第二輪延遲架構審查（2026-12-22）

> 本節以目前 `main` 的手機基準 1.9.28 原始碼為準。下方「第一輪」是歷史審查紀錄，其中部分描述已與目前原始碼不一致，不能當成現況證據。

## 已確認的架構問題

### 1. WSI admission 錯把擷取佇列深度當成呈現佇列容量

目前 MotionStride 固定 `g.multiplier=1`，代表每組來源影格產生一張插值影格，再送出一張真實影格；2x 輸出一組需要兩個 WSI 工作。可是 `blitOutputToSwapchain()` 原本直接以 `g.queueDepth` 計算 `presentOutstanding` 上限，而擷取佇列預設是 1。

專用 present thread 會先取走工作，再依輸出節奏 `sleep_until()`。在第一張工作仍佔用 outstanding 時，第二張工作可能在 2 ms admission timeout 後被拒絕，觸發同步回退。這是程式結構可重現的容量矛盾，並非 GPU 算力推測。

**本分支已改：**
- `wsiAdmissionLimit()` 新增 `framesPerInputPair` 參數。
- WSI 容量至少滿足每組輸出數量，但仍保留一張 swapchain image 給 compositor/recovery。
- 擷取佇列深度維持 1，不把舊來源畫面堆積起來。
- 單元測試加入 imageCount=5/3/2 與 capture queue=1 的 pair-capacity 案例。

若 swapchain 只有兩張圖，仍只能安全准入一張；這種情況無法保證整組 2x 輸出，需要實機檢查 swapchain image count 與 present mode。

### 2. Command-ring 仍可能阻塞 render worker 500 ms

舊審查文字曾記載 `acquireCommandRing()` 已改成非阻塞，但目前 1.9.28 的實際 `main` 程式碼仍使用 `vkWaitForFences(..., 500 ms)`。文件與程式碼有漂移。

**本分支已改：**
- 改用 `vkGetFenceStatus()`。
- `VK_NOT_READY` 時不重設未完成 fence，直接略過該次輸出。
- ring index 繼續輪轉，後續輸出可嘗試其他 slot。
- 保留 deferred semaphore / direct AHB source 的既有退休機制；slot 只有在 fence 完成後才會被重用。

這是 freshness-first 的降阻塞策略，代價是 GPU 忙碌時會掉輸出。必須用 A55 實機觀察 busy skip、posted FPS、畫面連續性。

### 3. 目前的 latency 欄位不是實際顯示延遲

原本 `captureToDisplayNs` 在 `blitOutputToWindow()` 返回時取樣。非同步 WSI 路徑可能只代表工作已提交/排入呈現佇列，不代表 SurfaceFlinger 已 latch，更不代表像素已發光。

**本分支已改：**
- 將內部統計名稱改為 `captureToSubmitNs`。
- 日誌欄位改成 `captureToSubmit`，避免把提交延遲誤報成端到端顯示延遲。
- `ASYNC_PRESENT_TIMING` 新增 queueAvg/queueMax、paceAvg/paceMax、callAvg/callMax，分開呈現排隊、刻意節奏等待、`vkQueuePresentKHR()` CPU 呼叫耗時。

仍未包含 GPU 實際完成、SurfaceFlinger latch、display present fence 或觸控到光子的延遲。這些要用 Perfetto FrameTimeline / SurfaceFlinger trace 或外部高速攝影驗證。

## 三個參考專案的可借鑑部分

### ZeroFG Android
- 可借鑑：ImageReader/AHardwareBuffer 擷取、獨立 worker 與 presenter、有限佇列、capture lease 生命周期。
- 不照搬：其 command-ring 仍有 fence blocking；Shizuku/SurfaceControl 擷取也不是遊戲原始 Vulkan swapchain。

### Bloodframe
- 可借鑑：輸入 producer fence 與輸出完成 fence 分離、SYNC_FD 外部同步、AHB 來源退休時機。
- MotionStride 1.9.28 已有 producer sync-file FD 直交 framegen、輸出 semaphore FD 回交 WSI 的路徑；本輪不重寫這套正確的 buffer lifetime 基礎，只修正上層 admission 與等待策略。
- 只採用設計概念，未複製 Bloodframe 程式碼或模型資產。

### raw_cast
- 可借鑑：Shizuku shell 身分呼叫隱藏 ScreenCapture/SurfaceControl API、取得 ScreenshotHardwareBuffer 的實驗路線。
- 不照搬為主輸入：它擷取的是系統合成畫面，仍經過 SurfaceFlinger；不能因為換成 raw_cast 就推論遊戲畫面更早到達，也不能直接讀取遊戲原始 swapchain。
- AGPL-3.0-only，未複製其程式碼。

## 目前仍未被實機證明的項目

- A55 實際建立的 swapchain image count、present mode、是否真的使用 dedicated present queue。
- 2 ms admission miss 的實際頻率；本輪的程式結構分析指出風險，但尚未取得當前遊戲 session 的有效日誌。
- producer fence FD 等待、framegen GPU 執行、輸出 blit、SurfaceFlinger latch 各自耗時。
- MediaProjection 擷取的是系統提供的 app-only virtual display 畫面，不是遊戲內部 swapchain。即使 Vulkan/WSI 部分做到零 CPU copy，仍有擷取與獨立 overlay 合成的固定成本。

## 本輪驗證

- `:app:externalNativeBuildDebug`：成功，arm64-v8a CMake/Vulkan 原生程式編譯通過。
- `tests/output_pacing_policy_test.cpp`：以 NDK 編譯為 arm64 Android 測試程式，透過 ADB 在 SM-A5560 執行，結果 `POLICY_TEST_PASS`。
- 尚未安裝本分支 APK，也尚未完成遊戲中的端到端 latency A/B。編譯與政策單元測試通過，不等於實機延遲已降低。

---
# 第一輪延遲程式碼審查（歷史紀錄）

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
