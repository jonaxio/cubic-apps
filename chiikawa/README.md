# Chiikawa Desktop Pet

[简体中文](README.zh-CN.md)　·　**English**

[All apps](../README.md) · [↓ Download v1.5.0](dist/chiikawa-sd.zip?raw=true) · [SHA-256](dist/manifest.json) · [Build guide (Chinese)](docs/development.md)

Pick a companion for your HoloCubic. Usagi enjoys a meal, Hachiware plays guitar and Chiikawa has a snack. The clock in the upper right shows device time. The app runs offline and silently.

| Usagi | Hachiware | Chiikawa |
| :---: | :---: | :---: |
| ![Usagi](preview/clips/usagi-meal.gif) | ![Hachiware](preview/clips/hachiware-guitar.gif) | ![Chiikawa](preview/clips/chiikawa-feed.gif) |

## Get started

1. Extract [chiikawa-sd.zip](dist/chiikawa-sd.zip?raw=true) to the root of your SD card. Check for `/apps/chiikawa/main.lua`.
2. Rescan apps in the Launcher and open **chiikawa**. Usagi waves for about three seconds before the first signature action.
3. After 60 seconds without interaction, all three friends perform for 12 seconds. Your companion then returns. Press Home to exit.

![The trio playing together](preview/stills/hachiware-party.png)

## Settings on your phone or computer

Keep the app running and open **应用页面** for chiikawa in the device control panel. Alternatively, replace the placeholder in `http://DEVICE-IP/chiikawa/` with your device address. The page closes down when you exit the app.

**Switch languages** using **Page and pet language** at the top of the page. Select **English** or **简体中文**. The page changes immediately. Choose **Save settings** (保存设置) to update the pet and remember your choice after restart. Changing only the language keeps the current animation running.

| Setting | Default | Options or behavior |
| --- | --- | --- |
| Page and pet language | English | English or Simplified Chinese |
| Companion | Usagi | Usagi, Hachiware or Chiikawa |
| Quiet mode | Off | Pauses random actions and group play. Your pet rests again after manual interactions. |
| Caption bar | On | Hide captions and their background while keeping the clock and current action |
| Signature action interval | 30 s | 15–120 s |
| Automatic group play | On | Turn off for manual invitations only |
| Wait before group play | 60 s | 30–600 s |
| Group play duration | 12 s | 5–30 s |

Try **Signature action**, **Play together** or **Cuddle** without saving. Quiet mode blocks group play. The clock shows `--:--` when device time is unavailable.

[Mobile settings](preview/settings-mobile.png) · [Desktop settings](preview/settings-desktop.png) · [Captions off](preview/stills/hachiware-no-caption.png)

## Updates and previews

Replace all runtime files including `assets/`. Keep `settings.txt`, `pet.txt` and `quiet.txt`. A valid `settings.txt` takes precedence over older files.

Download the repository and open [preview/index.html](preview/index.html) locally for three companions and 30 scenes. Preview controls only affect the browser.

## Verification and credits

Web settings, interactions, the clock and preference restoration after restart were tested on device in v1.4.0. Language switching in v1.5.0 has passed desktop and browser checks and still needs device testing. Physical display quality, gesture mapping and frame rate still need verification.

This unofficial fan project is unaffiliated with the Chiikawa rights holders. The bundled Noto Sans CJK subset includes its [font license](package/font/OFL-NotoSansCJK.txt).
