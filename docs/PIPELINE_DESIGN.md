# 擷取、同步、補幀與呈現管線設計

## 1. 目標資料流

```text
Game / composed display
        |
        v
Capture backend (replaceable)
        |
        v
AHardwareBuffer + timestamp + producer fence (if available)
        |
        v
Admission controller (freshness + bounded queue)
        |
        v
Vulkan import / wait producer synchronization
        |
        v
Frame-generation worker
        |
        v
Generated-frame queue (bounded, expiry-aware)
        |
        v
Presentation scheduler / display
```

這是目標架構，不代表目前已完成或已在 A55 上驗證。

## 2. 必須分開的計數器

每個 session 至少記錄：

- capture_callbacks：擷取回呼次數。
- unique_source_frames：去重後的來源影格數。
- accepted_source_frames：進入補幀管線的來源影格數。
- dropped_source_frames：來源影格丟棄數與原因。
- generated_frames：成功產生的中間影格數。
- presented_frames：實際提交呈現的影格數。
- expired_generated_frames：因過期而放棄的補幀數。
- input_age_ms：呈現時來源影格的年齡。
- capture_to_submit_ms：從可用來源影格到呈現提交的時間。
- queue_depth、GPU execution time、CPU scheduling time、thermal state。

ImageReader listener 可能按顯示更新節奏被喚醒；回呼次數不能直接代表遊戲 render FPS。

## 3. 擷取後端

### MediaProjection / ImageReader

優點：公開 Android API、相容路徑較明確。風險：VirtualDisplay/ImageReader 緩衝區排隊、格式轉換、回呼節奏與來源遊戲渲染節奏不同。必須限制 outstanding Images，及早 close Image，避免 callback 執行昂貴工作。

### Shizuku / SurfaceControl ScreenCapture 實驗後端

ZeroFG 與 raw_cast 展示了透過 Shizuku/app_process 反射呼叫隱藏 ScreenCapture/SurfaceControl API 的方法。這類方法擷取的是系統合成畫面，不是原始遊戲 Vulkan swapchain；還有隱藏 API、Binder 同步、硬體緩衝區傳遞與裝置版本相容性風險。

策略：作為可選實驗後端，啟動時檢查 API 能力；失敗即回退公開擷取後端。不可把「免 MediaProjection」等同「零延遲」或「零拷貝」。

## 4. 同步與緩衝區生命週期

- 若來源提供 producer fence，將其正確匯入 Vulkan 同步物件，等待來源寫入完成後才讀取。
- 明確記錄 FD 所有權、重複使用、close 時機與錯誤路徑。
- 分離 input-retirement fence 與 output-ready fence，不能用單一 fence 模糊表示所有工作完成。
- AHardwareBuffer 匯入後，確保其生命週期覆蓋 GPU 使用期間。
- 儘量將來源影格轉入自有 Vulkan 資源後，立即釋放 ImageReader Image/來源引用。
- 不在 UI thread 或 capture callback 中等待補幀完成。

## 5. 佇列與延遲策略

採用有界佇列並以「新鮮度」為核心：
- 來源佇列滿時，優先丟棄過期來源影格，而不是無限制排隊。
- 補幀結果若已錯過預定呈現時間，丟棄而非延後播放。
- 記錄每一次丟棄的原因；不可只記錄總 FPS。
- 佇列深度必須可觀測、可配置，並透過延遲/穩定性測試決定預設值。

## 6. A55 驗證矩陣

裝置目標：Samsung Galaxy A55 5G SM-A5560、Exynos 1480 / Xclipse 530、Android 17 / One UI 9、非 Root。

逐項測試：
1. MediaProjection callback / unique frame / accepted frame 的時間戳與頻率。
2. SurfaceControl 實驗後端可否呼叫、回傳耗時、Binder 耗時、影格新鮮度。
3. AHardwareBuffer Vulkan import 能力與格式支援。
4. producer fence 匯入成功率、等待時間與同步正確性。
5. 單影格處理時間、佇列深度、輸出過期率。
6. 30 分鐘持續負載下的 GPU/CPU/溫度/降頻與端到端延遲。

每次測試只改一組變因，保留原始 log 與設定快照。不得以主觀順滑感或 HUD FPS 單一數字判定成功。
