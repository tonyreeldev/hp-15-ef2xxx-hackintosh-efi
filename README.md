# OpenCore EFI for the HP 15-ef2xxx (Ryzen 7 5700U), macOS Tahoe

**English** | [Español](README.es.md) | [Changes](CHANGELOG.md)

This is the EFI I use on my laptop, without my serial numbers. One command downloads every component from its author, checks it and creates new serial numbers for you.

## Is it for your laptop?

It is made for this hardware:

| Part | Mine |
|---|---|
| Laptop | HP 15-ef2xxx, board `887A` |
| Processor | Ryzen 7 5700U (8 cores), integrated Radeon `1002:164C` |
| Wi-Fi and Bluetooth | Realtek RTL8852AE (`10EC:A85A`, `0BDA:385A`) |
| Audio | Realtek ALC236 |
| macOS | Tahoe 26.7.5, OpenCore 1.0.9 |

**On other hardware, do not use it as it is.** The core count, USB map, ACPI files and audio layout belong to this laptop. Use it as a reference, or create your own EFI with [OpCore Simplify](https://github.com/lzhoang2801/OpCore-Simplify).

## What works

| Works | Does not work | Not tested |
|---|---|---|
| Graphics (Metal 3), brightness | Sleep: it never wakes up | SD card reader |
| Wi-Fi, Bluetooth | AirDrop | |
| Speakers, headphones, headset microphone | Battery time remaining | |
| Camera, keyboard, touchpad | | |
| HDMI video and sound (4K 60 Hz on a TV, mirrored and extended) | | |
| The three USB ports (two USB-A, one USB-C) at 5 Gb/s | | |
| USB network adapter (Realtek RTL8153, 1 Gb/s) | | |

The internal microphone also works, but its driver is installed in macOS, not in the EFI: see the [audio guide](https://github.com/tonyreeldev/ryzen-5700u-hackintosh-graphics/blob/main/AUDIO.md).

## Create your EFI

You need Python 3.8 or later on Windows, macOS or Linux. I have only run the script on macOS.

1. Download this repository: **Code → Download ZIP**, and unzip it.
2. Open a terminal in that folder and run `python3 build_efi.py` (on Windows, `py build_efi.py`).
3. Your EFI will be in `output/EFI`.
4. Copy that `EFI` folder to the EFI partition of a **USB drive** and test it from there. Turn off Secure Boot in the BIOS.
5. Copy it to your internal disk only after it works. Keep a copy of the EFI you had.

The script does not write to any disk's EFI partition.

## Serial numbers

The script creates them with `macserial`, the tool included with OpenCore: serial number, board serial, UUID and ROM. They are new every time you run it, so **run it once and keep the result**. If you update your EFI later, copy your numbers from the old `config.plist` (`PlatformInfo → Generic`).

Before signing in to iCloud, enter the serial number on [Apple's coverage page](https://checkcoverage.apple.com). If it belongs to a real Mac, create another one. Generated numbers do not guarantee that iMessage or FaceTime will work.

Do not publish your `output` folder: it contains your numbers.

## After installing macOS

Apply the two graphics settings in my [graphics guide](https://github.com/tonyreeldev/ryzen-5700u-hackintosh-graphics#two-settings-i-still-use). Without them I had hangs with video.

## Good to know

- **Security:** this EFI partly disables System Integrity Protection (`csr-active-config` `030A0000`) and uses AMFIPass. The drivers need it.
- **Boot menu:** it uses OpenCore's plain text menu. My laptop has a theme, and that is the only change besides the serial numbers. I have not booted this exact package.
- **Wi-Fi:** AirPort_RTW89 0.8.0 hangs macOS on this card when it tries to start AirDrop. The script changes 6 bytes to prevent that.
- **USB network adapters:** the Wi-Fi driver needs an older `IOSkywalkFamily`, and Apple's driver for these adapters crashes with it. `ECM-Override`, from OpenCore Legacy Patcher, makes macOS use the older driver. On AMD, macOS 26 can then panic with `now >= *pkt_enq_time` when sending data, so I also added a kernel patch, based on [thanhnndev's](https://github.com/thanhnndev/ga403wm-hackintosh). My version uses a longer pattern because the original matches two places in the 26.7.5 kernel. I measured 950–980 Mb/s downloading, but I have only tested it for a short time and the adapter shows errors when uploading. After a macOS update, test the adapter again before relying on it.
- **Exact files:** `sources.json` lists every download and its SHA-256. The script stops if a file is not the one I tested.

## Thanks

Acidanthera, Dortania, AMD OSX, ChefKiss, steve12311, FranciumOS, Nguyen12345tt, VoodooI2C, USBToolBox, RattletraPM, 1Revenger1, thanhnndev and lzhoang2801. Each component keeps its own license. My script and notes use the [BSD 3-Clause license](LICENSE).

Not affiliated with Apple or HP. Use it at your own risk.
