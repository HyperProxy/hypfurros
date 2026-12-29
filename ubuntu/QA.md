# FurrOS on Ubuntu 26.04

## 4.6 RC2

The image being tested, `furros-ubuntu-1.0-beta.4.6-x86_64.iso`, has SHA-256 `bc8752bcd6612e90cc3c6f1125a2130bde6f654f52f57bca3a8a38b0f6ec0386`. The [summary report](../docs/4.6-checks.md) used virtual machines with separate test disks.

| Check | Result |
| --- | --- |
| Casper, no network | Xfce booted. In the Live session we checked the active adw-gtk3-dark theme, the Papirus-Dark icons, and starting the installer, Control Center and Lapa's School as a regular user. AppArmor protection stayed on. |
| Installer | We checked opening Lapa's School with the button on the welcome screen and the lesson on APT packages. For the German interface with a 1280×749 client area, we confirmed that the consent checkbox is fully visible and that you can continue only after accepting the terms. |
| Xfce, UEFI, Btrfs | Without a network, the installer shrank the test NTFS and preserved the control file and the original EFI and MSR partitions. Snapshots, accessibility features and Bluetooth were selected. After the ISO was removed, the checks of booting, subvolumes, packages, active UFW and the display manager passed. |
| Kernel update | The FurrBoot hook check passed on the installed system. A temporary run from a recovery environment with the EFI partition not mounted is tested separately by the `test-kernel-hook.sh` script. |
| Packages 4.5 → 4.6 | We tested the update in a separate copy of the root and on a system installed from the public ISO. The single script connected the signed source. Seven project packages were updated through APT. The new Qt dependency came from the signed Ubuntu index. After repeating the update and booting without the test media, we checked SDDM, opening Lapa's School and that a user file was preserved. |

The test disk with NTFS simulates the partition layout and data preservation. Booting real Windows, updating it and BitLocker require separate testing.

## Archive of 4.5 checks

The checks were done in isolated VirtualBox and QEMU/KVM VMs with no host disks attached. Early images are signed with a test key. The qa45h build is signed with the project key.

| Check | Result |
| --- | --- |
| BIOS, Btrfs, Xfce | The first test build booted after installation. The GRUB theme has changed since then. |
| UEFI, Ubuntu 4.5, network off | Live started the installer. From the Live terminal, installation was done through the Rust backend onto an empty 32 GiB virtual disk. After the ISO was removed, FurrBoot booted Xfce and the welcome screen. |
| Windows Downloader | 118 tests. Checked that Ubuntu is selected by default, switching to Arch, and refusal when the 4.5 file set is incomplete. |
| Installer | 122 backend tests and 18 interface and resource tests. |
| COSMIC and Niri | Installed in separate temporary layers on top of Ubuntu. Checked the session files and the Niri configuration. Logging in to COSMIC worked. On qa45e Niri installed, but without 3D the session had no picture. |
| DDE | Excluded from Ubuntu by agreement. It remains in Arch. |
| Booting without a USB drive | A GPT virtual disk, 100 MiB EFI, 8 GiB NTFS. Ubuntu Live was started from a file on NTFS through the downloader's EFI template. After copying to memory, NTFS was unmounted. |
| Installing next to NTFS | Build with SHA-256 `b1bec36953244a2ec7a9c36a0624194c54d385cf039e7f15497428c5cd001e44`. Xfce was installed without a network through Rust into the free area. The control file and the SHA-256 of the ISO on NTFS were preserved. After rebooting through FurrBoot, Xfce and the welcome screen opened. |

Windows and Windows Boot Manager were not present on the virtual disk. Choosing the boot from Windows, resizing the system partition, BitLocker and returning to Windows were not tested. The image above predates the changes to the app sets.

## Next 4.5 build

ISO SHA-256 `ab0ff68a12093bb9e213965b3a7d9ab3a10e7248fc6e879dabc4b7dd2aa27f4e`. The test signature was checked. The EXE with the hashes of Ubuntu and two test Arch images has SHA-256 `f4cab0d76dc36d430ff1c04b37c44bc46e2673394736121dc5179463db5a7fab`. The Arch images for boot testing use the 4.3.2.1 package base.

A repeat test of the new ISO on a virtual GPT disk passed. The Rust backend was started from Live without a network, and Btrfs was created in the free area. The installation reached 100%. Afterwards the control file and the SHA-256 of the ISO on NTFS matched. FurrBoot booted the installed Xfce to the welcome screen. An entry from the previous test disk remained in the VM firmware, and efibootmgr warned that the names matched. This test does not check real Windows or interaction with Windows Boot Manager.

