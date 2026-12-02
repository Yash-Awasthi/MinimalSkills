---
name: mobile-apps
description: "Build, test and ship mobile apps: Expo and React Native structure, navigation, native modules, permissions, SwiftUI and Jetpack Compose screens, offline storage and sync, push notifications, deep links, EAS build, updates and store submission, store policy traps, crash reporting and device QA. Use for any task that builds, changes, debugs, releases or reviews a mobile app. Not for web UI (frontend-ui) or server endpoints (backend-api)."
---

# mobile-apps

A mobile binary is public, slow to update and judged by a store reviewer. Bugs ship to people who may not update for weeks. The work is mostly about three things: the platform and SDK versions you are really on, behavior when the network, permission or OS is not what you assumed, and release steps that cannot be undone.

## route

- Expo SDK, dev client, config plugins, prebuild, expo-router -> references/expo.md
- SwiftUI, Compose, native modules, storage, push, deep links, device behavior -> references/native.md
- EAS builds, OTA updates, store submission and policy, versioning, rollout, crash reporting, QA matrix -> references/release.md
- a tested offline write queue and the failures of the tempting versions -> references/worked-example.md
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: no crash on launch, then data correctness (offline included), then polish.**
2. **The SDK version is the API.** Expo, React Native and OS APIs change every release (architecture defaults, Expo Go support, library compatibility). Read the installed versions and that version's docs before writing code; run the project's doctor and compatibility checks. Never copy a snippet or a compatibility claim from memory, including from this file.
3. **A mobile binary is public.** No secret in the bundle (public-prefixed env vars, config files and JS are all extractable). Secrets live behind your server; the app holds short-lived, user-scoped tokens in secure storage (Keychain or Keystore), never in async key-value storage.
4. **Build, submit and update are different actions with different blast radii.** A build costs time; a store submission consumes a version number and starts review; an over-the-air update reaches users immediately but can carry JavaScript only. Do none of them without being asked, and do not submit without having run the exact binary on a device.
5. **The network is optional.** Every screen works, or degrades deliberately, offline, on slow links and mid-request. Writes made offline are persisted before sending, carry an idempotency key created once, replay in order, and leave the queue only on acknowledgement. In tested runs, a fresh key per attempt created duplicate records, deleting before sending lost the write when the process died, and skipping past a failed create lost both writes (references/worked-example.md).
6. **Permissions are earned at the point of value.** Ask in context after explaining why, handle denial and "denied permanently" (deep link to settings), and request the narrowest scope. A system prompt can usually be shown once.
7. **Validate on both sides of the native bridge.** A native module runs with the app's full authority; check inputs in TypeScript and again in native code, and return errors as codes.
8. **Deep links are untrusted input.** Validate parameters, require authentication for sensitive destinations, never treat a link as proof of identity.
9. **Test on real devices, including a low-end Android and the oldest supported OS.** Simulators miss memory pressure, thermal throttling, keyboards, notches, permission flows and background behavior.
10. **Store rules are part of the spec.** Account deletion, privacy disclosures, purchase rules, sign-in requirements and permission strings are checked by reviewers; surface policy conflicts before coding, not at rejection.
11. **`prebuild --clean` and native regeneration delete hand-written native code.** Never on a brownfield app without a clean baseline commit and a diff review.

## working loop

1. **Read**: versions (`package.json`, SDK, Xcode and Gradle targets), navigation structure, existing storage and networking patterns, the minimum supported OS.
2. **Plan the slice** end to end (screen, data, offline behavior, permission, analytics) and the failure states: offline, empty, permission denied, expired session, server error.
3. **Build** following the project's patterns; add a native module only when no maintained library or Expo module does the job.
4. **Verify on a device**: cold start with the network off, background for several minutes and return, rotate on forms, low-power mode, the oldest supported OS, large text and a screen reader pass on the changed screens.
5. **Release only on request**: increment versions, build the production profile, test that binary, submit, then watch crash and adoption metrics during a staged rollout.
6. **Report**: devices and OS versions tested, what ran only in a simulator, SDK versions touched, anything not verified.

## decide

| situation | do |
| --- | --- |
| needs a native API | maintained library or Expo module first; config plugin next; custom native module last |
| works in Expo Go but fails in a build, or vice versa | check SDK and library compatibility and whether it needs a development build |
| long list | virtualized or recycling list with stable keys and no inline render work |
| offline write | queue with idempotency key; replay on reconnect; define conflict behavior |
| push needed | token lifecycle (register, refresh, unregister on logout), server-side dedupe, channels on Android |
| change is JavaScript only | an OTA update may be possible, if the runtime version matches and store rules allow |
| change touches native code, permissions or SDK | new binary and new runtime version |
| login with a third-party provider or account creation | check the store's current sign-in and account-deletion rules |
| digital goods or subscriptions | use the platform's purchase system unless the policy for your region and category says otherwise |
| submission requested without a device test | do the device test first |

## done means

- runs on a real device at the minimum and a current OS, cold start with network off, no crash
- offline, empty, permission-denied and error states handled; screen reader and large text checked
- no secret in the bundle (inspect the built output); tokens in secure storage
- deep link resolves to the same screen as in-app navigation, with validation
- versions, signing and store metadata correct if releasing; crash reporting has symbols and source maps
- report names devices, OS versions and what was only simulated
