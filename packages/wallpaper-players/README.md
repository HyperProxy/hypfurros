# Live wallpaper players

The recipes build `mpvpaper` for Hyprland, Sway, Niri and COSMIC, `xwinwrap-git` for X11 and Smart Video Wallpaper Reborn for KDE Plasma. Source archives are downloaded by full commit SHA, and `makepkg` checks the SHA-256 of each archive. Package revision `pkgrel=3` updates earlier builds of the same version.

| Package | Source |
|---|---|
| `mpvpaper` | [1.9](https://github.com/GhostNaN/mpvpaper/tree/131a52c266d25262c62b85f52a4a978cafae6ee2) |
| `xwinwrap-git` | [r20.539fc47](https://github.com/takase1121/xwinwrap/tree/539fc47e1dcb001bac7b2697924bb75e98bbb77c) |
| `plasma6-wallpapers-smart-video-wallpaper-reborn` | [2.16.0](https://github.com/luisbocanegra/plasma-smart-video-wallpaper-reborn/tree/616c6ee8b3c950a9ab3d4ecde0ec0e61b0114fd3) |

Install the dependencies in a clean Arch Linux x86-64 environment with the same repository snapshot used for the ISO. Run the build from the repository root as an unprivileged user.

```bash
sudo pacman -Syu --needed base-devel glibc libglvnd mpv wayland wayland-protocols \
    meson ninja libx11 libxext libxrender kcmutils ki18n knighttime libplasma \
    libstdc++ plasma-workspace qt6-declarative qt6-multimedia qt6-multimedia-ffmpeg \
    cmake extra-cmake-modules gettext

export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
export PKGDEST=$(mktemp -d)
build_dir=$(mktemp -d)

for recipe in packages/wallpaper-players/*/PKGBUILD; do
    package=$(basename "$(dirname "$recipe")")
    mkdir "$build_dir/$package"
    cp "$recipe" "$build_dir/$package/"
    (
        cd "$build_dir/$package"
        makepkg --cleanbuild --clean --noconfirm
    )
done

for package in "$PKGDEST"/*.pkg.tar.zst; do
    pacman -Qip "$package"
done
printf 'Package directory: %s\n' "$PKGDEST"
```

To include them in a signed repository, pass the path to this directory with `FURROS_WALLPAPER_PLAYERS_DIR`. Keep links to the matching source and recipes next to the packages. The KDE package contains a native QML module, so it is built for `x86_64`.
