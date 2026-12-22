# 鳴潮補幀器｜MotionStride 1.9.28 手機基準版

本倉庫已將 **Galaxy A55 實際安裝、並與電腦封存建置產物完成 SHA-256 驗證的 MotionStride 1.9.28** 設為主要原始碼基準。後續改動必須從這個版本出發；舊的 1.9.19 原始碼不再作為主線基礎。

## 手機版本身分

| 項目 | 值 |
|---|---|
| applicationId | `com.prismforge.mobile` |
| versionName | `1.9.28-async-producer-fence` |
| versionCode | `48` |
| ABI | `arm64-v8a` |
| minSdk / targetSdk | 34 / 36 |
| 基準 APK | `dist/MotionStride-1.9.28-async-producer-fence.apk` |
| SHA-256 | `CA6458C664D959DE8A5C754B66993C3C98AC70D23F52161B94AAEB689D5CC81A` |

手機 `base.apk` 與電腦封存專案 `MotionStride-full-ARCHIVE-20261222` 的 `app/build/outputs/apk/debug/app-debug.apk`，大小均為 5,362,445 bytes，SHA-256 完全相同。再比對 APK 內的 `liblsfg-android.so`，它對應封存專案的 CMake/NDK 編譯輸出，不是 `nativePrebuilt` 的舊版庫。這確認手機版本的來源與實際建置模式。

## 建置模式（重要）

**預設模式就是手機 1.9.28 基準：** `gradle.properties` 明確設定：

```properties
prismforgeNativeMode=cmake
prismforgeDirectAhb=true
```

Windows 建置：

```powershell
.\gradlew.bat :app:assembleDebug -PprismforgeNativeMode=cmake -PprismforgeDirectAhb=true
```

需要 JDK 17、Android SDK 36、NDK 27.0.12077973、CMake 3.22.1。CI 也使用相同參數。

**Prebuilt 是相容性回退，不是手機基準：**

```powershell
.\gradlew.bat :app:assembleDebug -PprismforgeNativeMode=prebuilt -PprismforgeDirectAhb=false
```

這會改用 `app/nativePrebuilt/arm64-v8a`，產物不應標記為手機上的 1.9.28 CMake 基準版。

## 主程式與研究資料

- `app/`、`lsfg-vk-android/`、`gradle/`、`tests/`、`tools/`：以已驗證的 1.9.28 對應封存原始專案覆蓋，作為主要可編譯程式碼。
- `dist/`：從手機拉取並驗證的 APK、SHA-256 記錄。
- `third_party/`：ZeroFG Android、Bloodframe、raw_cast 參考快照；保留為研究資料，不代表已完整移植進主流程。
- `docs/`、`upstream/`：保留原倉庫的架構審查、低延遲研究與來源快照。
- `.github/workflows/android-ci.yml`：驗證來源並建置手機基準模式。
- `.github/workflows/build-optimized-native.yml`：手動建置同一 CMake/direct-AHB 基準配置。

## 後續修改規則

1. 先檢查架構、執行緒、佇列、buffer lease、producer fence 與 Vulkan 同步生命週期，再動手改程式。
2. 區分遊戲來源 FPS、擷取 FPS、補幀輸出 FPS、frame age 與輸入到顯示延遲；HUD FPS 不等於端到端延遲。
3. 不可為了降低表面延遲而移除 producer fence、buffer lease 或必要的 GPU 同步。
4. 任何改動都要先通過 source checks，再建置；最後仍需在 A55/Xclipse 530 實機驗證穩定性與觸控延遲。
5. CI 成功只證明可編譯，不代表實機延遲、熱穩定性或 60 FPS 目標已達成。

## 參考專案

- [ZeroFG Android](https://github.com/sos19941015/zeroFG-Andriod)
- [Bloodframe](https://github.com/ducvd89/bloodframe)
- [raw_cast](https://github.com/shiyori/raw_cast)

第三方元件授權依各自授權檔及 `THIRD_PARTY_NOTICES.md` 為準。
