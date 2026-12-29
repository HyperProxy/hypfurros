#!/usr/bin/env python3
"""Upgrade a package-managed FurrOS Arch installation to the split 4.7 package set."""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
TARGET = "1.0-beta.4.7"
LEGACY_SHA256 = "6b01a99124e4f13fdcc7a733e145407b589ab690cc6d7ba79fca24278a124dd8"
STATE = Path("/var/lib/furros-migration")
PENDING = STATE / "arch-47-running"
BOOT = Path("/proc/sys/kernel/random/boot_id")
GUARD = STATE / "arch-47-reboot"
UPDATER = Path("/usr/local/bin/furros-update")
PACMAN = "/usr/bin/pacman"
BEFORE = HERE / "channel_46.py"


def sibling(path):
    return SimpleNamespace(**runpy.run_path(str(path)))


old = sibling(BEFORE)
MODULE = HERE / "release_channel.py"
channel = sibling(MODULE if MODULE.is_file() else HERE.parents[1] / "src/update-center/release_channel.py")
guided = sibling(HERE / "migrate_all.py")
require = old.require
URLS = tuple(f"https://{host}/repo/{TARGET}/x86_64" for host in old.HOSTS) + (f"{old.RELEASES}/v{TARGET}",)
OWNERS = {
    UPDATER: "furros-update",
    old.BRAND: "furros-core",
    old.CENTER: "furros-control-center",
    Path("/usr/local/bin/furros-report"): "furros-report",
}


def route(text, interrupted, complete):
    fields = old.release(text)
    bases = fields.get("ID_LIKE", "").split()
    if "ubuntu" in bases or (bases and "arch" not in bases and fields.get("ID") != "arch"):
        raise ValueError("This release is only for FurrOS Arch.")
    if fields.get("ID") == "furros" and fields.get("VERSION_ID") == TARGET and "arch" in bases:
        return "current"
    stage = guided.stage(text, interrupted, complete, False)
    if stage in ("arch", "done"):
        return "arch"
    if stage in ("legacy", "r4") and not (interrupted and not complete) and old.early_native(fields):
        return "arch"
    require(stage == "legacy", "The owners of system files are not confirmed. Check pacman -Dk first.")
    return "legacy"


def local_packages():
    return dict(line.split(" ", 1) for line in old.lines(PACMAN, "-Q")
                if line.startswith(("furros-", "nvidia-580xx-utils ")) and " " in line)


def verified_install(version, packages):
    require(old.ordinary(old.BRAND) and old.BRAND.read_text().strip() == version,
            "The version in build-version does not match os-release.")
    require(old.ordinary(old.ARCH_TRUST) and old.ARCH_TRUST.read_text().strip().upper() == f"{old.SIGNER}:4:"
            and old.ordinary(old.ARCH_KEY), "Check the installed FurrOS repository key.")
    require(old.ordinary(UPDATER) and os.access(UPDATER, os.X_OK), "The standard furros-update is missing.")
    if version != TARGET:
        require(old.BASE_PACKAGES <= packages.keys() and old.lines(PACMAN, "-Qqo", str(UPDATER)) == ["furros-branding"],
                "Could not confirm the packages of the original version.")
        return
    for path, name in OWNERS.items():
        if name in {"furros-control-center", "furros-report"} and "furros-branding" not in packages:
            continue
        require(name in packages and old.ordinary(path) and old.lines(PACMAN, "-Qqo", str(path)) == [name],
                f"Check file {path} and package {name}.")
    if "furros-branding" in packages:
        require(channel.SPLIT_PACKAGES - {"furros-desktop"} <= packages.keys(),
                "The migration is not complete. Check the FurrOS packages and the pacman log.")
    # A successful transaction does not imply a successful package scriptlet.
    # Check the effective trust database with the helper in the signed migrator.
    trust = subprocess.run(["/usr/bin/python3", "-I", str(HERE / "update_keys.py")])
    require(trust.returncode == 0,
            "Could not confirm the pacman keys. Run furros-update --verify-keys and check the log.")


