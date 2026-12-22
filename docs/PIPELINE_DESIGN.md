# 擷取、同步、補幀與呈現管線設計

## 1. 目前實際資料流

目前 MotionStride 工作底稿使用：

```text
Selected-app MediaProjection
        |
        v
ImageReader RGBA_8888 / acquireLatestImage
        |
        v
Java 8x8 luma signature + CaptureCadence
        |
        v
JNI pushFrame / bounded native admission queue
        |
        v
AHardwareBuffer import / producer fence check
        |
        v
LSFG Vulkan worker + two historical input slots
        |
        v
Generated AHardwareBuffer
        |
        v
Vulkan WSI blit / asynchronous present thread (when available)
        |
        v
Accessibility overlay Surface
```

這是已匯入的程式碼架構，不代表已在 Galaxy A55 上成功建置或驗證。

## 2. 已確認的擷取行為

- Java 使用 ImageReader RGBA_8888，呼叫 acquireLatestImage()，避免把舊 Image 排成長隊。
- direct AHB 實驗開啟時，ImageReader maxImages 設為 8；一般複製路徑為 2。
- CaptureCadence 透過 8x8 luma signature 去除重複畫面，並對唯一影格時間戳做 cadence conditioning。
- pushFrame 將 AHardwareBuffer 與時間戳送入 native pending queue。
- native queue 滿時丟棄最舊 pending frame；worker 也會在過期 backlog 時優先保留最新來源。
- direct AHB 需要 image lease、producer fence 與 external sync 條件；不符合條件時回退複製路徑。
- WSI 可用時優先選 MAILBOX，否則使用 FIFO；有獨立 present queue 時使用非同步 present thread。

注意：ImageReader callback 次數不是遊戲真實 render FPS。hash 去重後的唯一來源影格才是較合理的輸入統計。

## 3. 第一輪低延遲修改

### Pending capture queue = 1

原本 Java 在初始化時要求 queue=3，native 也將最小值限制為 3。這個 queue 是「等待 worker 處理的來源影格」，不是 LSFG 的兩張時間歷史影格。

現在改成 queue=1：
- 只保留一張等待處理的最新來源影格。
- worker 忙碌時以新影格替換舊影格。
- 減少短暫 GPU/CPU 忙碌後播放過期畫面的可能性。
- 代價是忙碌時可能丟掉更多來源影格；這是低延遲與完整吞吐量之間的取捨。

### Vulkan command-ring 非阻塞檢查

原本 acquireCommandRing() 對已提交的 ring slot 使用最多 500 ms 的 vkWaitForFences()。若 GPU 暫時落後，render worker 可能被阻塞，讓擷取端繼續累積新畫面。

現在改成：
- 使用 vkGetFenceStatus() 非阻塞檢查。
- fence 尚未完成時，略過這次輸出，不重設仍在使用中的 fence。
- ring index 繼續輪轉，讓後續輸出嘗試使用其他 slot。
- 記錄 COMMAND_RING_BUSY，統計並辨識輸出因 GPU 忙碌而跳過的情況。

這項改動會用丟幀換取不累積陳舊輸出；是否能降低 A55 的實際觸控到畫面延遲，仍需實測。

## 4. 仍需量測的潛在延遲點

- Direct AHB 的 producer fence 目前可能等待最多 75 ms。這是同步正確性保護，不可直接刪除；應先記錄實際等待分布，再決定是否改成非阻塞 admission。
- ImageReader direct lease 最多保留 8 個 Image slot。降低 maxImages 可能降低 BufferQueue 壓力，但也可能造成 acquireLatestImage 失敗；先量測 lease lifetime 與 backpressure。
- WSI 若無 MAILBOX，FIFO 可能受 SurfaceFlinger latch/backpressure 影響。
- vkAcquireNextImageKHR 在暫時沒有可用 image 時，最多會輪詢一個 refresh period。
- 外部 semaphore 不支援時會走保守同步回退；需在 A55 log 中確認實際使用路徑。
- Accessibility overlay 與系統合成仍增加一段顯示路徑；非 Root 一般 App 無法任意讀取另一個商業遊戲的原始 Vulkan swapchain。

## 5. 必須分開的計數器

每個 session 至少記錄：

- capture_callbacks：擷取回呼次數。
- unique_source_frames：去重後的來源影格數。
- accepted_source_frames：進入補幀管線的來源影格數。
- dropped_source_frames：來源影格丟棄數與原因。
- generated_frames：成功產生的中間影格數。
- presented_frames：實際提交呈現的影格數。
- expired_generated_frames：因過期而放棄的補幀數。
- input_age_ms：呈現時來源影格的年齡。
- capture_to_submit_ms：來源影格到呈現提交的時間。
- queue_depth、GPU execution time、CPU scheduling time、producer-fence wait、WSI acquire/present wait、thermal state。

不得把 ImageReader callback 率當成遊戲 FPS，也不得把補幀後的呈現 FPS 當成輸入延遲改善證據。

## 6. A55 驗證矩陣

裝置目標：Samsung Galaxy A55 5G SM-A5560、Exynos 1480 / Xclipse 530、Android 17 / One UI 9、非 Root。

逐項測試：
1. MediaProjection callback / unique frame / accepted frame 的時間戳與頻率。
2. direct AHB 是否真的啟用、producer fence 等待分布與 lease backpressure。
3. Vulkan external semaphore FD import/export 成功率。
4. WSI 是否可用、實際 present mode、acquire wait 與 present wait。
5. command-ring busy skip 次數、輸出丟幀與 input age。
6. queue=1 與 queue=2/3 A/B 比較：端到端延遲、穩定性與來源影格丟棄率。
7. 30 分鐘持續負載下 GPU/CPU/溫度/降頻與端到端延遲。

每次測試只改一組變因，保留原始 log 與設定快照。不得以主觀順滑感或 HUD FPS 單一數字判定成功。