The following components were tested in separate layers on top of the previous test image.

- Xvfb confirmed that the i3, bspwm, Qtile, Awesome and MATE (Marco) window managers start. Installing MATE keeps the Firefox policies when files conflict.
- Budgie started labwc and the panel. Niri, Sway, COSMIC, KWin and GNOME Shell created Wayland output. This is a component check without a full login through SDDM.
- LXQt was tested separately without Awesome, results below. A nested Cinnamon session ended with an error, so a full test was done separately, below. Hyprland did not get a DRM device or the protocols it requires from the nested display.
- Flathub information about seven apps was checked. Queue processing was tested on Flatseal, along with refusal for an unknown identifier. The other apps need an installation test on first start.

## Installing with a network

Cinnamon was installed in a clean VM with a 40 GiB disk and UEFI through the Rust backend with ISO `ab0ff68a…`. We checked that installation finished, booting without the ISO, automatic login through SDDM, the X-Cinnamon session with Muffin, the welcome window and empty `dpkg --audit` output. The test was done with Firefox and no other additional apps.

A separate LXQt installation with Firefox, LibreOffice, multimedia, Bluetooth and Snapper passed on a clean VM. On the first login, LXQt asked to choose a window manager. Openbox was chosen and the welcome screen opened. Empty `dpkg --audit` output and an active snapper-cleanup timer were checked. A session.conf template with Openbox for the first start was added to the source afterwards. It needs to be tested in the next ISO.

A build with `-PublicChannel -LiveBundle` includes both EFI templates and the hashes of all three ISOs. The test EXE accepts public channel metadata. Until 4.5 is published, it keeps choosing the latest public version. The 4.5 check was done with test release data.

## Repeat check

Run this in a disposable Ubuntu 26.04 VM. After the build, replace the path with the chroot directory from the build log.

```bash
sudo unshare --mount --propagation private bash ubuntu/test-desktop.sh /path/to/chroot niri
sudo unshare --mount --propagation private bash ubuntu/test-desktop.sh /path/to/chroot cosmic
```

To prepare the files for publishing, `ubuntu/prepare-assets.sh` requires the `FURROS_RELEASE_FINGERPRINT` variable with the full fingerprint of the primary key from a trusted source. The check runs before the directory with the ISO parts is created.

## Package check, December 16

The ISO with SHA-256 `547e5c443f399d5dc96249d2a84344a5434ca31da81d4881139ba585819345e3` passed test signing. Registering the DEBs in a separate layer revealed a conflict between furros-branding and plasma-discover-notifier. The Discover file that belongs to Ubuntu was removed from the branding file list. Mandatory registration of packages in dpkg was added to the build. This ISO was made before the fix and is not meant for publication.

We checked 121 Rust backend tests, 18 interface and resource tests, 6 FurrBoot boot tests and the build for x86_64-unknown-uefi. The external signature of the APT index was checked with a temporary key, and a Release tampered with after signing was rejected. The `bash ubuntu/test-update.sh` script checks refusal on errors from dpkg, index updates, downloading, installation and Flatpak.

In the first Hyprland installation on VirtualBox without 3D, autologin returned the user to SDDM. The log contained a Mesa EGL error. For the next check we added software rendering in the VM, a configuration for Hyprland 0.53, the selected keyboard layouts, and menu, terminal and panel packages.

## Rebuild with DEB registration

The test ISO `b1bec36953244a2ec7a9c36a0624194c54d385cf039e7f15497428c5cd001e44` was built with local packages registered. The test build developer's signature and the checksum after copying were checked. Booting this ISO is tested separately. The image has no release signature.

### Package matrix

All 15 graphical desktops passed `ubuntu/test-desktop.sh` in separate temporary layers of the first build with the fixed local APT repository. We checked installing the project DEBs and the packages from `src/installer/rust/ubuntu-desktops.tsv`, that the session file exists, that `dpkg --audit` reports nothing, and additionally `niri validate`. Xfce, KDE Plasma, GNOME, MATE, Cinnamon, LXQt, Budgie, i3, Sway, bspwm, Awesome, Qtile, Niri, Hyprland and COSMIC passed. This test does not start a session through SDDM. To repeat it on a disposable build machine after the build finishes, run

