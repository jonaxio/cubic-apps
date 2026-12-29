# Little Ocean

[简体中文](README.zh-CN.md)　·　**English**

[All apps](../README.md) · [↓ Download v2.1.0](dist/aquarium-sd.zip?raw=true) · [SHA-256](dist/manifest.json) · [Build guide (Chinese)](docs/development.md)

Watch yellow tangs, clownfish, blue tangs and jellyfish glide over a coral reef. Playback starts automatically, runs offline and has no sound. Press Home to exit.

| On the reef | Shark visit |
| :---: | :---: |
| ![Reef](preview/reef.gif) | ![Shark](preview/shark.gif) |

## Install and watch

1. Extract [aquarium-sd.zip](dist/aquarium-sd.zip?raw=true) to the root of your SD card. Check for `/apps/aquarium/main.lua`.
2. Rescan apps in the Launcher and open **Little Ocean**. To update, overwrite matching files. Old individual fish GIFs can stay on the card.
3. The first shark arrives around 38 seconds after startup and stays for about 20 seconds. Expect another visit after 76–108 seconds of calm.

Download the repository and open [preview/index.html](preview/index.html) locally to play both 32-second clips from the install package.

## Startup log

Each launch refreshes `/apps/aquarium/startup.log`. Look for `Little Ocean 2.1.0` and `mode=ready`.

| Mode | Meaning |
| --- | --- |
| `starting` | Opening a scene or waiting for layout |
| `ready` | The decoder started, image dimensions passed and scene scheduling is active |
| `static` | Animation failed and the app is trying a still image |
| `error` | The still image failed or a delayed dimension check failed |

For `static` or `error`, read `detail` and check that `assets/` contains `reef.gif`, `shark.gif` and `poster.jpg`. To check the card without modifying it, mount it on your computer and run this command from the repository root with the correct mount path.

```sh
python3 aquarium/tools/check_install.py /path/to/SD_CARD
```

## Compatibility

Startup, scene changes, captured frames and all seven installed files were verified on firmware 1.208. Physical display quality, frame rate and long-term temperatures still need testing. See the [firmware notes (Chinese)](diagnostics/README.md) for GIF paths, decoder reuse and delayed layout checks.