def verify_target(url, work, packages):
    db = work / "furros.db"
    sig = work / "furros.db.sig"
    old.fetch(url + "/furros.db", db)
    old.fetch(url + "/furros.db.sig", sig)
    old.verify(old.ARCH_KEY, [sig, db])
    listing = subprocess.check_output(["/usr/bin/bsdtar", "-xOf", str(db), "*/desc"],
                                      text=True, timeout=15)
    index = channel.index_descriptions(listing)
    core = channel.require_split(index)
    for name in sorted(channel.SPLIT_PACKAGES.intersection(packages)):
        require(channel.compare_version("arch", index[name]["%VERSION%"], packages[name]) >= 0,
                f"The version of {name} on the mirror is older than the installed one.")
    filename = core["%FILENAME%"]
    package = work / filename
    signature = work / (filename + ".sig")
    old.fetch(url + "/" + filename, package, limit=32 * 1024 * 1024)
    require(hashlib.sha256(package.read_bytes()).hexdigest() == core["%SHA256SUM%"],
            "The furros-core hash does not match the signed index.")
    old.fetch(url + "/" + filename + ".sig", signature)
    old.verify(old.ARCH_KEY, [signature, package])
    require(old.lines("/usr/bin/bsdtar", "-xOf", str(package), "usr/share/furros/build-version") == [TARGET],
            "The signed package specifies a different system version.")
    return hashlib.sha256(db.read_bytes()).hexdigest()


def sources():
    configured, before = channel.managed_arch()
    require(before and configured, "Check the signatures and [furros] sources. Custom settings were kept.")
    require(not (old.SYNC.parent / "db.lck").exists(), "Finish the other pacman operation.")
    subprocess.run([PACMAN, "-Dk"], check=True, timeout=60)
    return configured, before


def choose(packages):
    errors = []
    for url in URLS:
        try:
            with tempfile.TemporaryDirectory(dir="/var/tmp") as tmp:
                digest = verify_target(url, Path(tmp), packages)
                print("4.7 signature confirmed ·", url, digest, flush=True)
                return url
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            errors.append(f"{url} — {error}")
    raise RuntimeError("There is no verified 4.7 source.\n" + "\n".join(errors))


def connect(before, first):
    after = channel.source_data("arch", [first, *(url for url in URLS if url != first)])
    if before == after:
        old.expire()
        return after
    backup = old.ARCH_LIST.with_name(old.ARCH_LIST.name + ".before-47")
    saved = old.existing(backup)
    if saved is None:
        old.atomic(backup, None, before[old.ARCH_LIST])
    else:
        require(saved == before[old.ARCH_LIST] or set(before[old.ARCH_LIST].splitlines())
                == set(after[old.ARCH_LIST].splitlines()), f"Check the previous copy {backup}.")
    channel.activate(before, after)
    return after