```bash
while read -r desktop session packages; do
    [[ $desktop == console ]] && continue
    sudo unshare --mount --propagation private bash ubuntu/test-desktop.sh "$CHROOT" "$desktop" </dev/null || exit 1
done <src/installer/rust/ubuntu-desktops.tsv
```

## External signing

For an isolated build, set `FURROS_EXTERNAL_SIGNER` to the absolute path of a local signing handler, and `FURROS_SIGN_KEY` and `FURROS_ISO_KEY` to different full fingerprints (40 uppercase characters). `FURROS_REPO_PUBLIC_KEY` and `FURROS_ISO_PUBLIC_KEY` point to separate public certificates. The build machine does not need a secret key directory.

The handler receives two arguments. For `apt` and the absolute path to `Release`, it must return a detached `Release.gpg` signature and the signed `InRelease` text in the same directory. For `iso` and the absolute path to the image, a signature with the `.sig` suffix is required. Before signing, compare the package contents and checksums with the verified build. The private keys stay on the signing machine. The build checks both APT signatures, compares the plain text with the original and checks the fingerprint of the ISO signer.

## Repeat check, December 16

On the Ubuntu image with SHA-256 `b1bec36953244a2ec7a9c36a0624194c54d385cf039e7f15497428c5cd001e44`, we tested starting from NTFS, installing next to it and logging in to Xfce again. A virtual disk with control files was used. Real Windows, its bootloader, BitLocker and starting the EXE from Windows were not part of this experiment.

After installing from the ISO, graphical login worked in Hyprland, GNOME and Plasma. In GNOME, screen locking required GDM. In Plasma, light-locker crashed. In Niri, installation stopped at 66 % because APT index files disappeared. Changes to display manager selection, autostart and a separate APT cache were prepared for a repeat check. In Sway, logging in and starting Thunar were checked. For the panel to appear and the portal to work, session variables had to be imported by hand and Waybar started. In COSMIC, login and the terminal work, but there were light-locker and EGL errors and mismatched wallpaper. In isolated tests, installing the Niri and GNOME packages passed. These changes need another test on the next ISO.

On some VMs, shutting down Live after installation produced errors when detaching /cdrom. Test shutting down with the media attached and removed. Installing a test update of seven Ubuntu packages passed in an isolated environment with separate test keys.

## qa45e run

Ubuntu ISO SHA-256 `d953f168ef97932dcc428e3696b92e2571d91615e96c1647c596ef030ae26df2`. Checks in QEMU/KVM with UEFI and separate 40 GiB virtual disks.

- An offline Xfce installation with LUKS and Btrfs passed, including entering the disk password after FurrBoot, starting X11 and a normal shutdown. The root is on `/dev/mapper/cryptroot[/@]`, and the LUKS UUID matches `crypttab`. There were no `dpkg --audit` errors or failed services. When leaving Live, Casper reported an error unmounting /cdrom and finished after Enter was pressed.
- GNOME and Niri installed to `100.0 OK`. FurrBoot started from both disks.
- In GNOME 50.1, automatic login through GDM opened Wayland. The FurrOS wallpaper is visible. There are no failed system or user services. The `dpkg --audit` output is empty. The policy allows locking; actual unlocking was not tested.
- Niri 26.04 started through SDDM without a visible desktop on std VGA and on virtio VGA without 3D. The std VGA log contains `software EGL renderers are skipped` and `no allocator available for device`. Two Waybar processes and a mako.service error were also noticed. The next check should cover whether Xfce can be selected without a render device, and logging in to Niri with 3D.
- Both installations showed APT warnings about permissions on temporary directories. Live Plasma locked on a timer during installation. To move on to booting from disk after installation finished, Live had to be ended through the QEMU monitor.
- The next build adds permissions for `_apt`, turns off automatic locking for Live only and sets up both COSMIC themes. Test this on a new ISO.

## qa45f build

Ubuntu ISO SHA-256 `e3ccdb226fe5530a9985dcb488ad7e260984483d22ec3f6599eeac8038da592c`. The hash matched after the image was copied from the build machine. In SquashFS we checked the Live locking settings, the APT permissions, the Niri autologin condition and support for both COSMIC themes. All 18 interface and resource tests passed. The installed system checks above refer to qa45e.

## qa45g build

