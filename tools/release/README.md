# Releasing

1. In `version.properties` raise `VERSION_CODE` by 1 and set `VERSION_NAME`
   (`0.1.0-rc.2` for a test build, `0.1.0` for a public one).
2. Commit and push to `main`.
3. Tag and push: `git tag v<VERSION_NAME> && git push origin v<VERSION_NAME>`.

GitHub Actions builds both CPU cores, builds and signs the app, and publishes
`Nizhenka-<VERSION_NAME>-universal.apk` with `Nizhenka-version-metadata.json` on the
[Releases](../../releases) page (as a pre-release when the version has a suffix).
Installed apps pick the update up from there automatically. Progress: tab **Actions**.

# Release signing

Nizhenka release builds are signed with a private key that is **not** stored in this
repository. Android only installs an update over an existing app when both are signed with
the same key, so losing the key means every user has to reinstall the app.

## What is kept where

| Item | Where | Used by |
|------|-------|---------|
| `nizhenka-release.jks` + passwords | Owner's off-repo backup | Local builds |
| `KEYSTORE_BASE64` | GitHub Actions secret | CI build |
| `KEYSTORE_PASS` | GitHub Actions secret | CI build |
| `ALIAS_NAME` | GitHub Actions secret | CI build |
| `ALIAS_PASS` | GitHub Actions secret | CI build |

`app/build.gradle.kts` reads the keystore from `KEYSTORE_FILE` and the passwords from
`LOCAL_PROPERTIES` (a base64 properties blob with `KEYSTORE_PASS`, `ALIAS_NAME`, `ALIAS_PASS`).

## Creating a new key (only for a brand-new app identity)

```sh
keytool -genkeypair -keystore nizhenka-release.jks -storetype PKCS12 \
  -alias nizhenka -keyalg RSA -keysize 4096 -validity 10950 \
  -dname "CN=Nizhenka, O=Nizhenka"
```

Back up the keystore and its passwords somewhere offline before publishing the first build.
