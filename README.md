<div align="center">

<img src="brand/furros-logo.png" alt="FurrOS" width="120" />

FurrOS 1.0 Beta 4.7

Русский · English · Deutsch · Polski · Español

</div>

FurrOS is a Linux distribution for x86_64 PCs. Boot the system in Live mode, check your hardware, and choose a desktop in the installer.

Stable release of the FurrOS 1.0 beta branch · Changes in 4.7 · Installation and signature verification

Download FurrOS 1.0 Beta 4.7

furros.xyz · furros.ru · furros.online · status.furros.ru

• Arch Lite — network installation with a choice of desktop and applications. Requires a USB drive of 4 GB or larger.
• Arch Offline — installs Xfce and Firefox without a network connection. Requires a USB drive of 8 GB or larger.

Four kernels are available for new installations. Choose Linux, Zen, LTS, or CachyOS for normal booting. The others can be started from the bootloader menu.

FurrOS Downloader · Windows

Choose an image and a folder to save it in. Wait for the SHA-256 check to finish, then write the ISO to a USB drive. On compatible UEFI computers, you can try the experimental option to launch Live from an internal drive.

SHA-256 · OpenPGP · SignPath

The EXE has a SignPath test certificate. Windows may warn about an untrusted publisher. Verify the checksum and OpenPGP signature before running it.

If FurrOS Arch is already installed

Make a backup. Boot into your regular system and verify the script's signature by following the instructions. This migration is not suitable for Ubuntu.

FurrOS-Migrate-to-4.7.sh · SHA-256 · OpenPGP

sudo bash ./FurrOS-Migrate-to-4.7.sh --check

If the check passes, run the command again without --check. The update keeps the installed kernels. In 4.7, regular updates are handled by furros-update.

Zapret2 and TG WS Proxy installation was added by @lastzwein in PR #46.

For the local linux-cachyos build, we use the kernel, configuration, and PKGBUILD from the CachyOS project.

furros.xyz · Telegram · Discord

FurrOS artists · LapaLilPup · Typh · Ash · Dentola · cobac228_16982 · Chromeble2S

DMCA — briancarter8653526@gmail.com · dmca@furros.ru