Ubuntu ISO SHA-256 `c33e81807aa094332aff491cf3440b4492a5b6da6746e16ea908256dd50652ce`. This test used the qa45f environment with a rebuilt Rust backend and an updated ubuntu-target. SquashFS was built at zstd level 10. The test signature of the image and the hash after copying were checked.

- VirtualBox, UEFI, VMSVGA with 3D, 5376 MiB of RAM, a new 40 GiB disk. The installer opened in Live. The backend was started from the terminal with Niri, Firefox, Btrfs, zram, a network and autologin. The installation finished at 100%. FurrBoot entries from the two previous disks remained in NVRAM. After the ISO was disconnected, the installed FurrBoot booted.
- After logging in, with no changes in the guest, the welcome screen, Lapa's School and Alacritty opened. We checked for one Waybar process, one mako, a successful niri validate, and empty lists of systemd failures and dpkg --audit problems.
- furros-update --check showed 18 updates and returned code 0. Installing the updates and rolling back were not tested. The simulation apt-get -s --no-remove install with additional packages passed. Flatpak is not part of the simulation.
- 122 backend tests, 16 UI tests, 2 resource checks, 118 Windows downloader tests and ubuntu/test-update.sh passed. In both local EXE builds (Preview and public channel), the SHA-256 of the files themselves, two embedded EFI templates and three ISO hashes were compared. The Arch images were taken from qa45f. Publishing and release signing were not done.

## Checking updates and snapshots on qa45g

Installing all the app sets was tested in LXQt with Openbox. After an HTTP 404 error on one APT mirror, the test was repeated with a fixed mirror handler. Once DNS was ready, the Flatpak installation service was started again. Steam, Telegram, Discord, Flatseal, Warehouse and VS Code were installed. Waiting for DNS was added in qa45h.

The `furros-update` command updated 15 packages without removing any. We tested restoring a control file with Snapper and booting the pre-update snapshot from FurrBoot. The snapshot's root partition is read-only. After a regular reboot, the root is mounted from `@` again and the six Flatpak apps are preserved. `dpkg --audit` and `systemctl --failed` showed no errors.

## qa45h build

Ubuntu ISO SHA-256 `9ca5ddeb2900c64fd2bc1d7827f460f45d53985c4b64b74451c709f76ae002fe`. The installation scripts from the previous build were updated and seven DEBs were rebuilt. The ISO signature was checked on the server. For Arch, the signatures of all 11 repository packages and their SHA-256 match with both indexes were checked. The version 4.5 database was checked on three mirrors.

## Checks of the final ISOs, December 17

- Ubuntu without a network, QEMU/KVM, UEFI, Xfce and Btrfs on a new 40 GiB disk. The Rust backend completed the installation. FurrBoot and SDDM booted without the ISO. We checked the root type, that Xfce and furros-update are present, and an empty dpkg --audit report.
- Ubuntu without a network, VirtualBox, 48 GiB GPT, 100 MiB EFI, 8 GiB NTFS and a free area. With 6272 MiB of RAM, Live stopped with a warning before installation. With 7424 MiB, the EFI template started Live from NTFS, and the source volume was unmounted after copying to memory. The interface opened, and installation from the terminal through the Rust backend in alongside mode reached 100%. The partition identifiers, NTFS size, control file and SHA-256 of the source ISO were preserved. After rebooting, FurrBoot opened Xfce and the welcome screen.
- Arch Offline without a network, QEMU/KVM, UEFI and Btrfs. Installed in a free area next to a virtual NTFS. The EFI and NTFS control files and the sizes and identifiers of the system partitions were preserved. After booting from disk, SDDM, Firefox and Xfce were checked.
- Windows Downloader passed 119 tests and a check of starting with --help. We checked the sizes and SHA-256 of the images in the EXE, both EFI templates and assembling three signed ISOs from 14 parts. 25 packaging and release checks passed.
- These are tests with synthetic NTFS. Real Windows, BitLocker, changing entries from Windows and returning to Windows were not tested. The app sets and all the graphical desktops were tested on earlier 4.5 iterations. Xfce was tested again in the final Ubuntu image.

The downloader code on the server fetched Ubuntu from three mirror addresses, with names resolved locally to an HTTPS server. The hashes of the parts and of the whole ISO were checked. External access through the laptop's proxy is unstable.

Arch Lite installed Xfce on a new virtual disk with a network. Booting without the ISO, SDDM and the root file system type were checked. While fetching 665 packages, the counter stayed at zero for a long time, then jumped to the full number of packages.
