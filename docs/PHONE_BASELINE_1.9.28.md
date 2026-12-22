# 手機基準 1.9.28：來源與雜湊驗證

- 裝置：Samsung Galaxy A55 5G，SM-A5560
- 套件：`com.prismforge.mobile`
- `versionName`: `1.9.28-async-producer-fence`
- `versionCode`: `48`
- 手機安裝 APK：5,362,445 bytes
- 手機 APK SHA-256：`CA6458C664D959DE8A5C754B66993C3C98AC70D23F52161B94AAEB689D5CC81A`
- 封存來源：`MotionStride-full-ARCHIVE-20261222`
- 封存來源建置 APK SHA-256：相同，`CA6458C664D959DE8A5C754B66993C3C98AC70D23F52161B94AAEB689D5CC81A`

兩個 APK 的 SHA-256 完全相同。APK 內 `liblsfg-android.so` 的雜湊亦與封存專案 CMake stripped native output 相符；不等於 `app/nativePrebuilt` 的舊版 native library。封存 `gradle.properties` 設定 `prismforgeNativeMode=cmake` 與 `prismforgeDirectAhb=true`，因此這才是手機 APK 的建置路徑。

本次同步以該封存專案作為 Android 主程式基線，保留原倉庫的 `third_party/`、`docs/`、`upstream/` 研究資料。第三方參考專案仍是快照，沒有宣稱已全部整合。