def update(before, version, packages, first):
    import fcntl
    journal = HERE / "update_journal.py"
    subprocess.run(["/usr/bin/python3", "-I", str(journal), "init"], check=True)
    fd = os.open("/run/furros-update", os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("A system update is already running. Wait for it to finish.") from None
        apply_locked(before, version, packages, first, fd)
    finally:
        os.close(fd)


def run_updater(fd):
    env = dict(os.environ, FURROS_KEEP_UPDATE_CHANNEL="1", FURROS_UPDATE_FD=str(fd))
    env["LANG"] = env.get("LANG") or "C.UTF-8"
    subprocess.run(["/usr/bin/bash", str(HERE / "furros-update")], cwd="/", env=env,
                   pass_fds=(fd,), check=True)


def apply_locked(before, version, packages, first, fd):
    require(sources()[1] == before and old.installed("arch") == version and local_packages() == packages,
            "The system changed during the check. Run this again.")
    baseline = old.package_state("arch")
    STATE.mkdir(mode=0o700, exist_ok=True)
    require(not PENDING.is_symlink(), "Check the migration state.")
    PENDING.touch(mode=0o600)
    after = connect(before, first)
    try:
        require(channel.managed_arch()[1] == after, "pacman did not pick up the mirror list.")
        run_updater(fd)
        require(old.release(old.OS_RELEASE.read_text()).get("VERSION_ID") == TARGET, "The migration is not complete yet.")
        verified_install(TARGET, local_packages())
        sources()
    except BaseException:
        if baseline and old.package_state("arch") == baseline and old.installed("arch") == version:
            if after != before:
                channel.activate(after, before)
            PENDING.unlink()
            print("The previous sources were kept.", file=sys.stderr)
        else:
            print("Packages have changed. Check furros-update --status and repeat the command.", file=sys.stderr)
        raise
    PENDING.unlink()
    print("FurrOS 4.7 is installed. Reboot. For future updates, use furros-update.")
    print("After rebooting, check the keys and boot with "
          "furros-update --verify-keys and furros-update --verify-boot.")


def migrate(check):
    complete = guided.JOURNAL / "guided-complete"
    previous = STATE / "4.2" / "legacy-boot"
    require(not previous.is_symlink() and (not previous.exists() or previous.read_text().strip() == "complete"),
            "Finish the started 4.2 bootloader migration first.")
    text = old.OS_RELEASE.read_text()
    action = route(text, guided.JOURNAL.exists(), old.ordinary(complete) and complete.read_text().strip() == "4.3")
    boot_id = BOOT.read_text().strip()
    require(boot_id and not any(g.is_symlink() or g.is_file() and g.read_text().strip() == boot_id
                                for g in (GUARD, guided.GUARD, guided.PREVIOUS_GUARD)),
            "Reboot first, then repeat the same command.")
    if action == "legacy":
        script = HERE / "legacy.sh"
        require(hashlib.sha256(script.read_bytes()).hexdigest() == LEGACY_SHA256, "Wrong checksum of the migration component.")
        print("Preparing the old system's bootloader for the migration to 4.7.", flush=True)
        guided.execute(["/usr/bin/bash", str(script)] + (["--check"] if check else []), "legacy", "4.3")
        if not check:
            STATE.mkdir(mode=0o700, exist_ok=True)
            old.atomic(GUARD, old.existing(GUARD), (boot_id + "\n").encode())
            print("Reboot and repeat this command. If the standard Linux kernel is required, choose Other kernels → Standard kernel (linux).")
        return
    version = old.release(text)["VERSION_ID"]
    packages = local_packages()
    verified_install(version, packages)
    if action == "current":
        if PENDING.exists():
            require(not PENDING.is_symlink(), "Check the migration state.")
            print("Only the check of the previous migration remains. Run furros-update --status.")
            if not check:
                subprocess.run([str(UPDATER)], check=True)
                verified_install(TARGET, local_packages())
                PENDING.unlink()
        else:
            print("FurrOS 4.7 is installed. Use furros-update.")
        return
    _, before = sources()
    first = choose(packages)
    if "nvidia-580xx-utils" in packages:
        print("NVIDIA 580xx detected. Compatibility with Xorg will be checked before packages are replaced.")
    if check:
        print("Check complete. The packages and mirror list were not changed.")
        return
    require(input("Save your important files. To migrate to 4.7, type 4.7: ").strip() == "4.7", "Canceled.")
    update(before, version, packages, first)


def main(args):
    require(args in ([], ["--check"]), "Only the --check option is allowed.")
    require("systemd.volatile=overlay" not in Path("/proc/cmdline").read_text().split(),
            "Temporary snapshot. Save your files separately and choose the regular FurrOS entry in the boot menu.")
    require(os.geteuid() == 0 and os.uname().machine == "x86_64" and not STATE.is_symlink()
            and not Path("/run/archiso").exists() and not Path("/usr/share/furros/ubuntu-live").exists(),
            "Run this with sudo on an installed FurrOS Arch x86_64.")
    import fcntl
    with open("/run/furros-migration.lock", "a", opener=lambda path, flags:
              os.open(path, flags | os.O_NOFOLLOW, 0o600)) as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another instance of the migrator is already running.") from None
        migrate("--check" in args)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RuntimeError, EOFError, subprocess.SubprocessError) as error:
        sys.exit(f"Migration to 4.7 stopped. {error}")
