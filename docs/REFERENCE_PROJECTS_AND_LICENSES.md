# 參考專案與授權邊界

本文件整理架構借鑑方向。**目前沒有把以下專案的原始碼複製進本倉庫。** 引用公開專案不等於取得其程式碼再授權權利。

## ZeroFG Android

Source: https://github.com/sos19941015/zeroFG-Andriod

值得研究：
- ImageReader + AHardwareBuffer 擷取。
- Vulkan 匯入與獨立 worker/presentation thread。
- 有界輸入/輸出佇列與過期影格淘汰。
- Shizuku user service 與 SurfaceControl/ScreenCapture 隱藏 API 實驗。

風險/限制：
- MediaProjection listener 的 callback 速率不等於遊戲實際 FPS。
- 同步等待與緩衝區持有時間可能造成 backpressure。
- Shizuku ScreenCapture 取得的是系統合成畫面，不是遊戲原始 swapchain。
- 專案宣告 GPL-3.0；若要複製或連結其程式碼，需先評估 GPL 對整體分發方式的要求並保留相應聲明。

## Bloodframe

Source: https://github.com/ducvd89/bloodframe

值得研究：
- AHardwareBuffer 與 Vulkan 外部同步。
- sync-file FD / VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT。
- 輸入來源退休與輸出完成 fence 分離。
- 多批次非同步處理的生命週期管理。

風險/限制：
- 不是可直接安裝的補幀 App，也不是 Vulkan layer；需要 host 整合。
- 公開測試平台未證明 Xclipse 530 相容。
- 核心程式碼標示 MIT；可選模型資產另有 CC BY-NC 4.0 限制，不能把模型資產視為 MIT 授權。

## raw_cast

Source: https://github.com/shiyori/raw_cast

值得研究：
- app_process / Shizuku Shell 身分下反射呼叫隱藏 ScreenCapture/SurfaceControl API。
- 取得 ScreenshotHardwareBuffer / HardwareBuffer 的路徑。
- 用於比較擷取耗時與資料傳遞成本的實驗方法。

風險/限制：
- 主要示範擷取後轉換/傳輸，不是直接零拷貝 Vulkan 補幀輸入。
- 擷取的是合成畫面，不是遊戲原始 swapchain。
- Android 17 / One UI 9 / A55 相容性未驗證。
- 專案標示 AGPL-3.0-only；若要複製、修改或提供網路服務/分發，需先審查 AGPL 義務。

## MotionStride 原始專案

Source: https://github.com/Taveszfito/MotionStride

已確認 README 描述其 Android app-only capture、ImageReader/AHardwareBuffer、ARM64 Vulkan/LSFG 與 overlay 流程。檢查根目錄時未找到 LICENSE 檔。未找到授權時，預設不能把公開原始碼直接複製到另一個倉庫、修改後再發布。

下一步：
1. 確認該倉庫是否在其他位置提供授權條款。
2. 若沒有，向作者取得明確書面許可，或等待作者添加明確授權。
3. 在完成前，本專案只保留來源連結與獨立撰寫的技術設計，不複製其原始碼。

## 本專案採用規則

- 每個第三方元件都記錄來源 URL、固定 commit、授權、修改紀錄與使用位置。
- 不把 GPL/AGPL 程式碼與其他程式碼混合後忽略其授權義務。
- 不複製非商業授權模型資產到商業用途。
- 在本專案自身授權尚未選定前，不宣稱整個倉庫採用某一個開源授權。
