# Updating FurrOS

For regular updates, use `furros-update`. To migrate to the current Arch edition, open the [signature verification and upgrade instructions](../../docs/4.7.md#how-to-upgrade-an-installed-furros-arch). Ubuntu-based installations are maintained separately.

## Migrating to 4.7 for Arch

You need a backup. Save your home directories, the contents of the boot partition and the pacman database together with the system root. The migration changes several packages and the owners of system files.

Before migrating, run `findmnt -no SOURCE,FSTYPE /`. If you booted a temporary FurrBoot snapshot, changes disappear after a reboot. Save the files you need separately and choose the regular FurrOS entry. The script checks for `systemd.volatile=overlay` before asking for permissions and before changing the system.

### Building the script from source, for maintainers

From the [stable release](https://github.com/FurrOS-linux/FurrOS/releases/tag/v1.0-beta.4.7), download `FurrOS-Migrate-to-4.7.sh` and its `.sig` into a separate folder. To reproduce the published file, run this in Bash from the root of its source

```bash
export SOURCE_DATE_EPOCH=1798272000
bash tools/migration/build-47.sh /path/to/input /path/to/output/FurrOS-Migrate-to-4.7.sh
```

The build checks the signature and SHA-256 of the original migrator. Only the script that prepares the bootloader for early installations is taken from its archive. It is checked separately. Compare the build result with the published file using `cmp /path/to/{input,output}/FurrOS-Migrate-to-4.7.sh`. If the source changes, sign the new file with the ISO key and check the signature and checksum again.

### Check the system

Check the signature and published checksum of the script itself before running it. In check mode, run

```bash
sudo bash ./FurrOS-Migrate-to-4.7.sh --check
```

For an installation with confirmed file owners, a direct migration to the 4.7 packages is checked. Early versions may need preparation on the 4.3 base and a reboot with the standard Arch kernel. If you are asked to do this, choose **Other kernels → Standard kernel (linux)** in FurrBoot. After booting, compare `uname -r` with the requested version. To continue, repeat the same command with the verified file. To apply the migration, run it without `--check` and confirm the selected version.

### Xorg and NVIDIA 580xx

The `--check` mode checks the FurrOS source and packages. The final set of Arch packages is known after synchronization, once pacman has prepared the transaction. In a direct migration to 4.7 and in `furros-update`, an additional [check before files are replaced](https://man.archlinux.org/man/alpm-hooks.5.en) stops the move from a compatible Xorg to video ABI 28 or newer when NVIDIA 580xx up to and including 580.196.11 is installed. The selected driver version is taken into account if it is part of the same transaction. Other programs that call pacman directly do not get this check.

If Xorg and NVIDIA are already incompatible, a warning is shown. When installing from the ISO, the installer checks the ABI of the selected Xorg before partitioning the disk and offers to continue with nouveau if the selected 580xx module is not suitable. Check monitor support on your specific card separately.

If you boot to a console instead of the login screen, collect information without changing any settings

```bash
furros-session-report login
furros-drivers --display-report
pacman -Q xorg-server xorg-server-common xf86-input-libinput nvidia-580xx-utils
```

The `nvidia-xorg-abi` label means that Xorg rejected the NVIDIA module. The kernel module may still be working. This [was seen with Xorg 26.1.0-4 and NVIDIA 580.196.11](https://bbs.archlinux.org/viewtopic.php?pid=2317307). To recover, use a compatible set of server, input modules and driver. Do not disable the ABI check. If the update stopped after the databases were synchronized, do not install individual new packages from those databases until the full update is complete.

### Checking the installed system

After migrating and rebooting, check the result

```bash
cat /usr/share/furros/build-version
furros-update --status
furros-update --history
furros-update --verify-keys
furros-update --verify-boot
```

The `--verify-keys` command checks the installed certificate, the lists of trusted and revoked keys and a readable copy of the public pacman database. It lists any `.pacnew` files found for `pacman.conf` and for the Arch and FurrOS mirror lists. The settings stay in place. The check does not download packages and does not confirm that the mirror is up to date.

[Pacman marks revoked keys as disabled](https://man.archlinux.org/man/pacman-key.8.en). If the old key is not in the local keyring, a `No public key` line may appear while the list is processed. Compare the fingerprint of the active key with the one published for the release. If it is unconfirmed or disabled, or the old key is still active, stop the update and save the output. Do not disable signature checking. Details about the statuses are in the [GnuPG output description](https://github.com/gpg/gnupg/blob/master/doc/DETAILS).

Before merging a `.pacnew` file, compare it with the active file. The offline image's template may contain only a comment. It does not replace the list of network mirrors.

## Archived scenarios

The following instructions are useful for understanding the log of an unfinished old migration. To install the current version, use the [single 4.7 migrator](#migrating-to-47-for-arch).

## Migrating to the 4.3 branch

Back up your data and test booting from a Live USB.

This migrator moves supported old installations to version **1.0-beta.4.3**. The `furros-update` command uses the configured mirrors. The mirror list in the 4.2 and 4.3 packages is tied to 4.2, so the command finishing successfully does not by itself confirm a move between versions. Without its own unfinished log, the migrator stops before contacting the repository.

| Original installation | What to do |
|---|---|
| 4.3.2.1 R4b on Arch | Use `furros-update`. If the standard 4.2 or 4.3 addresses remain after migrating, [run the R4b migrator again](R4.md) |
| 4.3 or 4.3.2 on Arch | After the old migration is complete and you have rebooted, [update the base packages to R4b](R4.md) |
| 4.2 and older, standard Arch kernel and GRUB | First run the [compatibility check](#check-the-system) |
| Old FurrBoot on UEFI | Boot the FurrBoot entry from the UEFI menu and run the check below |
| Old FurrOS or CachyOS kernel on Legacy BIOS | Run the check with `--check`. The two-stage migration needs a clearly identifiable GRUB for BIOS, or Limine on a mounted FAT partition |

For a regular 4.2 with standard Arch and GRUB, migration through the signed 4.3 migrator is confirmed. For early betas, the check of the profile, signatures and booting determines whether it is suitable. Installations with FurrOS files copied from the ISO may have shipped without the `[furros]` repository. In that case `furros-update` updates packages from the repositories already connected and reports that FurrOS is missing if the `furros-branding` package is installed. Migrating to 4.5 Arch with a single command requires a signed channel available to the installed updater, and testing the migration from every listed source version. 4.5 Ubuntu LTS is installed separately from its own image and uses APT.

For the 4.3.2.1 R4b base packages, there is a [scenario from 4.3 and 4.3.2](R4.md).

## Checking the migration to R4b

The full path from the original Beta 3 and Beta 4 images through 4.3 to R4b was tested in two UEFI virtual machines. In both cases, rebooting through FurrBoot, running `furros-update`, checking the checksum of a file in the home directory and reaching the login screen all worked. On Beta 3, the FurrOS packages from the ISO were kept; on Beta 4, the installer updated them during installation. The original images of Beta 1 and Beta 2 are not available, and a full migration from them has not been tested.

In the 4.2 test, the original version was reproduced by installing seven signed 4.2 packages in the guest system. After the first stage, the migrator asked for a reboot. We chose the standard Arch kernel in FurrBoot and ran the same migrator again. After migrating to 4.3 and rebooting once more, we tested the R4b migrator. We separately tested migrating from the 4.3.2 packages, running it again and updating the base through `furros-update`.


## Running the Legacy migrator

The commands below apply to a saved copy of the old migrator and its signature. For a new installation or update, use the [4.7 instructions](../../docs/4.7.md).

~~~bash
file=FurrOS-Migrate-Legacy-to-4.3.sh
echo "e8c2a3bf280ca333131b2d14296cdd4ee90f992e606ba36ffc1a9bf7ceba90cd  $file" | sha256sum -c - &&
  gpgv --keyring "$PWD/furros-iso-signing.gpg" "$file.sig" "$file" &&
  sudo bash "$file" --check
~~~

Only after a successful check, run `sudo bash FurrOS-Migrate-Legacy-to-4.3.sh`. If the migrator asks for a reboot, choose the standard Arch kernel and run it again from the same folder. If there is an error, save the output, do not continue the migration and go back to the last working boot entry. When it finishes, check `uname -r`, the network and logging in to the desktop again.

The migrator checks HTTPS Arch mirrors in parallel. It prefers a more recent `extra.db` database and picks the fastest mirror when the dates are equal. Mirrors without a date are kept as fallbacks. If a package or signature file is unavailable, the migrator retries the download from another mirror before installation starts. The plan, keyring and signature checking stay the same. The list for checking and installing is printed in the log. Local tests of mirror ordering and the Pacman configuration are run with `python3 tools/migration/test_mirrors.py`.

## Continuing after an error

- `--inspect` shows the local profile and stage. `--check` checks the signatures and the plan without installing packages. Both modes create a log and stop checking if another instance of the migrator is changing the system.
- In apply mode, packages from the confirmed plan are first downloaded to the standard cache. The same verified indexes and an isolated keyring are used for installation. If a mirror has stopped serving the required version, repeat the check to get a new plan.
- If the Pacman transaction already got as far as saving all the packages, the next run checks the installed versions and continues preparing the boot or configuration. Package installation is repeated only when the migrator cannot confirm the previous transaction. The logs are in `/var/lib/furros-migration/4.3`. Do not delete them until you have tested booting.
- Before making changes, the migrator checks that the `/boot` file system is mounted according to `fstab` and that the ESP matches the GPT PARTUUID of the current UEFI entry. On a repeat run these identifiers are compared with the backup. Booting through another ESP, an unmounted `/boot` or a changed partition stops the migration.
- The backup archives of `/boot` and of a separate ESP are checked before the migration finishes. If the `filesystem` package replaced `os-release` before the FurrOS hook ran, the migrator can continue from the saved system information, but only on the same root partition and subvolume.
- If the firmware reports that Secure Boot is on, the migrator stops. The current procedure does not support a custom scheme for signing boot files. [UEFI specification](https://uefi.org/specs/UEFI/2.10/03_Boot_Manager.html)
- If the FurrBoot menu could not be updated, keep the working boot entry and run it again from the same verified archive. The kernel selection setting is restored if generating the menu fails. If you cannot boot, use a Live USB and the backups of the root, Pacman database and boot files that you prepared in advance.

The migrator fixtures are run with `PYTHONPATH=tools/furros_data python3 -m unittest discover -s tools/migration`. They simulate interrupted transactions, checking a mounted ESP, kernel selection and signatures. Booting an updated system is tested separately on a virtual or test disk.

To build the single-file script from a release commit, give the directory containing the signed `furros-4.3-migration.tar.gz` and the ISO key:

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
bash tools/migration/build-standalone.sh /path/to/signed FurrOS-4.3-Migrate.sh
sha256sum FurrOS-4.3-Migrate.sh
```


## Archived instructions for the 4.2 migrator


The regular migration mode is for FurrOS x86_64 with the Arch `linux` kernel and GRUB. It recognizes installations with the old `[furros]` and installations whose theme files were copied from the ISO. For builds with an old base and FurrBoot, there is a `--from-legacy` mode. The check allows `nvidia-open` when the standard Arch kernel is booted, without FurrOS/CachyOS kernel packages or CachyOS repositories in the FurrBoot profile. If the NVIDIA module is not loaded, having `nvidia-utils`, `lib32-nvidia-utils`, `nvidia-settings` or `nvidia-prime` installed does not by itself prevent migration. Pacman checks the dependencies of these packages. For now, the migrator stops on installations with Deepin packages.

NVIDIA DKMS needs `dkms` and `modinfo`. Before installing, the migrator compares the versions of `linux` and `linux-headers`, taking the Pacman plan into account. Before rebooting, it checks the module for the kernel named in the `linux` package and compares it with the NVIDIA libraries, including the 32-bit ones. If the headers are intact and the driver is suitable, the script does not ask to reinstall the same headers after the reboot. You can still update them together with the kernel. The [4.6 check results](../../docs/4.6-checks.md) include building the module in a virtual machine. Testing display output requires a physical graphics card.

The final list of supported versions is published based on checks on installed systems. Until then, use the migrator only on a test installation with a backup.

## Running it

1. Compare the full fingerprint of the public release key with the project's official publication. The key file must contain exactly one primary key.
2. Check the archive signature and unpack it only if the check succeeds.

   ```bash
   gpg --show-keys --with-fingerprint furros-iso-signing.gpg
   gpgv --keyring "$PWD/furros-iso-signing.gpg" \
     furros-4.2-migration.tar.gz.sig furros-4.2-migration.tar.gz &&
     mkdir furros-4.2-migration &&
     tar -xzf furros-4.2-migration.tar.gz -C furros-4.2-migration
   ```

3. Go to the unpacked directory and check the plan.

   ```bash
   cd furros-4.2-migration
   sudo bash ./furros-migrate-4.2.sh --check
   ```

4. If the check passed and your scenario is on the published list of supported ones, run `sudo bash ./furros-migrate-4.2.sh`. Reboot after a successful migration and check `furros-update`.

The migrator keeps copies of the configuration and of the affected files that have no owner in `/var/lib/furros-migration/4.2`. After a failed transaction, fix the reported cause and run it again from the same verified archive. Do not bring back a revoked key. User directories and disk partitions are not part of the migration.

With `sudo bash ./furros-migrate-4.2.sh --inspect`, you can check the installed version, bootloader, kernel and packages without access to the repository. This step does not update the system.

Each run creates a separate log in `/var/log/furros-migration/` and prints its path. The log contains the stages, the verified package versions and signatures, commands, Pacman output and the reason for stopping. Only root can read the log. Before sending it, check which local paths and system information it contains.

After an error, the interactive `FurrOS-4.2-Migrate.sh` offers to prepare a report. When run through `sudo`, it saves a user-readable copy, `furros-migration-report-*.txt`, in the home folder. Check this file and attach it to the issue at the link shown by the script.

The new versions of the FurrOS services, hooks and scripts take effect. You can see the old versions in the backup. The KDE input, Konsole and splash screen settings are kept. New values for these files are placed next to them with the `.furros-4.2` suffix if they differ. The active Firefox settings are merged with the release policy that turns off telemetry.

## Early FurrOS builds based on CachyOS

The `--from-legacy` mode is for an installed FurrOS x86_64 with FurrBoot on UEFI, GRUB for BIOS, or Limine on BIOS. It works in two runs. Check the configuration and signatures in `--check` mode, then back up the test system.

```bash
sudo bash ./furros-migrate-4.2.sh --from-legacy --check
sudo bash ./furros-migrate-4.2.sh --from-legacy
```

The first run reinstalls the base packages from the official Arch repositories, installs the standard `linux` kernel and adds it to the FurrBoot menu. The old kernel stays available. If any installed CachyOS components have no replacement in the official repositories, the migrator stops and prints a list.

When you see the message that the first stage is complete, reboot, choose **Standard kernel** in FurrBoot and repeat `sudo bash ./furros-migrate-4.2.sh --from-legacy`. The second run checks the active kernel and updates the FurrOS packages. After that, FurrBoot offers the standard kernel by default. The FurrBoot entry in the UEFI menu keeps its name.

On BIOS, choose the standard Arch kernel (`linux`) in the existing GRUB or Limine menu and repeat the same command after booting. If the migrator finds several possible bootloaders, check which one this PC uses before continuing.

### Two "FurrOS" entries instead of "Standard kernel"

Once Arch `linux` has been set as the main kernel, FurrBoot shows it on the main screen under the name **FurrOS** with the label **Standard kernel**. Two entries in the kernel list may have the same name. Choose by the label on the main screen. If there is no label and no separate standard kernel entry either, save a report and stop.

Check the running kernel and the owner of its files. The last two commands must both print `linux`.

~~~bash
uname -r
cat "/usr/lib/modules/$(uname -r)/pkgbase"
pacman -Qqo "/usr/lib/modules/$(uname -r)/pkgbase"
~~~

Having the `linux` package installed is not enough. The migration continues only after that kernel has been booted. Keep the installed CachyOS (`linux-cachyos` or the earlier `linux-furros`) and Zen kernels for recovery.

## Building the signed 4.3 archive

Set the parameters of both release keys and of the repository from `BUILD.md`. From a clean release checkout, run:

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
bash tools/migration/build.sh /path/to/out-signed
```

The builder exports only public keys, places the repository key and its fingerprint inside the archive and checks the archive signature with the release key. The user needs the release key fingerprint from a separate trusted channel.

For separate signing on Windows, set `FURROS_REPO_PUBLIC_KEY` to the path of the public repository key, `FURROS_REPO_SIGNER` to its full fingerprint, and the `FURROS_REPO_URL` address. Prepare the archive without private keys:

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
bash tools/migration/build.sh /path/to/out --prepare
```

Move this archive to the signing machine, create `furros-4.3-migration.tar.gz.sig` with the ISO key and check the signature with the public ISO key before publishing.

## Testing both scenarios before a release

If the EFI variables are unavailable, the log distinguishes between a missing UEFI interface, an error reading the variables and a missing BootCurrent entry. If the efivarfs mount point exists, the migrator can temporarily mount it for reading in a separate mount namespace. The migration continues after checking the current FurrBoot entry and that the EFI partition matches.

The same `--check` command selects the profile automatically from the installed packages, enabled repositories and saved migration stage. `--from-legacy` is still available for an explicit choice. For the FurrBoot profile, the EFI partition must match the GPT PARTUUID of the BootCurrent entry. Signatures and dependency resolution are checked with a temporary database and a temporary keyring. For the old profile, the result of the first check applies to the first stage. After moving to the standard kernel, run `--check` again for the second stage.

In the old profile, the first stage moves to the Arch repositories and disables the previous CachyOS repositories. Other third-party repositories do not take part in the migration but are kept in the final user configuration. The original configuration stays in the backup. Separately check packages missing from the new source for compatibility and continued support. In particular, the preserved FurrBoot and the old kernel from the 4.2 test channel are not updated. The standard Arch kernel becomes the main one only after its boot is checked in the second stage. Keep the old FurrBoot entry and the Windows entry.

Before applying the migration, create a consistent snapshot of the system subvolumes or a full backup. It must include the Pacman database, the system keyring and the configuration. Keep the copy separate from the root being restored and check that you can access it from a rescue environment. The migrator also saves `/boot`, the mounted ESP, the mount map and UEFI information in `/var/lib/furros-migration/4.2/boot-recovery`. Copy this directory to the recovery media. When rolling back, restore the root and the Pacman database from the same point, restore the affected boot files on the original partitions by UUID/PARTUUID and check the boot order against `efibootmgr.txt`. On a shared ESP, keep unrelated files, including those of Windows. The root is restored from a rescue environment.

| Test setup | What to check |
| --- | --- |
| First beta on CachyOS, FurrBoot, two kernels, Windows on another ESP | Automatic selection of the old profile, migration to official Arch packages, first boot of the standard kernel, the second stage, the final version 4.2 and booting both OSes. |
| 4.1 on plain Arch, standard kernel, GRUB | Automatic selection of the standard profile, a single apply run, the 4.2 update, a normal boot, and keeping packages, user files and configuration. |
| Error after the base is installed or while the menu is generated | A repeat run restores the menu without repeating the first-stage transaction, if the transaction was committed. |
| Damaged signature, another ESP, incompatible dependency | Stops before changing the installed packages. |
| Failed boot or interrupted update | Recovery from a backup, checking that the old FurrOS and Windows start. |

Support for both original systems is confirmed by runs on copies of really installed systems and by testing rollback. The result of checking the plan does not by itself confirm booting.

## A single file for the user

`bash FurrOS-4.2-Migrate.sh` starts the check and asks you to confirm the installation. To see the plan, use `--check`. The script asks for sudo once per run. On an old FurrOS, after the first stage you need to reboot, choose "Standard kernel" and run the same command. On the standard Arch and GRUB profile, no intermediate restart is needed.

The terminal shows the percentage of signature checking and installation. Waiting for the network and generating boot files are shown as separate stages. Detailed output is saved to a log at the given path. The migrator does not run AUR updates.

To build the file from the current source, using the verified parameters and the public repository key from the signed archive:

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
bash tools/migration/build-standalone.sh outputs/beta-4.3-migration outputs/FurrOS-4.3-Migrate.sh
```

The builder checks the signature of the original archive and the pinned fingerprint of the ISO key. The single file uses the local version of the migrator. Its checksum protects the attachment from damage. For public release, sign the finished single file with the release key.

When moving to the Arch repositories, the migrator keeps an explicit `LocalFileSigLevel` rule for local packages. If an early build lost this rule in the first stage, the second stage takes it from `pacman.conf.before`. An explicit setting in the active config takes priority. The `[furros]` repository still requires trusted signatures for packages and the index.

The old `furrboot` and `linux-furros` stay for booting and recovery. Because the 4.2 test channel does not publish them, an AUR helper may report that they are missing from the AUR. This message does not by itself prevent booting and does not require removing the packages.


## Testing the package update

In an isolated Arch container, the standard command from the 4.2 package checked against the signed 4.2 database and left branding at version `1.0.r202612091659-1`. To test the move from 4.3.2 to 4.3.2.1, we used a copy of the signed R4b database and seven entries of installed 4.3.2 packages. Pacman updated branding to `1.0.r202612150306-1`. A repeat transaction required no changes.

The test checked the FurrOS packages from a local mirror. The pyside6, qt6-webengine, openssh, polkit, ufw and noto-fonts-cjk dependencies were treated as installed. This test did not check booting the system or updating the Arch packages. A full migration from Beta 1–4 with the standard command is not confirmed.
