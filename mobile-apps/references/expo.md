# expo

Load for Expo SDK work, config plugins, dev clients, expo-router and prebuild. Everything here is version-sensitive: confirm against the installed SDK's documentation.

## know the versions first

```bash
npx expo --version
npx expo config --type public
npx expo-doctor          # checks dependency and config problems
npx expo install --check # lists packages not matching the SDK
```

- Install with `npx expo install <pkg>` so the package version matches the SDK; plain `npm install` takes the latest and breaks compatibility.
- Facts that have changed across recent SDKs and that you must not assume: whether the New Architecture is the default or the only option, which libraries run in Expo Go, how the store build of Expo Go lags a new SDK release (there is a window after each SDK release when the store app supports the previous SDK), minimum iOS and Android versions, and which APIs are stable or alpha. Read the SDK's changelog and its "versions" docs page.
- Treat alpha and beta libraries as unstable: pin versions, expect API changes, keep usage behind a thin wrapper.

## Expo Go or a development build

| need | choose |
| --- | --- |
| quick UI iteration with only libraries bundled in Expo Go | Expo Go |
| any custom native code, config plugin, or library not in Expo Go | development build (`expo-dev-client`) |
| exact match to production native config | development build |

If a package's docs say it requires a development build, believe them. A "native module not found" error in Expo Go means you need one. When Expo Go for your SDK is not yet in the app stores, use a development build or the documented TestFlight route.

## config plugins and permissions

```json
{
  "expo": {
    "plugins": [["expo-camera", { "cameraPermission": "Scan invoices to attach them to expenses" }]]
  }
}
```

- A plugin edits native projects at prebuild; after adding or changing one, run prebuild and make a new native build. A JavaScript reload does not apply it.
- Permission strings are shown to users and read by store reviewers; they must be specific and truthful about why the app needs access.
- Two plugins editing the same native file can conflict; inspect the generated diff.

## prebuild

Continuous native generation (CNG) means the `ios/` and `android/` folders are generated output. On a CNG project, change native config through app config and plugins, not by hand. On a project that has hand-edited native folders, `prebuild --clean` deletes those edits: create a baseline commit, run on a branch, review the diff, and prefer targeted plugins. Do not commit generated folders in a CNG project, and do not regenerate in a project that is not CNG.

## routing

expo-router uses file-based routes with typed links when enabled. One navigation owner per app (do not mix a second navigation library without a reason). Group routes with layouts, present modals as routes, and define deep link and universal link configuration in app config. Test cold-start deep links and links while the app is running.

## environment and secrets

Variables with the public prefix are embedded in the JS bundle: they are not secrets. Real secrets live on your server or in EAS secrets for build-time use that does not ship them to the client. Do not put API keys with write power in the app.

## updates

OTA updates (expo-updates) deliver JavaScript and assets only. The runtime version policy ties an update to compatible native binaries; a mismatch means the update is ignored or breaks. Native changes (new library, permission, SDK upgrade) need a new binary and runtime version. Use channels and branches to stage updates, and test the update on a device built from the matching profile. Be aware of platform store rules about changing app behavior via OTA.

## common failures

| symptom | likely cause |
| --- | --- |
| native module not found | running in Expo Go or a dev client built before the library was added |
| invariant violation or crash on startup after an upgrade | library without support for the SDK's architecture, or mismatched versions |
| white screen after an update | runtime version mismatch or a JS error in the new bundle |
| Android build fails in a plugin | plugin expects a different SDK, or Gradle and Java version mismatch |
| Metro cannot resolve a module | stale cache (`npx expo start -c`), duplicate packages, or an unsupported package |
| iOS build fails on pods | stale pods, deployment target mismatch (clean install pods) |
