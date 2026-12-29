# ![HoloCubic Apps](docs/banner.svg)

[简体中文](README.zh-CN.md)　·　**English**　 / 　[Install](#install-from-an-sd-card)　·　[Contribute](CONTRIBUTING.md)

Turn your HoloCubic into a reef aquarium or share your desk with a little companion. Both apps run offline and silently from an SD card.

Designed for **ESP32-S3 HoloCubic devices with Lua and LVGL app support**, using a 320×240 landscape layout. You can install either app without building or flashing firmware. The source includes examples of animation playback, custom fonts, browser controls and SD card packaging.

## Choose an app

| [Little Ocean](aquarium/README.md) | [Chiikawa Desktop Pet](chiikawa/README.md) |
| :---: | :---: |
| ![Fish and jellyfish over a coral reef](aquarium/preview/reef.gif) | ![Hachiware plays guitar with Usagi and Chiikawa](chiikawa/preview/clips/hachiware-party.gif) |
| Watch reef fish and jellyfish drift by. Look out for the shark. | A bilingual companion with a clock, group play and web settings. |
| [↓ Download v2.1.0 · 1.41 MiB](aquarium/dist/aquarium-sd.zip?raw=true) · [Guide](aquarium/README.md) | [↓ Download v1.5.0 · 198 KiB](chiikawa/dist/chiikawa-sd.zip?raw=true) · [Guide](chiikawa/README.md) |

To explore more scenes, download the repository and open the [aquarium preview](aquarium/preview/index.html) or [pet preview](chiikawa/preview/index.html) locally in your browser. Keep each `preview/` directory intact.

## Install from an SD card

1. Extract the app ZIP to the **root of your SD card**. To install both apps, merge their `apps/` folders.
2. Check for `/apps/aquarium/main.lua` or `/apps/chiikawa/main.lua`. An extra folder named after the ZIP or `package/` may prevent discovery.
3. Insert the card, rescan apps in the Launcher and open the app. Press Home to exit.

**Updating?** Replace the app files and keep the pet’s `settings.txt`, `pet.txt` and `quiet.txt`. For a manual install, copy the contents of the app’s `package/` to `/apps/<app-id>/`.

## Compatibility

- **Little Ocean** has been tested on firmware 1.208 for startup, scene changes and captured frames. If the image stays still, [check the startup log](aquarium/README.md#startup-log).
- **Chiikawa** defaults to English. Switch to Simplified Chinese in [web settings](chiikawa/README.md#settings-on-your-phone-or-computer). Browser controls require a connection to the device while the app is running.
- The layout targets 320×240. Physical display quality, frame rate and the pet’s gesture mapping still need hands-on verification.

## Development

Each app has its own `package/main.lua` entry point and a `dist/` folder with the ZIP and SHA-256 manifest. See [Contributing](CONTRIBUTING.md) for the directory layout and test commands.

[Ocean build guide (Chinese)](aquarium/docs/development.md) · [Pet build guide (Chinese)](chiikawa/docs/development.md) · [Upstream app documentation](https://github.com/clocteck/holocubic-apps)

## Credits

This independent community project is unaffiliated with HoloCubic or the Chiikawa rights holders. The pet features fan art. Check permissions separately before reusing characters or artwork. The bundled Noto Sans CJK subset uses the [SIL Open Font License](chiikawa/package/font/OFL-NotoSansCJK.txt).
