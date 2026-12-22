# 鳴潮補幀器 | MingChao-FrameGen

面向 Android 的即時遊戲補幀研究與實作專案，首要測試目標為《鳴潮》與 Samsung Galaxy A55 5G（SM-A5560、Android 17、One UI 9、非 Root）。

> **目前狀態：研究架構建立中，尚未有可安裝 APK。** 本倉庫不是舊 APK 的延續；舊 APK 已列為廢棄，不作為開發基礎。

## 目標

- 以低延遲方式擷取遊戲畫面並產生中間影格。
- 分開量測遊戲來源 FPS、擷取到達 FPS、唯一來源影格、補幀輸出 FPS、實際呈現 FPS。
- 量測端到端延遲、影格年齡、佇列深度、丟幀、GPU/CPU 時間及熱降頻。
- 在非 Root、Bootloader 鎖定的 Android 裝置上驗證可行方案。
- 對不支援或不穩定的擷取路徑安全回退，不以顯示 FPS 數字取代真實延遲測量。

## 研究基礎

本專案將三個公開專案作為**架構參考**，不代表已直接移植其程式碼：

1. [ZeroFG Android](https://github.com/sos19941015/zeroFG-Andriod) — ImageReader/AHardwareBuffer 擷取、Vulkan 匯入、工作佇列與呈現管線。
2. [Bloodframe](https://github.com/ducvd89/bloodframe) — Vulkan 外部同步 FD、輸入/輸出 fence 生命週期、非同步批次處理。
3. [raw_cast](https://github.com/shiyori/raw_cast) — 透過 Shizuku/app_process 使用 SurfaceControl/ScreenCapture 隱藏 API 的擷取實驗。

原始 MotionStride 專案：[Taveszfito/MotionStride](https://github.com/Taveszfito/MotionStride)。目前公開倉庫根目錄未找到 LICENSE；在確認授權或取得作者許可前，不複製其原始碼、不重新發布其程式碼。此處僅保留來源連結與技術評估。

## 核心架構原則

- **擷取與補幀解耦**：擷取回呼不得等待整個補幀/呈現流程。
- **同步優先於猜測**：能取得 producer fence 時，先等待正確的 GPU 同步；不可把 CPU 阻塞或固定 sleep 當成同步替代品。
- **有界佇列**：明確設定容量、丟棄策略與影格過期條件，避免延遲累積。
- **及早釋放來源緩衝區**：完成必要的 GPU 匯入/複製後，儘快釋放 ImageReader/AHardwareBuffer。
- **擷取後端可替換**：MediaProjection 與 Shizuku/SurfaceControl 實驗後端分離；隱藏 API 不可用時安全回退。
- **量測可驗證**：不得把 ImageReader 回呼頻率當成遊戲實際 FPS，也不得把補幀後的呈現 FPS 當成輸入延遲改善證據。

## 文件

- [整體管線設計與驗證計畫](docs/PIPELINE_DESIGN.md)
- [參考專案與授權邊界](docs/REFERENCE_PROJECTS_AND_LICENSES.md)

## 目前限制與待驗證項目

- Shizuku/SurfaceControl 擷取的是系統合成畫面，不是直接取得遊戲 Vulkan swapchain。
- Android 隱藏 API 在 Android 17 / One UI 9 / Xclipse 530 上的可用性與穩定性尚未驗證。
- Bloodframe 公開測試平台不包含 Xclipse 530；Samsung GPU 驅動相容性需要實機測試。
- 真正的引擎級時域補幀通常需要 motion vectors/depth 等資訊；對第三方遊戲只能採用可取得畫面的外部補幀方法，畫面瑕疵與延遲需實測。
- 本專案不承諾固定 60/120 FPS；長時間效能受 GPU 預算、記憶體頻寬與熱管理限制。

## 授權

本倉庫目前只包含本專案撰寫的研究文件。尚未選定本專案程式碼授權；在加入第三方程式碼前，必須先完成授權相容性審查。
