#!/usr/bin/env python3
"""One entry point for legacy Arch and pinned Arch/Ubuntu installations."""
import hashlib
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOGS = Path("/var/log/furros-migration")
STATE = Path("/var/lib/furros-migration")
JOURNAL = STATE / "4.3"
BOOT = Path("/proc/sys/kernel/random/boot_id")
GUARD = STATE / "preview-46-reboot"
PREVIOUS_GUARD = STATE / "preview-45-reboot"
OS_RELEASE = Path("/etc/os-release")
LEGACY_HASH = "a86be1e888defc7d0abfac2b7b179c707abebbe9f77f4fd8c0ec18ccef46097e"
R4 = "1.0-beta.4.3.2.1"
TARGET = "1.0-beta.4.6"


def stage(release, journal, complete, retry):
    fields = {k: v.strip("\"'") for k, _, v in
              (s.partition("=") for s in release.splitlines())}
    if journal and not complete and fields.get("ID") == "arch":
        return "legacy"
    if fields.get("ID") != "furros":
        raise SystemExit("An installed FurrOS is required.")
    version = fields.get("VERSION_ID")
    bases = fields.get("ID_LIKE", "").split()
    if "ubuntu" in bases:
        if "arch" in bases or version != "26.04" or fields.get("VERSION_CODENAME") != "resolute":
            raise SystemExit("Unsupported Ubuntu base. Settings were not changed.")
        if fields.get("FURROS_VERSION") == TARGET and not retry:
            return "done"
        return "ubuntu"
    if bases and "arch" not in bases:
        raise SystemExit("Could not identify the FurrOS base.")
    if version == TARGET:
        return "arch" if retry else "done"
    if version in (R4, "1.0-beta.4.5"):
        return "arch"
    if version == "1.0-beta.4.3.2":
        return "r4"
    if version == "1.0-beta.4.3" and (not journal or complete):
        return "r4"
    if ((version == "1.0" and fields.get("BUILD_ID") == "rolling")
            or re.fullmatch(r"1\.0-beta\.(?:[1-3](?:\.\d+)*|4(?:\.[0-2](?:\.\d+)*)?)", version or "")
            or (version == "1.0-beta.4.3" and journal and not complete)):
        return "legacy"
    raise SystemExit("Unsupported FurrOS version. Downgrading is not performed.")


def detect():
    retry = (STATE / "preview-46-running").exists()
    marker = JOURNAL / "guided-complete"
    complete = marker.is_file() and not marker.is_symlink() and marker.read_text().strip() == "4.3"
    release = OS_RELEASE.read_text()
    step = stage(release, JOURNAL.exists(), complete, retry)
    if step == "done":
        channel = runpy.run_path(str(HERE / "channel_46.py"))
        fields = channel["release"](release)
        if fields.get("VERSION_ID") == TARGET and "arch" in fields.get("ID_LIKE", "").split():
            if channel["needs_arch_boot_update"](fields) or channel["arch_mirror_repair"]() or channel["incomplete_channel"]("arch"):
                return "arch"
        if "ubuntu" in fields.get("ID_LIKE", "").split() and (channel["ubuntu_mirror_repair"]() or channel["incomplete_channel"]("ubuntu")):
            return "ubuntu"
        return step
    if step not in ("legacy", "r4") or (JOURNAL.exists() and not complete):
        return step
    previous = STATE / "4.2" / "legacy-boot"
    if previous.is_symlink() or (previous.exists() and previous.read_text().strip() != "complete"):
        raise SystemExit("Finish the started 4.2 bootloader migration first.")
    # -I removes the payload directory from sys.path. Load only the sibling
    # included in the verified launcher, never an ambient Python module.
    channel = runpy.run_path(str(HERE / "channel_46.py"))
    if channel["early_native"](channel["release"](release)):
        return "arch"
    return step


def legacy_logs():
    if LOGS.is_symlink():
        return set()
    return {p for p in LOGS.glob("migration-*.log") if not p.is_symlink() and p.is_file()}


def execute(cmd, step, name):
    before = legacy_logs() if step == "legacy" else set()
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as error:
        if step != "legacy":
            raise
        if error.returncode == 20:
            raise SystemExit("Booting through FurrBoot is expected. Repeat the command after that.") from None
        if error.returncode == 21:
            # A declined transaction must not create a pending reboot guard.
            raise SystemExit(0) from None
        message = f"Migration to {name} stopped (code {error.returncode})."
        logs = legacy_logs() - before
        if len(logs) == 1:
            log = logs.pop()
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 8192))
                lines = stream.read(8192).decode(errors="replace").strip().splitlines()
            if lines and any("ERROR Migration stopped" in line for line in lines):
                reason = lines[-1].removeprefix("MigrationError: ")
                message += "\nReason: " + "".join(c for c in reason if c.isprintable())[:800]
            message += f"\nLog of this run: {log}"
        else:
            message += "\nSave the lines above, starting with the first error."
        raise SystemExit(message) from None


def run(check):
    step = detect()
    if step == "done":
        print("4.6 is already installed. Use furros-update for updates.")
        return
    boot = BOOT.read_text().strip()
    if not boot or any(g.is_file() and g.read_text().strip() == boot for g in (GUARD, PREVIOUS_GUARD)):
        raise SystemExit("Reboot first, then repeat the same command.")
    names = {"legacy": "4.3", "r4": "R4b", "arch": "4.6 Arch", "ubuntu": "4.6 Ubuntu"}
    print("Next stage:", names[step], flush=True)
    if step == "legacy":
        script = HERE / "legacy.sh"
        if hashlib.sha256(script.read_bytes()).hexdigest() != LEGACY_HASH:
            raise SystemExit("The Legacy checksum does not match.")
        cmd = ["/usr/bin/bash", str(script)]
    elif step == "r4":
        cmd = [sys.executable, "-I", str(HERE / "migrate_r4.py")]
    else:
        cmd = [sys.executable, "-I", str(HERE / "channel_46.py"), step]
    if check:
        execute(cmd + ["--check"], step, names[step])
        return
    STATE.mkdir(mode=0o700, exist_ok=True)
    running = STATE / "preview-46-running"
    if running.is_symlink() or GUARD.is_symlink():
        raise SystemExit("Check the migrator's state files.")
    if step in ("arch", "ubuntu"):
        running.touch()
    execute(cmd, step, names[step])
    if step in ("arch", "ubuntu"):
        running.unlink()
        return
    GUARD.write_text(boot + "\n")
    print("Reboot, check that you can log in and repeat the same command. "
          "If the migrator asked for the standard Arch kernel, choose it when booting.")


if __name__ == "__main__":
    os.environ["PATH"] = "/usr/bin:/bin"
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("Only the --check option is allowed.")
    if (os.geteuid() != 0 or os.uname().machine != "x86_64" or
            Path("/run/archiso").exists() or Path("/usr/share/furros/ubuntu-live").exists() or
            Path("/var/lib/pacman/db.lck").exists() or STATE.is_symlink()):
        sys.exit("Run this with sudo on an installed FurrOS x86_64 after other updates have finished.")
    try:
        import fcntl
        # A second launch must not replace mirrors during a pending transaction.
        with open("/run/furros-migration.lock", "a", opener=lambda p, flags:
                  os.open(p, flags | os.O_NOFOLLOW, 0o600)) as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                sys.exit("Another instance of the migrator is already running.")
            run("--check" in sys.argv)
    except subprocess.CalledProcessError as error:
        sys.exit(f"Migration stopped (code {error.returncode}). Check the message above.")
    except OSError as error:
        sys.exit(f"Migration stopped. {error}")
