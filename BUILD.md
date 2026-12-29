# Building FurrOS from source

[Building the installer, Windows downloader and packages separately](docs/component-releases.md)

Run the build on Arch Linux x86‑64 from a verified copy of the source, in a dedicated build environment. The ISO output directory must be empty. For a local build, do not load release settings from `.env`.

```bash
sudo pacman -Syu --needed archiso base-devel gnupg python gettext git rust python-fonttools libisoburn squashfs-tools \
  curl bc binutils cpio glibc libelf libgcc openssl pahole perl rust-bindgen rust-src tar xxhash xz zlib zstd \
  libx11 libxext libglvnd libxcursor libxxf86vm libxft libxinerama libxi \
  libxmu libxrandr libxtst libxrender libxpresent libxss libxt
export FURROS_CACHYOS_DIR="$PWD/../cachy-pair"
bash tools/build_cachyos.sh "$FURROS_CACHYOS_DIR"
sudo --preserve-env=FURROS_CACHYOS_DIR bash tools/build.sh "$PWD" "$PWD/../out"
```

Install the X11 libraries even on a server without a graphical environment. When Control Center is built, the `x11-dl` library writes paths from `pkg-config` into the executable. To match the signed package, every path must point to `/usr/lib`. The build checks this before starting Cargo.

New Arch 4.7 installations need Linux, Zen, LTS and [CachyOS](kernel/linux-cachyos/). The first three kernels come from a single Arch snapshot. Build the CachyOS kernel and its headers once, as a regular user, into a new directory on a disk with enough room to unpack and compile the source. Running `bash tools/build_cachyos.sh --verify-source` checks the source and its signature separately. Set the cache directory with `FURROS_CACHYOS_SOURCES`.

Pass the same `FURROS_CACHYOS_DIR` for Lite and Offline. When reusing a finished kernel pair, check it with `python3 -I tools/cachyos_packages.py "$FURROS_CACHYOS_DIR"`. A separate kernel directory is not needed when building from an already signed `FURROS_SIGNED_REPO_DIR`.

The Lite ISO is built by default. For an image that includes the Xfce and Firefox packages and installs without internet, run `sudo env FURROS_CACHYOS_DIR="$FURROS_CACHYOS_DIR" FURROS_ISO_EDITION=offline bash tools/build.sh "$PWD" "$PWD/../out-offline"`. The name of this ISO starts with `furros-offline-`.

For local installation, the builder creates a separate GnuPG key, signs the FurrOS packages and both indexes, then deletes the private key. The ISO keeps the public key, its fingerprint and the signed repository. After packing, the builder compares them with the verified files.

`makepkg` runs as the `builder` user or, if there is none, as the user who invoked `sudo`. When started directly as root without `builder`, the builder uses `nobody` in a separate IPC namespace. You can explicitly choose an unprivileged account with `FURROS_BUILD_USER`.

A local image is meant for testing. Updates from the FurrOS repository are disabled, and Arch packages in Lite are downloaded from the network. For a release, use the project keys and the instructions below.

If an old self-built image stops with `missing pinned fingerprint`, rebuild the ISO and write the installation media again. During preparation the installer reads `/usr/share/furros/repo/furros.fingerprint`. The fingerprint must match the certificate and signatures of that exact build. You can check the set in Live without touching any disks with this command

```bash
/usr/lib/furros/installer/furros-installer-backend --verify-repository /usr/share/furros/repo
```

### Installer 4.7 and Control Center

Both Live systems run a shared Rust interface and a separate installation backend. The code is in `src/installer/ui` and `src/installer/rust`. Control Center is built from the same Cargo project as the interface and ships in the `furros-branding` package. Check who owns `/usr/local/bin/furros-control-center` on an installed system with `pacman -Qo` or `dpkg -S`.

Building Ubuntu requires a separate Ubuntu 26.04 machine. Environment setup, packages and build parameters are described in [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml). The working example below runs from the project root in a disposable VM. Set `FURROS_WORK` to a path outside the checkout and `SOURCE_DATE_EPOCH` in UTC seconds.

~~~bash
sudo env FURROS_WORK="$FURROS_WORK" SOURCE_DATE_EPOCH="$SOURCE_DATE_EPOCH" bash ubuntu/build.sh
~~~

For the dark Xfce theme, the [stage-xfce-theme.sh](ubuntu/stage-xfce-theme.sh) script fetches `adw-gtk3v6.5.tar.xz` and checks the SHA-256 of the archive and of `gtk.css`. To take the theme from a local cache, use `sudo env` to pass `FURROS_XFCE_THEME_ARCHIVE` with the absolute path to that archive. The checks still run. The license and a link to the source stay in the image along with the theme.

