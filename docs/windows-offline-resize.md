# Choosing space next to Windows

## Which mode is active

In the combined R4 wizard from `main`, preparing Live copies the image and the bootloader, and the user chooses the partitioning later in the standard installer. The `furros_resize_gib` and `furros_keep_windows` parameters are absent when started this way. The wizard does not turn off the page file. See [testing Live without a USB drive](windows-live-qa.md) for details.

In the Rust installer, when NTFS shrinking is selected, the space for new partitions is limited to the confirmed request. If the expected area is missing after shrinking or is smaller than requested, partition creation stops. Free space inside C: does not by itself guarantee that the full amount can be allocated.

## Design for a wizard that chooses space in advance in Windows

The user chooses the final size for FurrOS. The wizard separately shows the free space inside C:, how far Windows can be shrunk, and areas that are already unallocated. Areas that are not adjacent must not be added together. If the wizard cannot limit the size of the partition being created, it shows the actual size of the whole selected area before confirmation.

1. If there is already a suitable area, offer it without shrinking. Save the starting sector and length in the plan.
2. If there is not enough space, subtract only the area adjacent on the right from the request and round the required shrink up to account for alignment. Check that the result matches the area Live will choose. If it does not match, stop before writing.
3. In Windows, compare the required shrink with the current size minus SizeMin, and with the free space minus the ISO copy and the Windows reserve. Check again after copying. If the request is above the limit, do not perform a partial shrink. Offer a check in Live.

## Separate lab build that asks for the size in advance

In USB-free mode, the public R4 accepts only unallocated space. In the local build, the wizard checks the SHA-256 of the prepared Offline ISO. Only for this image, and only when there is no ready area of 20 GiB or more, the wizard offers to request a size for Live. In request mode, the wizard copies the ISO and the bootloader. It does not change virtual memory settings and does not call Resize-Partition.

The request in GiB is passed through the `furros_resize_gib` kernel parameter. In Live, a separate check runs before the regular installer. The installer still accepts only unallocated space when started from Windows. Shrinking requires an interactive terminal and entering the size twice. The check does not delete Windows files to raise the limit. After shrinking, the boundaries and PARTUUID are checked again. The log in Live is at `/run/furros-resize.log`.

For now this supports a single EFI partition on the same GPT disk, x86-64 UEFI booting with Boot from File, and an unencrypted source NTFS. You need a backup and stable power. The chosen amount is how much NTFS will be reduced by. Adjacent unallocated space may make the final area larger. Check the final size in the wizard before installing.

## Requirements for extending support

A regular boot with the furros_keep_windows parameter and no request to check NTFS must still forbid changing the source partition. The following requirements describe the target scenario. Some of them still need to be implemented and tested.

1. The wizard checks UEFI, GPT, EFI, the disk state, that there is no encryption, and the space for the image. It saves the size request, the GUIDs of the disk and partitions, the geometry and the ISO hash. This request is a hint. It does not authorize writing.
2. On a full restart, Live copies the image to RAM. It checks that the packages are available independently of C:, and that the boot NTFS is not mounted and not used by loop, swap or other devices. Too little memory or a dependency on C: stops the operation. The alternative is USB.
3. Identify the disk by GUID and the partition by PARTUUID again, and check the starting sectors, sizes, EFI, and that there is no encryption, hibernation, NTFS errors or pending disk check. Check that Windows Boot Manager is available independently of the temporary bootloader.
4. Get the ntfsresize minimum. Leave Windows an agreed reserve above the minimum. Show the real maximum rounded down, the sizes of both systems and the partitions before and after. If 500 GiB is not available, ask for a new choice. Do not fill in the maximum automatically.
5. Check the chosen size with ntfsresize --no-action and sfdisk --no-act. After a backup and a separate confirmation in Live, check the devices, the GPT and that nothing is mounted once more. If conditions change, reset the confirmation.
6. Shrink NTFS first, then change only the length of its GPT entry. If the second step fails, do not format and do not repeat the installation automatically. Save the diagnostics and original geometry outside the volume being changed.
7. Check the GPT, device identifiers, NTFS availability and the exact boundaries of the agreed area. Only then create the FurrOS partitions. Check that Windows Boot Manager is intact. After the first Windows boot, wait for the file system check to finish.

## Release requirements

Test on disposable virtual disks with 512- and 4096-byte sectors, a 100 MiB EFI where the geometry allows it, a recovery partition after C: and competing free areas. For a 500 GiB request, check the actual size, file hashes, and that Windows and FurrOS boot. Separately test refusal when the disk is replaced, RAM is insufficient, a loop is active, NTFS is dirty, or there is hibernation or BitLocker, when a trial shrink is impossible, and when writing the GPT fails. Until then, use a USB drive for offline shrinking.
