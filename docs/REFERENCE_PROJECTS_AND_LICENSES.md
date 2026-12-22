# 參考專案與授權邊界

本倉庫已匯入 MotionStride 工作底稿，以及三個獨立保留的參考專案。**保留在 third_party/ 不代表已連結或整合進 Android 主程式。** 每次複製、連結或重新發布前，仍須依元件授權確認義務。

## MotionStride 原始 Android 專案

Source: https://github.com/Taveszfito/MotionStride

- 已匯入本倉庫根目錄，作為目前可修改的 Android 工作底稿。
- 上游 README 保存在 docs/upstream/MOTIONSTRIDE_README.md。
- 上游 workflow 原始檔保存在 upstream/MotionStride/.github/，避免被 GitHub 當成本專案自動執行的 workflow。
- 上游授權不是缺失：README 指向 LICENSES/LSFG_Android_App_LICENSE.txt，內容為 GNU GPL version 3。
- 主程式 GPL-3.0 授權全文已複製到根目錄 LICENSE；原始授權仍保留在 LICENSES/。
- lsfg-vk-android 子目錄含 MIT 授權的 framegen/Vulkan host 程式碼；DXBC、PE parse、Volk 等元件另有各自授權檔，必須保留。
- 上游版本 commit 記錄在 docs/SOURCE_SNAPSHOTS.md。

## ZeroFG Android

Source: https://github.com/sos19941015/zeroFG-Andriod

- 完整來源樹保存在 third_party/ZeroFG-Android/。
- 值得研究：ImageReader + AHardwareBuffer 擷取、Vulkan 匯入、獨立 worker/presentation thread、有界佇列、Shizuku/SurfaceControl 擷取。
- 風險：MediaProjection callback 率不等於遊戲 FPS；同步等待與緩衝區持有時間會造成 backpressure；Shizuku ScreenCapture 是系統合成畫面，不是遊戲原始 swapchain。
- 上游聲明 GPL-3.0；原始 LICENSE 與 attribution 檔保留在參考目錄。若將程式碼複製/連結到主程式，須再次審查 GPL 義務。

## Bloodframe

Source: https://github.com/ducvd89/bloodframe

- 完整來源樹保存在 third_party/Bloodframe/。
- 值得研究：AHardwareBuffer 與 Vulkan 外部同步、sync-file FD、輸入來源退休與輸出完成 fence 分離、多批次非同步生命週期。
- 不是可直接安裝的補幀 App，也不是 Vulkan layer；需要 host 整合。
- 核心程式碼標示 MIT；可選模型資產另有 CC BY-NC 4.0 限制。非商業模型資產不能當成 MIT 程式碼使用。
- 上游 LICENSE、模型資產聲明與子元件授權保留在參考目錄。

## raw_cast

Source: https://github.com/shiyori/raw_cast

- 完整來源樹保存在 third_party/raw_cast/。
- 值得研究：app_process / Shizuku Shell 身分下呼叫隱藏 ScreenCapture/SurfaceControl API、取得 ScreenshotHardwareBuffer。
- 主要是擷取、轉換與傳輸實驗，不是直接零拷貝 Vulkan 補幀輸入。
- 擷取的是系統合成畫面，不是遊戲原始 swapchain；Android 17 / One UI 9 / A55 相容性未驗證。
- 上游標示 AGPL-3.0-only；原始 LICENSE 保留。若複製、修改或提供網路服務/分發，須先審查 AGPL 義務。

## 本倉庫採用規則

- 根目錄主程式基於 MotionStride，GPL-3.0；完整文字見 LICENSE。
- third_party 下的參考專案作為獨立來源樹保留，尚未連結到主程式。
- 每個第三方元件都記錄來源 URL、固定 commit、授權、修改紀錄與使用位置。
- 不移除巢狀 LICENSE、NOTICE、copyright、attribution 或模型資產聲明。
- 不把 GPL/AGPL 元件整合後，假設它們可在忽略原授權的情況下重新發布。
- 不複製非商業授權模型資產到商業用途。

## 固定來源版本

請參考 docs/SOURCE_SNAPSHOTS.md。匯入時的上游 commit 用來追溯原始版本；後續更新參考專案必須另外記錄新 commit 與變更。
