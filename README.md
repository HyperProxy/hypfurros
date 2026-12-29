<div align="center">

<img src="brand/furros-logo.png" alt="FurrOS" width="120" />

# FurrOS 1.0 Beta 4.7

**English** · [Deutsch](README.de.md) · [Polski](README.pl.md) · [Español](README.es.md)

</div>

FurrOS is a Linux distribution for x86_64 PCs. Boot the system in Live mode, check your hardware, and choose a desktop in the installer.


**Stable release of the FurrOS 1.0 beta branch** · [Changes in 4.7](https://github.com/FurrOS-linux/FurrOS/releases/tag/v1.0-beta.4.7) · [Installation and signature verification](INSTALL.md)

## Download FurrOS 1.0 Beta 4.7

[furros.xyz](https://furros.xyz/download.html?lang=en) · [furros.ru](https://furros.ru/download.html?lang=en) · [furros.online](https://furros.online/download.html?lang=en) · [status.furros.ru](https://status.furros.ru/)

- **[Arch Lite](https://furros.xyz/download.html?lang=en)** — network installation with a choice of desktop and applications. Requires a USB drive of 4 GB or larger.
- **[Arch Offline](https://furros.xyz/download.html?lang=en)** — installs Xfce and Firefox without a network connection. Requires a USB drive of 8 GB or larger.

Four kernels are available for new installations. Choose Linux, Zen, LTS, or CachyOS for normal booting. The others can be started from the bootloader menu.

### [FurrOS Downloader · Windows](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Downloader-4.7-1.2.0.exe)

Choose an image and a folder to save it in. Wait for the SHA-256 check to finish, then write the ISO to a USB drive. On compatible UEFI computers, you can try the experimental option to launch Live from an internal drive.

[SHA-256](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Downloader-4.7-1.2.0.exe.sha256) · [OpenPGP](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Downloader-4.7-1.2.0.exe.sig) · [SignPath](https://furros.xyz/code-signing.html)

The EXE has a SignPath test certificate. Windows may warn about an untrusted publisher. Verify the checksum and OpenPGP signature before running it.

## If FurrOS Arch is already installed

Make a backup. Boot into your regular system and verify the script's signature by following the [instructions](docs/4.7.md). This migration is not suitable for Ubuntu.

[FurrOS-Migrate-to-4.7.sh](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Migrate-to-4.7.sh) · [SHA-256](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Migrate-to-4.7.sh.sha256) · [OpenPGP](https://github.com/FurrOS-linux/FurrOS/releases/download/v1.0-beta.4.7/FurrOS-Migrate-to-4.7.sh.sig)

~~~bash
sudo bash ./FurrOS-Migrate-to-4.7.sh --check
~~~

If the check passes, run the command again without `--check`. The update keeps the installed kernels. In 4.7, regular updates are handled by `furros-update`.

---

Zapret2 and TG WS Proxy installation was added by [@lastzwein](https://github.com/lastzwein) in [PR #46](https://github.com/FurrOS-linux/FurrOS/pull/46).

For the [local linux-cachyos build](kernel/linux-cachyos/), we use the kernel, configuration, and PKGBUILD from the [CachyOS](https://github.com/CachyOS/linux-cachyos) project.

[furros.xyz](https://furros.xyz/) · [Telegram](https://t.me/FurrOS_Linux) · [Discord](https://discord.gg/ZA3GuBYKwG)

[FurrOS artists](https://furros.ru/artists.html?lang=en) · LapaLilPup · Typh · Ash · Dentola · cobac228_16982 · Chromeble2S

DMCA — [briancarter8653526@gmail.com](mailto:briancarter8653526@gmail.com) · [dmca@furros.ru](mailto:dmca@furros.ru)
