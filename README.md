# Nizhenka for Android

Nizhenka is an Android VPN client for users of the Nizhenka service. It is built on
[sing-box](https://github.com/SagerNet/sing-box) and keeps the full sing-box routing engine.

## Установка

1. Откройте страницу [Releases](../../releases/latest) и скачайте файл `Nizhenka-<версия>-universal.apk`.
2. Откройте скачанный файл и разрешите установку из этого источника.
3. Получите персональный QR-код или ссылку профиля у бота (страница установки) и отсканируйте его в приложении:
   **Profiles → + → Scan QR Code**, либо просто откройте ссылку из бота на телефоне.
4. Включите профиль и разрешите подключение VPN.

Приложение само проверяет обновления на странице Releases.

## Install

1. Open [Releases](../../releases/latest) and download `Nizhenka-<version>-universal.apk`.
2. Open the file and allow installation from that source.
3. Get your personal profile QR code or link from the bot (your install page), then scan it in the app:
   **Profiles → + → Scan QR Code**, or just open the link on the phone.
4. Turn the profile on and accept the VPN permission.

The app checks for updates on the Releases page automatically.

## Updates

Releases are built by GitHub Actions from tags (`v*`). Every release carries
`Nizhenka-version-metadata.json`, which the in-app updater reads. Tags with a suffix such as
`-rc.1` are published as pre-releases and are offered only to app versions on the beta track.

## Build locally

Requirements: JDK 17, Go 1.26, Android SDK (platform 37.1) and NDK 28.0.13004108.

```sh
# 1. native core (once per sing-box release)
git clone --depth 1 --branch v1.14.8 https://github.com/SagerNet/sing-box.git
cd sing-box
make lib_install
export PATH="$PATH:$(go env GOPATH)/bin"
for arch in arm64 arm; do
  go run ./cmd/internal/build_libbox -target android -platform android/$arch
  mkdir -p ../dist/$arch && mv libbox.aar libbox-legacy.aar ../dist/$arch
done
go run ./cmd/internal/merge_aar -output ../libbox.aar ../dist/*/libbox.aar
go run ./cmd/internal/merge_aar -output ../libbox-legacy.aar ../dist/*/libbox-legacy.aar

# 2. app
cd ../<this repo>
mkdir -p app/libs && cp ../libbox.aar ../libbox-legacy.aar app/libs/
KEYSTORE_FILE=/path/to/nizhenka-release.jks \
LOCAL_PROPERTIES=$(printf 'KEYSTORE_PASS=...\nALIAS_NAME=nizhenka\nALIAS_PASS=...\n' | base64 -w0) \
ANDROID_NDK_HOME=$ANDROID_HOME/ndk/28.0.13004108 ./gradlew :app:assembleOtherRelease
```

`tools/icons/make_icons.py` regenerates the launcher and notification bitmaps.
Signing is described in `tools/release/README.md`.

## License

Nizhenka is a fork of [SFA (sing-box for Android)](https://github.com/SagerNet/sing-box-for-android).
It is not affiliated with SagerNet or the sing-box project.

```
Copyright (C) 2022 by nekohasekai <contact-sagernet@sekai.icu>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <http://www.gnu.org/licenses/>.

In addition, no derivative work may use the name or imply association
with this application without prior consent.
```

Under the license, forks of the app are not allowed to be listed on F-Droid or other app
stores under the original name.
