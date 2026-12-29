# Independent FurrOS releases

The source stays in a single Git repository. Separate directories are enough for development, and releases use component versions. The branch does not determine the package version. Starting a build creates test artifacts and does not change the mirrors.

| Component | Version source | Separate run |
|---|---|---|
| App package | packages/staged/*.json | Build a FurrOS package, for example tag `packages/furros-academy/v1.0.r202612190000-1` |
| FurrBoot | bootloader/furros/PKGBUILD | Build a FurrOS package, tag `furrboot/v0.2.0-11` |
| Windows Downloader | src/downloader/VERSION | Windows downloader, tag `downloader/v1.0.0` |
| Windows downloader with two channels | src/downloader/VERSION.combined | Windows downloader, tag `downloader-combined/v1.2.0` |
| Linux installer | matching versions in two Cargo.toml files | Linux installer, tag `installer/v1.0.0-beta.4.7` |
| OS | VERSION | Build FurrOS ISO, [checking the 4.7 candidate](4.7.md), version `v1.0-beta.4.7` |

The examples show the format. Do not create a tag again for different bytes. You can start jobs by hand with workflow_dispatch once the matching workflow is in the main branch. Component tags are separate from the ISO build. The usual checks still run when shared source changes. Pushing changes only to the Windows downloader does not start an image build.

## Updating an app

Prepare the inputs and build a single archive by following the [package instructions](../packages/README.md). Raise pkgrel when the recipe or payload changes, and set a new pkgver when releasing an app version. For related changes, build the whole set of dependent packages. Compare their contents with the current repository. If a file changes owner, test the migration from the old version in a virtual machine.

To replace packages, take the previous verified snapshot with both indexes, the certificate and the signatures. Put only the archives being replaced and their signatures in a separate updates folder. Use the trusted package key fingerprint from the release settings. The tool checks the base snapshot and the signatures of the changes, checks the versions, carries over the remaining archives with their signatures and creates two new indexes. It has no access to the signing keys.

~~~bash
python3 tools/compose_repository.py previous updates candidate --fingerprint "$FURROS_REPO_SIGNER"
~~~

In the signing environment, sign only candidate/furros.db and candidate/furros.files. Copy both detached signatures into candidate. Check the assembled snapshot once more.

~~~bash
bash tools/repository.sh stage "$PWD/candidate" "$FURROS_REPO_SIGNER" \
  "$PWD/profile/airootfs/usr/share/furros/revoked-signers" "$PWD/verified"
~~~

First test a full update and reboot on testing. Then promote the same verified snapshot. Upload the archives and signatures first, then switch the index directory atomically. Do not delete the previous archives while old clients may still request them. New package names, removing packages and changing the key require a separate full repository release.

## Open testing

The network wizard takes its version from `main`. For an offline Local QA test, download the **furros-source-iso** and **beta-local-qa** archives from the same successful run of Build FurrOS ISO. Unpack both. On Windows, choose the file from the offline folder in the Local QA wizard. The name, size and SHA-256 of the image are fixed when the EXE is built. Do not mix files from different runs that have the same version number. The run ID and the commit.txt file are useful for checking a specific release.

This is a build from source for testing. Official signed candidates are distributed separately. Access to Actions artifacts requires signing in to GitHub. For a wider group, you can publish a verified set as a separate prerelease with instructions. Old downloaders may automatically select a prerelease that uses the regular ISO names. For their compatibility, use separate storage for test images or the .iso.preview suffix for assets meant for a special network client. The current Local QA mode expects a local file with the regular .iso ending.

## Checking Windows

In a clean Python 3.13 x64 environment, run this from the project root

~~~powershell
python -m pip install --only-binary=:all: -r src/downloader/requirements-build.txt
python -m unittest discover -s src/downloader/tests
./tools/build-preview.ps1 -PublicChannel -Output out/public
~~~

The public channel selects published OS releases and skips drafts and prereleases. Naming a tag explicitly lets you check a specific version. The testing branch uses a separate EXE tied to an ISO. No keys are used in CI. After external signing, recalculate the SHA-256 and sign the final archive again.

## Installer compatibility

The Linux installer archive contains two Rust binaries, `furros-installer` and `furros-installer-backend`, and a `commit.txt` file with the source revision. The app catalog, translations and fonts are embedded in the build. The installer does not need Python to run. Before loading it into Live, test this set together with the profile, the bootloader and the selected repository snapshot. If the offline installer changes, users will need a new ISO. Check the finished OS build as a whole by following the [release instructions](../BUILD.md).