Source checks on Linux require Rust, Python 3.11 or newer with the test dependencies, and Node.js.

~~~bash
cargo test --locked --manifest-path src/installer/ui/Cargo.toml
cargo test --locked --manifest-path src/installer/rust/Cargo.toml
cargo build --locked --manifest-path src/installer/rust/Cargo.toml
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tools
PYTHONPATH=tools/furros_data python3 -m unittest discover -s tools/migration
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s src/downloader/tests
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s src/update-center
node tools/test_academy.js
~~~

### Windows downloader

The Windows build is FurrOS Downloader with Arch Lite and Arch Offline from the stable 1.0 Beta 4.7 release. Set `$bundle` to the directory containing the verified template and `$out` to a new directory outside the repository.

- The [arch.efi](https://furros.xyz/downloads/releases/v1.0-beta.4.7/arch.efi) template. Its expected SHA-256 is listed in the [build workflow](.github/workflows/downloader.yml).
- Versions, sizes and checksums of the ISOs and their parts come from `tools/images-1.0-beta.4.7.json` in the verified source tree.

~~~powershell
python -m pip install --only-binary=:all: -r src/downloader/requirements-build.txt
./tools/build-preview.ps1 -Output $out -LiveBundle $bundle -PublicChannel -CombinedChannels -UseReleaseManifest
~~~

This command creates a local EXE without a Windows signature. To test new images before the manifest is approved, put both ISOs with their `.sha256` files in `$bundle` and remove `-UseReleaseManifest`. In this mode the program calculates sizes and checksums from the local images.

Test the selection of each ISO, interrupting and resuming a download, an unavailable mirror and [starting Live without a USB drive](docs/windows-live-qa.md). The checksum of the whole ISO and the checksums of the parts must be verified independently. Arch parts use the `.partN` suffix. [4.7 file list and verification procedure](docs/4.7.md).

### Preparing a release

Update `VERSION` before a release. The builder writes this number into the image, and the installer shows it in the sidebar. You can override the number for a single build with the `FURROS_BUILD_VERSION` variable.

To build and test the single script for migrating to 4.7, follow the [migrator instructions](tools/migration/README.md).

The base image uses Arch mirrors, resources from the checkout, systemd‑boot for live UEFI and GRUB for the installed system. This build does not need the release key or any unavailable external videos, cursors and binary packages. The [linux-cachyos kernel](kernel/linux-cachyos/), the proprietary driver for older NVIDIA cards, FurrBoot and the video wallpapers from earlier builds require separate inputs. The installer reports any unavailable options.

For video wallpapers, set `FURROS_WALLPAPERS_DIR` for the builder to a directory with `anim-*.mp4` and `anim-*.png` pairs that you are allowed to redistribute. The ISO will contain the still frames and a manifest with the size and SHA‑256 of each video. For a release, put the same MP4 files under their original names in the GitHub Release `v<version>` and in the `/downloads/wallpapers/v<version>` directory on the `furros.xyz`, `furros.online` and `furros.ru` mirrors. You can set a different, space-separated list of base HTTPS addresses in `FURROS_WALLPAPER_MIRRORS`. The installer downloads the selected clip and keeps the still frame if that fails.

To build a complete signed Arch repository, set `FURROS_WALLPAPER_PLAYERS_DIR` to the absolute path of the live wallpaper players directory. It must contain freshly built `mpvpaper`, `xwinwrap-git` and `plasma6-wallpapers-smart-video-wallpaper-reborn` packages. Pass the same wallpaper set and the same mirror list when preparing the packages and the final ISO.

You can build the NVIDIA 580xx set on Arch x86_64 as a regular user with `base-devel` and `git` installed:

```bash
bash tools/build_nvidia_580.sh "$PWD/out-nvidia-580"
export FURROS_NVIDIA_580_DIR="$PWD/out-nvidia-580"
```

The script builds `nvidia-580xx-dkms`, `nvidia-580xx-utils` and `lib32-nvidia-580xx-utils` from pinned AUR revisions. Pass `FURROS_NVIDIA_580_DIR` when preparing the packages and sign the archives with the repository key. Include all three packages in the signed set for Offline. For Lite, create a separate signed index without them and publish the complete set on the package mirrors. Lite downloads the driver from a mirror, while Offline uses the bundled packages and DKMS dependencies. Before publishing, test building the module and booting on a supported card.

The `Build FurrOS ISO` workflow uses an Arch image pinned by digest and a dated package snapshot. It publishes a verification artifact with the ISO, SHA‑256, the list of input files and the tool versions. The `compare_rebuild` option runs two builds from the same source commit and compares their hashes. Locally, you can set the mirror date with `FURROS_ARCH_SNAPSHOT=YYYY/MM/DD`. `SOURCE_DATE_EPOCH` is taken from Git, or set explicitly for an unpacked source archive. Bit-for-bit reproducibility is confirmed when two independently built images match.

### Checking the ISO contents

The check needs `xorriso`, `squashfs-tools`, `libarchive` with `bsdtar`, and `gettext`. The command verifies the SquashFS SHA-512 and reads the files inside the image. It compares the updater, translations, theme files and services with the checkout. If there is an embedded signed repository, it checks the references to the selected archives in both indexes and compares the installed version and contents of the branding package with Live. For FurrBoot it checks the package version, scripts, hooks and the EFI from the verified build, if you pass its path. Set the working directory for unpacking with `TMPDIR`.

```bash
python3 tools/verify_release_payload.py --iso out/furros.iso --version "$(cat VERSION)" \
  --repository signed --against-checkout --require-furrboot \
  --furrboot-efi /path/to/tested/furrboot.efi
```

For a local ISO without FurrBoot, keep `--repository signed --against-checkout` and remove both FurrBoot arguments. Checking a finished image requires a signed repository by default. The `--repository source` mode is for diagnosing old images without packages. For a test ISO with old packages, pass `--repository-version 1.0-beta.4.3.2`. The contents check complements the repository signature check at build time and the check of the separate ISO signature before release.

Publish the complete signed Offline repository in `/repo/1.0-beta.4.7/x86_64`. Packages shared with Lite must match byte for byte. Only Offline includes the driver list for offline installation. After publishing, repeat the command for both ISOs with `--check-published`. The check compares the embedded indexes with the inventory for their edition, then compares `furros.db` and its signature on every mirror with the values from the complete repository.

After splitting and signing the ISOs, put the parts and the `.sha256` and `.sig` files for both editions in a separate directory. Run `python3 tools/release_downloads.py out/release --keyring ./furros-iso-signing.gpg` with an independently verified ISO key. The script checks the part numbering, SHA-256 and data stream signature of each edition, then prints a table of links for the release description. The version comes from `VERSION`. Before opening the release, compare the names and hashes of the uploaded files with the local ones.

When a `v*` tag is pushed, the workflow automatically compares two builds of each edition and runs an installation in QEMU. Before creating the tag, run the same workflow for the candidate commit with the `compare_rebuild` and `smoke` options. Wait for all jobs to succeed before publishing. Check the hashes of the release images separately. GitHub Actions tests builds from source, which may differ from the files that contain all the signed packages.

Lite is tested with Xfce and KDE; for KDE, Plasma must start in the test user's session. Offline is installed without a network on UEFI and Legacy BIOS. Two additional Offline runs use a synthetic disk with EFI and NTFS, one with free space and one that shrinks NTFS. They check the size, the partition identifier, the contents of two control files and that Linux boots. Real Windows and BitLocker must be tested separately.

To test migration, run `python3 /path/to/tools/qemu_smoke.py migration /path/to/old.qcow2 --code /path/to/OVMF_CODE.fd --vars /path/to/old-vars.fd --migrator /path/to/verified.sh` from an empty directory. You need a matching disk and NVRAM from an old FurrBoot installation, taken before migration. Writes go to a separate qcow2 layer and a copy of the NVRAM. Keep the original disk until testing is finished.

Before signing a release, build Lite and Offline twice each in clean build environments. Use the same commit, the same Arch image digest, the same package snapshot date and the same `SOURCE_DATE_EPOCH` for all four builds. For the two builds of each edition, use the same signed package set and identical extra wallpapers. Lite uses XZ for a smaller size, Offline uses Zstandard. Compare the ISOs themselves and the manifests:

```bash
bash tools/verify-release-builds.sh out/lite out/lite-rebuild out/offline out/offline-rebuild
```

Sign and publish the tested ISOs only after they compare successfully. Publish the exact commit, the Arch image digest, the snapshot date and the build manifests with them. Publish checksums for the additional input files and say where to get them for an independent rebuild. ISOs are compared before signing because the detached signature contains its creation time.

To check that dependencies of the installer's package sets resolve, run `sudo bash tools/check-packages.sh` on Arch. Testing UEFI, BIOS, installation next to Windows and the full scenario on a slow network requires a separate virtual machine. The Deepin patches from Arch correspond to tag `6.0.8-12`, commit `04fe41ee406e6b193948c0e8eda6f39d45ec6ffa`. `PKGBUILD` checks the SHA‑512 of every patch.

The Deepin ABI check takes the path to the built package. In an Arch build environment, run it like this: `sudo bash tools/check-kwin-abi.sh /path/to/furros-deepin-kwin.pkg.tar.zst`.

## Packaging the ISO downloader

The Arch package is built from the current checkout with `bash tools/build_downloader_pkg.sh`. Artifacts are written to `build-dl/out` or to the directory in `FURROS_DOWNLOADER_OUTPUT`. When run as root, the script hands the build to the `FURROS_BUILD_USER` user (`builder` by default).

For the AppImage, set `FURROS_APPIMAGE_CHROOT` to the path of a prepared Ubuntu 22.04 chroot, `APPIMAGETOOL_PATH`, and an independently verified `APPIMAGETOOL_SHA256`. The downloader and its virtual environment are expected at `/root/dl` and `/root/venv` inside the chroot.

## Release signatures

Package versions, preparing airootfs without an ISO, and rebuilding a single package are described in the [package instructions](packages/README.md). To check a new set against the previous one, use `FURROS_PREVIOUS_REPO_DIR` or `tools/staged_packages.py --verify-revisions`.

### Building with the keys on Windows

Arch builds the packages, indexes and ISO. Windows signs the finished files with GnuPG. In the setup below, Arch needs only the public package signing certificate. Both fingerprints are first verified through a trusted channel.

1. Prepare the packages on Arch from a verified checkout. Set `FURROS_REPO_SIGNER` to the full fingerprint of the package key, `FURROS_REPO_PUBLIC_KEY` to the path of its public certificate, and `FURROS_REPO_URL` to the published HTTPS address of the future repository. Keep the Arch snapshot parameters and resources so you can use them when building the ISO.

   ```bash
   sudo --preserve-env=FURROS_REPO_SIGNER,FURROS_REPO_PUBLIC_KEY,FURROS_REPO_URL,FURROS_BUILD_USER,FURROS_ARCH_SNAPSHOT,SOURCE_DATE_EPOCH,FURROS_WALLPAPERS_DIR,FURROS_WALLPAPER_PLAYERS_DIR,FURROS_NVIDIA_580_DIR,FURROS_CACHYOS_DIR \
     bash tools/build.sh "$PWD" "$PWD/out-repo"
   ```

   To include FurrBoot, build the EFI from the same checkout. The build needs Rust and the installed `x86_64-unknown-uefi` target.

   ```bash
   cargo build --locked --release --target x86_64-unknown-uefi \
     --manifest-path bootloader/furrboot/Cargo.toml --target-dir "$PWD/work/furrboot-build"
   export FURROS_FURRBOOT_EFI="$PWD/work/furrboot-build/x86_64-unknown-uefi/release/furrboot.efi"
   ```

   If the EFI was built on another machine, move the file to Arch and give its absolute path. Add `FURROS_FURRBOOT_EFI` to `--preserve-env` in the command from the first step. The builder will place the unsigned `furrboot` package next to the other packages. For this version, set `FURROS_REPO_URL` to the full HTTPS address of its future package directory. After signing and creating the indexes, remove `FURROS_FURRBOOT_EFI` from the environment and carry out step five. The ISO builder will take the signed package from `FURROS_SIGNED_REPO_DIR`.

2. On Windows, sign every `*.pkg.tar.zst` from `out-repo/repo` with the package key. If the `Sign-FurrOSArtifacts.ps1` script is set up locally, run the commands from PowerShell 7 (`pwsh`). Store the full path to the script in `$signer` and the path to the transferred package directory in `$repoDir`.

   ```powershell
   & $signer -Role repo -Path (Get-ChildItem -File "$repoDir/*.pkg.tar.zst").FullName
   ```

3. Move the packages and their `.sig` files back together with `furros.gpg` and `furros.fingerprint`. Verify them and create the indexes on Arch.

   ```bash
   bash tools/repository.sh index "$PWD/out-repo/repo" "$FURROS_REPO_SIGNER" \
     "$PWD/profile/airootfs/usr/share/furros/revoked-signers"
   ```

4. Sign both new indexes with the package key on Windows. The detached `.sig` files must be next to `furros.db` and `furros.files`.

   ```powershell
   & $signer -Role repo -Path @("$repoDir/furros.db", "$repoDir/furros.files")
   ```

5. Return the signed indexes to Arch. Set `FURROS_SIGNED_REPO_DIR` to the absolute path of the repository directory and remove `FURROS_REPO_PUBLIC_KEY` and `FURROS_ISO_SIGNER` from the environment. Use the same source and resources as in the first step. The builder will check the packages and both indexes and embed them in the ISO.

   ```bash
   sudo --preserve-env=FURROS_SIGNED_REPO_DIR,FURROS_REPO_SIGNER,FURROS_ARCH_SNAPSHOT,SOURCE_DATE_EPOCH,FURROS_WALLPAPERS_DIR \
     bash tools/build.sh "$PWD" "$PWD/out"
   ```

6. Sign the resulting ISO with the ISO key on Windows. Use the published public certificates to verify the final files.

If the `furrboot` package is in the ISO repository, the installer checks its signature before partitioning and installs it on the target system. On UEFI, FurrBoot is used with compatible layouts and GRUB is kept as a fallback. On BIOS, Limine with the FurrOS theme is used. Old or source ISOs without the package install GRUB. The Live image's own bootloader does not depend on whether the package is present.

### Creating new keys

Create one key for signing ISOs and a separate key for signing packages. The commands below are for the case where both building and signing take place on Arch. In this setup the builder runs GnuPG as root, and only root can access the key directories.

```bash
sudo pacman -Syu --needed gnupg pinentry
export GPG_TTY="$(tty)"
sudo install -d -m 0700 /var/lib/furros-signing/{iso,repo}
sudo --preserve-env=GPG_TTY gpg --homedir /var/lib/furros-signing/iso \
  --quick-generate-key "FurrOS ISO Signing" ed25519 sign 1y
sudo --preserve-env=GPG_TTY gpg --homedir /var/lib/furros-signing/repo \
  --quick-generate-key "FurrOS Package Signing" ed25519 sign 1y
sudo gpg --homedir /var/lib/furros-signing/iso --list-keys --with-fingerprint
sudo gpg --homedir /var/lib/furros-signing/repo --list-keys --with-fingerprint
```

Passphrases are entered through pinentry. Keep private keys, passphrases and revocation certificates outside the checkout. Make an encrypted backup of the keys and revocation certificates with separate access. Publish only the public certificates and their fingerprints for people verifying the files.

### Building with signatures

Copy `.env.example` to `.env` and fill in the full fingerprints from the GnuPG output. For a release, set `FURROS_ISO_SIGNER`, `FURROS_REPO_SIGNER` and the actual HTTPS address where the packages and database will be published. The build stops if the signing settings are incomplete. Building packages requires `base-devel` and an unprivileged `FURROS_BUILD_USER` user.

```bash
cp .env.example .env
# Fill in .env with your editor, then load the settings:
set -a
. ./.env
set +a
export GPG_TTY="$(tty)"
sudo --preserve-env=FURROS_ISO_SIGNER,FURROS_ISO_SIGNING_HOME,FURROS_REPO_SIGNER,FURROS_REPO_SIGNING_HOME,FURROS_REPO_URL,FURROS_BUILD_USER,FURROS_NVIDIA_580_DIR,GPG_TTY \
  bash tools/build.sh "$PWD" "$PWD/out-signed"
```

Export the public key from the ISO signing directory and verify its fingerprint through an independent channel. Run the commands in the output directory after loading `.env`.

```bash
cd out-signed
sudo gpg --homedir "$FURROS_ISO_SIGNING_HOME" --export "$FURROS_ISO_SIGNER" \
  > furros-iso-signing.gpg
for image in *.iso; do
  gpgv --keyring "$PWD/furros-iso-signing.gpg" "$image.sig" "$image"
done
```

### Replacing trust on released systems

- Add the public fingerprint of every retired key to `profile/airootfs/usr/share/furros/revoked-signers`. If the old revocation certificate is available, publish it through a trusted channel.
- For ISO signing, set `FURROS_ISO_SIGNER` and `FURROS_ISO_SIGNING_HOME`. For the embedded signed repository, set `FURROS_REPO_SIGNER`, `FURROS_REPO_SIGNING_HOME`, `FURROS_REPO_URL` and, if needed, `FURROS_BUILD_USER`. The ISO signature and the package signatures use different keys. The GnuPG directories must be outside the checkout and the output directory.
- The installer in a signed release gets the public certificate from the installation media and requires signatures for the local FurrOS packages and the remote repository database. Users must verify where the media itself came from.
- Get the public ISO certificate or its SHA‑256 through an independent trusted channel. The downloader's CLI and GUI accept the expected hash through `--sha256` or `FURROS_ISO_SHA256`. The hash next to the image in the release is for checking download integrity.
- For old installations, the release owner must distribute a trust update through an independent channel. Disable the old `[furros]`, remove the previous certificate from pacman's active keyring and replace the keyring package's trust files before enabling the new repository. If you suspect that the system has already run a tampered package, start recovery from independently verified media.
