# 鳴潮補幀器 | MingChao-FrameGen

面向 Android 的即時遊戲補幀研究與實作，首要目標是《鳴潮》與 Samsung Galaxy A55 5G（SM-A5560、Exynos 1480 / Xclipse 530、Android 17 / One UI 9、非 Root）。

> **目前狀態：原始程式碼與參考專案已匯入；第一輪低延遲改造已提交；Android CMake/Gradle CI 已成功產出 arm64-v8a debug APK。Galaxy A55 實機延遲與穩定性尚未驗證。** 本專案不使用舊 APK 作為開發基礎。

## 原始碼基礎

- MotionStride 原始 Android 專案已匯入根目錄，作為可編譯、可修改的工作底稿。
- MotionStride 原始 README 保存在 docs/upstream/MOTIONSTRIDE_README.md。
- MotionStride 原始 GitHub Actions workflow 保存在 upstream/MotionStride/.github/，不會自動成為本倉庫可執行的 workflow。
- 三個參考專案完整保存在 third_party/，保留各自授權與來源版本。

## 低延遲目標

- 優先降低來源影格到螢幕呈現的端到端延遲，而不是只提高 HUD 顯示 FPS。
- 將擷取回呼、來源影格匯入、補幀工作與呈現工作解耦。
- 佇列以新鮮度優先：不讓過期影格排隊等候。
- 將 GPU fence 等待改為非阻塞檢查；資源仍在使用時跳過該次輸出，不讓渲染工作執行緒卡住數百毫秒。
- 分開量測遊戲來源 FPS、擷取回呼率、唯一來源影格、補幀數、實際呈現 FPS、影格年齡與 GPU/CPU 耗時。

## 第一輪已做的低延遲改造

1. 原生擷取待處理佇列從 3 格改為 1 格；這是等待中的來源佇列，不是 LSFG 用來計算運動的兩張歷史影格。
2. Vulkan command-ring 重用不再等待最多 500 ms；使用 vkGetFenceStatus 非阻塞檢查，若該槽仍在 GPU 使用中就略過這次輸出。
3. 加入 COMMAND_RING_BUSY 診斷訊息，避免只看 FPS 而不知道輸出被跳過。
4. 修正 JNI capability marker：Java 原本等待 nativeVersion() 含 capture-admission 才使用 pushFrameLeasedWithHash，但 native 版本字串漏掉該標記，導致額外 native AHB hash 路徑可能被使用；現在標記已對齊。
5. 加入靜態來源檢查，驗證佇列容量、hash admission 與非阻塞 fence 策略。

這些改動的目的是限制延遲累積，可能增加 GPU 忙碌時的丟幀；**尚未證明在 Xclipse 530 上一定更順或延遲一定下降**，需要先編譯，再做 A55 實測。

## 參考專案

- [ZeroFG Android](https://github.com/sos19941015/zeroFG-Andriod)：ImageReader/AHardwareBuffer、Vulkan 匯入、worker/presentation 分離與佇列管理。
- [Bloodframe](https://github.com/ducvd89/bloodframe)：Vulkan sync-file FD、輸入/輸出 fence 生命週期與非同步批次。
- [raw_cast](https://github.com/shiyori/raw_cast)：Shizuku/app_process 與 SurfaceControl/ScreenCapture 擷取實驗。

原始碼位置：
- MotionStride 工作底稿：根目錄 app/、lsfg-vk-android/、gradle/ 等。
- 參考程式碼：third_party/ZeroFG-Android/、third_party/Bloodframe/、third_party/raw_cast/。
- 固定來源版本：docs/SOURCE_SNAPSHOTS.md。

## 建置

需要 Android SDK 36、NDK 27.0.12077973、CMake 3.22.1、JDK 17。

Linux/macOS：
```bash
./gradlew :app:assembleDebug -PprismforgeNativeMode=cmake -PprismforgeDirectAhb=true
```

Windows：
```powershell
.\gradlew.bat :app:assembleDebug -PprismforgeNativeMode=cmake -PprismforgeDirectAhb=true
```

最近一次成功建置： [GitHub Actions Run #9](https://github.com/billaSDWQA/MingChao-FrameGen/actions/runs/51034316805)。該次 CMake/Gradle 建置成功並上傳 debug APK artifact。這只證明 arm64-v8a 原生程式與 APK 可編譯；不等於 A55 實機相容或低延遲已達標。

## 重要限制

- MediaProjection / ImageReader 取得的是 Android 提供的應用畫面緩衝區，不是遊戲原始 Vulkan swapchain。
- Shizuku / SurfaceControl 擷取的是系統合成畫面；它不是遊戲內部 hook，也不保證更低延遲。
- MotionStride direct AHB 路徑仍需要正確 producer fence 與 buffer lease；不能為了速度移除同步。
- Xclipse 530 的外部 semaphore、WSI present mode、AHB import 路徑都必須實機確認。
- 長時間表現受 GPU 預算、記憶體頻寬與熱管理限制；本專案不承諾固定 60/120 FPS。

## 授權

主程式以 MotionStride 的 GPL-3.0 授權為基礎，完整文字見根目錄 LICENSE。各元件仍依其原始授權條款分別管理，詳見 THIRD_PARTY_NOTICES.md、LICENSES/ 與 third_party/ 內的授權檔。不要把第三方目錄視為已全部整合進主程式。