# Testing installation from Windows without a USB drive

An experimental build from main for Offline and Lite 4.3.2.1 R4a, x86-64.

## Windows wizard

In Live R4, run `python3 tools/build_live_efi.py live.efi`. To build the wizard, use `./tools/build-preview.ps1 -Output ../test-preview -LiveEfiTemplate <path-to-live.efi>`. The wizard checks the SHA-256 of the GRUB template and the selected ISO. The installation image is stored in `C:\FurrOS\live.iso`. The 708 KiB bootloader in `EFI/FurrOS-Live/live.efi` reads the kernel and initramfs from the ISO. When preparing again, the wizard checks the files from the previous run. A matching image can be reused.

After the image is checked on a compatible PC, a button for installing next to Windows appears. Automatic booting needs UEFI, Secure Boot turned off and at least 8 GiB of RAM. Make a backup. Preparing Live in this window does not shrink C: or change the page file settings. It requires administrator rights. After preparation you can go back or separately confirm a reboot.

The wizard checks the UEFI entry and requests a one-time start through `BootNext`. The permanent `BootOrder` stays the same. The `Boot####` entry and the Live files may remain for another start. If the firmware did not accept the entry, the manual path in UEFI is Boot from File → EFI → FurrOS-Live → live.efi.

## Regular desktop from the EXE

At boot, `img_dev=/dev/disk/by-partuuid/<GUID>`, `img_loop=FurrOS/live.iso` and `copytoram=y` are expected. The `furros_keep_windows` parameter is absent. Make sure the source volume is no longer in use after copying to memory. Check that the standard installer starts and that you can choose a disk. To keep Windows, choose **Next to Windows** and check the plan before applying it. **Choosing the whole disk deletes Windows and the files on it.**

Check the installer version in the image you actually downloaded. Building the EXE does not replace files inside an ISO that has already been released.

## Two different test setups

In QEMU, the command `python tools/qemu_smoke.py offline /path/to/image.iso --fixed-iso --filesystem btrfs`, run from a new working directory, tests a synthetic disk. Set suitable OVMF files with `--code` and `--vars`. On the first start, the test creates an ESP, MSR and NTFS, copies the image and adds control files. The second start is from the virtual disk without a CD. After installation, booting from disk and the login screen are checked. There is no working Windows on the NTFS in this test.

Windows 11 Enterprise LTSC Evaluation was tested separately in VirtualBox with UEFI, SATA, TPM 2.0, 8 GiB of RAM and a single 96 GiB GPT disk. The network was off. Windows audit mode was used. The tested layout had a 768 MiB ESP, a 16 MiB MSR, a 60 GiB NTFS and 35.2 GiB of unallocated space. BitLocker and Secure Boot were off. A snapshot of the virtual machine was saved before the test.

## Testing the separate protected mode `furros_keep_windows`

1. Save the partition sizes and GUIDs and the hashes of Windows Boot Manager, the fallback EFI bootloader and a control file on the NTFS. Save the UEFI boot order. If the encryption status is unknown or disk information is unavailable, stop the preparation.
2. Test canceling the trial preparation before rebooting. The temporary EFI entry and the file created for it must be deleted, and Windows Boot Manager and the fallback bootloader must stay unchanged.
3. The lab start used a separate EFI image with the kernel and initramfs from the same ISO, and a one-time UEFI boot choice. The ISO was on NTFS at FurrOS/live.iso. Virtual DVDs were disconnected before starting. After exiting without installing, the next boot must return to Windows.
4. When Linux starts, `img_dev=/dev/disk/by-partuuid/<GUID>`, `img_loop=FurrOS/live.iso`, `copytoram=y` and `furros_keep_windows=<GUID>` are expected. Both GUIDs point to the same NTFS partition. A regular boot from USB does not turn on the mode that keeps Windows automatically.
5. In Live, run `sudo bash tools/check-windows-live.sh` from a test copy of the source. `NO_USB_PREFLIGHT_OK` is expected. The check must reject erasing, manual partitioning, shrinking NTFS, a different disk, a substituted ESP and an attempt to set internal state in the plan. The GPT table must stay the same.
6. In the wizard, choose installation into the free area. After installing, check the Xfce login, the package and updater versions, booting Windows from GRUB, and the original GUIDs, sizes and hashes. Check that the temporary entry was deleted, then reboot both systems again.

## Limits of the protected mode

The protected mode uses GRUB in EFI/FurrOS. The protection is designed for an existing GPT disk and free space. Replacing Windows, changing the system NTFS from Live, automatically changing the boot order and turning off firmware protection are outside this experiment. Before a public release, separate tests are needed for recovery after a power loss, different firmware, Windows 10, WinRE, multiple ESPs and encrypted volumes.

Publishing a new version requires a separate check of the signed indexes on all mirrors, following BUILD.md. Until then, the build is meant for offline testing.
