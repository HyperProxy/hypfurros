# FurrOS packages from staged airootfs

In 4.7 for Arch, the builder distributes files across twelve packages. Every path in `files.list` must have exactly one owner. Owners, dependencies and versions are set in the `packages/staged/<name>.json` files. The package number is changed with `pkgver` or `pkgrel`. The `SOURCE_DATE_EPOCH` variable sets only the build time.

| Package | Contents |
| --- | --- |
| `furros-core` | System version, shared settings and service files. |
| `furros-update` | Console updating, key and boot checks, the log. No graphical session needed. |
| `furros-control-center` | Control Center, Lapa, FurrFX, shortcuts and tray startup. |
| `furros-desktop` | Metapackage for the standard desktop, with no files of its own. |
| `furros-branding` | System theming and dependencies for migrating from 4.6. |
| `furros-academy` | Lapa's School, the welcome screen and the SSH helper. |
| `furros-drivers` | Driver installation and kernel module checks. |
| `furros-report` | Collects diagnostic reports. |
| `furros-staya` | Information about the people who support FurrOS. |
| `furros-wallpapers` | Wallpapers, previews and playback control in the session. |
| `furros-keyring` | The public package signing certificate and trust lists. |
| `furros-mirrorlist` | Repository addresses. |

On Arch, the `furros-core` package installs the journal and memory control settings from `packages/core/usr/lib/systemd/`. The same files apply to clean installations and updates. Local settings are kept in `/etc/systemd/`. Files with a later number, including old `80-furros*.conf` files, may change the defaults. Check the result after rebooting.

```sh
systemd-analyze cat-config systemd/journald.conf
systemctl show "user@$(id -u).service" -p ManagedOOMMemoryPressure -p ManagedOOMMemoryPressureLimit
systemctl --user show app.slice -p ManagedOOMMemoryPressure -p ManagedOOMMemoryPressureLimit
systemctl --user show session.slice -p ManagedOOMPreference
oomctl --no-pager
```

Both managers set the same memory pressure threshold for the user's root group because of [systemd #43174](https://github.com/systemd/systemd/issues/43174). Apps are also monitored through `app.slice`. The value `avoid` [lowers a group's priority when a victim is chosen](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) and is not inherited by child groups. [Journal limits](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) restrict further use of space without promising to free the disk immediately.

Check the versions with `python3 tools/staged_packages.py --list`. When migrating from 4.6, update all packages in one transaction. The old version of `furros-branding` owns files that move to other packages in 4.7. Do not use a global `--overwrite`. Before rolling back, make sure that the pacman database, kernels, initramfs and boot menu will be restored together with the root. Save user data and the contents of the ESP separately.

The FurrBoot version is set in `bootloader/furros/PKGBUILD`. The NVIDIA archives, wallpaper players and Deepin KWin are built separately.

## Preparing airootfs

On Arch, install the [ISO build dependencies](../BUILD.md), including the X11 libraries for Control Center. Pass the same wallpapers, video mirrors and Live version if they are set for the release. The package build depends on these resources.

~~~bash
export FURROS_STAGE_PACKAGES=1
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
sudo --preserve-env=FURROS_STAGE_PACKAGES,SOURCE_DATE_EPOCH,FURROS_ISO_EDITION,FURROS_ARCH_SNAPSHOT,FURROS_WALLPAPERS_DIR,FURROS_WALLPAPER_MIRRORS,FURROS_BUILD_VERSION \
  bash tools/build.sh "$PWD" "$PWD/out-package-stage"
python3 tools/staged_packages.py --validate out-package-stage/airootfs
~~~

The result is in `out-package-stage/airootfs`. This mode prepares the profile, compiles the translations and writes `usr/share/furros/files.list`. It does not start the Rust installer build, `mkarchiso` or signing. Remove `FURROS_STAGE_PACKAGES` from the environment before a regular ISO build.

## A single package

Run this as a regular user who can read the staged airootfs and write to the parent of the output directory.

~~~bash
bash tools/build_repo.sh --package furros-branding out-package-stage/airootfs out-branding
~~~

The builder checks the whole `files.list`, including repeated and nested copy roots. Then it builds only the selected package. `out-branding` must be a new directory. The archive stays unsigned, and no repository indexes are created.

For `furros-mirrorlist`, set `FURROS_REPO_URL` and, if needed, `FURROS_REPO_MIRRORS`. A local version without mirrors requires an explicit `FURROS_REPO_OFFLINE=1`. For `furros-keyring`, pass the path to the public certificate as the last argument and set `FURROS_REPO_SIGNER` to an independently verified fingerprint. For `furrboot`, pass `FURROS_FURRBOOT_EFI` with the path to a verified EFI file. The other packages in the table are built without certificates, mirrors or EFI.

## Releasing an updated package

Before signing, compare the new selection with the last published repository. You can check a directory with one new archive or the full set.

~~~bash
python3 tools/staged_packages.py --verify-revisions /path/to/previous-repo out-branding
~~~

The check uses `pacman -Qp` and `vercmp`. Lowering a version ends in an error. A package with the same version can be carried over from the old repository byte for byte. If an archive with different bytes was built for the same version, raise `pkgrel` or `pkgver`. For an automatic check during the build, pass `FURROS_PREVIOUS_REPO_DIR` through the environment. When running under `sudo`, add the variable to `--preserve-env`.

Run a full signed build by following the [release instructions](../BUILD.md#release-signatures). When carrying over unchanged archives, keep their original signatures too. A new archive and the recreated indexes are signed with the standard package key.
