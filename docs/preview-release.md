# Archive: preparing the FurrOS 4.6 prerelease

For the current release, use the [4.7 build and check procedure](4.7.md#build-checks). The old jobs and file names below belong to the archived process.

> Archived instructions for the 4.6 series. The image set, manifest and check procedure have changed for the [Arch 4.7 candidate](4.7.md).

Publishing is meant for a `v1.0-beta.4.6-rcN` candidate with the **Pre-release** flag. The `main` branch and the tag must point to the same verified commit. Do not move existing tags. The stable release remains available as Latest.

## Building

1. Choose a new RC number in `tools/migration/preview-tag` before building the packages. Record the values of `VERSION`, the versions of both Rust programs, the package versions and `SOURCE_DATE_EPOCH`. Keep all intermediate directories, virtual disks, keys and caches outside Git.
2. Build the packages and the Arch Lite, Arch Offline and Ubuntu images by following the [instructions](../BUILD.md). Use each distribution's own package manager. Confirm the signatures of the databases and packages, and check the contents of Live and of the installed system. Make sure the Control Center executable is included in `furros-branding`.
3. Prepare the signed Arch source sets and both update repositories. `tools/update_feeds.py ARCH_DIR APT_DIR NEW_DIR` checks the metadata and generates the file lists. Compare `tools/arch-inputs-1.0-beta.4.6.json` and `tools/update-assets-1.0-beta.4.6.json` with the final bytes. Lite and Offline need separate build archives even when the package versions are the same.
4. Sign the complete ISOs with the project key. From the directory with the ISOs, `.sha256` and `.sig` files, assemble the parts with the command below. The paths are set in variables. The `ASSETS` directory and the `PINS` file must be new.

~~~bash
python3 tools/stage_preview.py "$BUNDLE" "$ASSETS" --keyring "$ISO_KEYRING" \
  --tag "$(cat tools/migration/preview-tag)" --manifest "$PINS"
~~~

Compare the new list with `tools/images-1.0-beta.4.6.json` and update it before building the EXE. It contains the sizes and SHA-256 of the images and parts, and control samples for checking the mirrors.

5. [Build the combined downloader](../BUILD.md#windows-downloader) and `FurrOS-Migrate-to-4.6.sh`. The downloader in the release must be named `FurrOS-Downloader-4.3.2.1-4.6.exe`. The migrator needs the previously verified 4.3 migration archive, its detached signature and the public key. For a new version, sign the final bytes of both programs with the ISO key. When using SignPath, finish Authenticode signing first, then calculate the hashes and create the detached GPG signatures.

~~~bash
bash tools/migration/build-46.sh "$MIGRATION_43" "$ASSETS/FurrOS-Migrate-to-4.6.sh"
~~~

## Checks before uploading

Put the parts of all three ISOs, the checksums and signatures of the complete images, the files of both repositories and the Arch archives in `ASSETS`. For the EXE and the script, add the file itself, `.sha256` and `.sig`. Subdirectories, empty files, links and unrelated files are rejected. Save the report separately.

~~~bash
python3 tools/verify_preview_stage.py "$ASSETS" --report "$REPORT"
~~~

The check compares the update hashes with the release file, checks the program signatures and reads each ISO from its parts in order, without starting or mounting it. When finished, it prints the migration command with the exact tag and SHA-256. The link will work after publication.

Test installation on a clean virtual disk and next to test NTFS. Save the logs and compare the control data on the ESP and NTFS after booting without the ISO. Testing Windows requires a separate setup with the system installed. Record the results of booting Live, installing, the first login, repeating the update and checking the bootloader separately.

## Checking the update mirrors

Prepare the `repo/1.0-beta.4.6` directory with `tools/update_feeds.py`. Serve the directory on a test setup first. Make sure all files of this candidate are fully available. The old channels keep serving their own versions until a separate decision is made to migrate them.

~~~bash
python3 tools/verify_update_mirrors.py --local-port 8080
~~~

A new directory alone is not enough to move Arch users over with the regular `furros-update`. The first source to respond in the old server list must have the complete set of 4.6 packages. If a pinned GitHub release comes first, change the channel with the single script. Ubuntu 4.5 systems with local APT also need the channel to be connected.

An old ISO may install a local pacman database with a newer date than the server's. Two different databases from reproducible archives may also end up with the same date. For a conditional request, the server sometimes returns `304` for the old database and `200` for the new signature. The signature of such a pair is rightly rejected. Turn off conditional responses for the mutable indexes and their signatures in the existing Nginx block. Keep the current access restrictions and header settings. Below is an example for a dedicated host whose root is the directory above `repo`.

~~~nginx
location ~ ^/repo/(?:1\.0-beta\.4(?:\.[0-9]+)*/)?x86_64/furros\.(?:db|files)(?:\.sig)?$ {
    if_modified_since off;
    etag off;
    add_header Last-Modified "" always;
    add_header Cache-Control "no-store" always;
}
~~~

Even with a `200` response, libcurl may discard an index based on its `Last-Modified` date if the local database is newer. The mirrors therefore also remove this header for the four index and signature files. On the test setup, switch only the R4b test path to the complete verified Arch directory. The command below compares the bytes with the manifest and sends conditional requests with the client's date.

~~~bash
python3 tools/verify_update_mirrors.py --local-port 8080 --rollout 1.0-beta.4.3.2.1
~~~

Repeat this for each path being moved. During an update, `furros-mirrorlist` may switch the system to `/repo/x86_64`. If that address returns 404 or old data, the first run of `furros-update` installs the new version, but the next one fails or gets the old index. That is why `--rollout` checks both the chosen path and `/repo/x86_64`. The `--rollout rolling` option checks only the shared path. Until the change of the shared channel for 4.6 is approved, use a separate address and the single migration script. Publish the complete directory in one operation and keep the previous version for rollback. On each mirror, clear the cache of exactly these indexes and signatures, including the CDN. Check the published channel with `python3 tools/verify_update_mirrors.py`. Without parameters it downloads all packages from three mirrors. For a quick check, use `--metadata-only` and `--host furros.xyz`. Never disable pacman signature checking.

## Monitoring the images

First check all three ISOs on every mirror. The service compares the sizes and the SHA-256 of three sections of each image. Do a full ISO check separately.

1. Install `tools/mirror_status.py` as `/usr/local/lib/furros-status.py` and the verified manifest `tools/images-1.0-beta.4.6.json` as `/usr/local/lib/furros-images-4.6.json`. Update the unit from `tools/monitor/furros-status.service`.
2. Run `systemctl daemon-reload` and `systemctl start furros-status.service`. Check the status page. The table must show two stable builds and three 4.6 RC2 images with results for each domain.
3. Check the installer and website links. You can remove the images of the previous prerelease after the links are switched. Keep the package repositories that installed systems still need.

## Publishing on GitHub

1. After testing, sign the commit and the tag. Create a draft prerelease, upload the verified files and add the migration command from the report to the description unchanged. Check the title, changelog, limitations and all links.
2. From an empty folder, run `python3 /path/to/tools/publish_preview.py DRAFT_ID COMMIT_SHA`. Check the generated `FurrOS-preview.json` and sign it with the ISO key. Upload the file and `FurrOS-preview.json.sig` to the same draft. The private key stays outside CI.
3. Wait until all checks for the current `main` commit finish successfully. Run **Publish signed FurrOS preview** with the numeric ID of the draft. To start automatically after the last check, you can set `FURROS_PREVIEW_DRAFT_ID` in advance. Clear the variable after publishing.
4. Confirm access without signing in, the selection of both versions in the EXE, the download of each ISO and that signed updates arrive from every listed source. Operation with the old channel is checked separately. Replacing files, the description, the tag or the commit requires checking and signing again.

## Trusted signing on Windows

The first move away from the test signature is done by hand. Once the certificate is issued, set up the protected `windows-combined-release` environment, the `SIGNPATH_API_TOKEN` secret and the `COMBINED_PUBLISHER_SHA256` variable containing the SHA-256 of the publisher certificate's DER in lowercase. The `downloader-combined/vX.Y.Z` tag must match `src/downloader/VERSION.combined`. Automatic updating requires a valid signature and a matching fingerprint. If the certificate is replaced, a manual move will be needed.
## Automatic ISO mirror sync

The Arch and Ubuntu ISO workflows attach the 700 MiB shards and checksums as
`furros-iso-parts-*` and `furros-ubuntu-iso-parts` artifacts. Production signing
and the sealed draft checks still apply before release publication.
Pass the unpacked artifact directories to `stage_preview.py` with repeated
`--built-parts` options. In this mode the bundle only needs the detached
production ISO signatures. Staging verifies the concatenated parts before
creating the release inventory.

On each download mirror, run the following command as the account that owns
the downloads directory, using Python 3.11+ and `gpgv`. The directory must be
the one served as `/downloads/` on that site.

```sh
python3 /opt/furros/tools/sync_iso_mirror.py /srv/furros/downloads
```

Schedule the command with a systemd timer or cron every five minutes. Use
`flock` for cron to avoid overlapping transfers. The mirror verifies the
release seal, each part's SHA-256, and the reconstructed ISO's SHA-256 and
OpenPGP signature with the pinned FurrOS key. The website reads
`/downloads/iso-current.json`, which is replaced atomically once all editions
are ready. Serve that index with `Cache-Control: no-cache`. Versioned paths
under `/downloads/iso/` contain the full ISO, parts, checksum and signature.
Retain previous revisions for active downloads. Budget disk space for the
parts and reconstructed ISOs for each retained revision.
