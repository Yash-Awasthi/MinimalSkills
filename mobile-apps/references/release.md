# release

Load for builds, over-the-air updates, store submission, policy, versioning, rollout and QA. Store policies change frequently: before submitting, read the current App Store Review Guidelines and Google Play policies for the app's category rather than relying on this summary.

## build, update, submit

| action | reaches | reversible | notes |
| --- | --- | --- | --- |
| build | nobody | n/a | produces a binary; check which profile and signing identity it uses |
| internal distribution (TestFlight, internal testing) | testers | yes | test the exact production binary here |
| store submission | review queue, then users | no (versions cannot be reused; you can only supersede) | requires metadata, privacy answers, screenshots |
| OTA update | existing installs, immediately | roll back with another update | JavaScript and assets only; runtime version must match |

Do none of these unless asked. Use separate profiles for development, preview and production, with credentials in the build service's credential store and never in the repository.

```bash
eas build --profile production --platform all
eas submit --platform ios --latest
```

(Names illustrative; check the current CLI.) Auto-increment build numbers so a re-submission is not rejected for reusing one.

## versioning

Marketing version for humans, build number that always increases for stores. Tie OTA updates to a runtime version that changes whenever native code changes. Keep a changelog. Define a minimum supported app version and a forced-update path (server returns "too old"; the app shows an update screen), because you cannot patch old binaries.

## store review traps

Check each against the current policy text:

- **Account creation implies in-app account deletion** (Apple requires it), plus a way to request data deletion; Google Play requires deletion options and a web link.
- **Sign in with a third-party provider** may require offering an equivalent privacy-preserving option on iOS, depending on the current rules.
- **Purchases of digital goods and subscriptions** generally must use the platform's billing; rules differ by region, category and recent regulation. Do not route around them without policy confirmation.
- **Privacy disclosures**: Apple privacy nutrition labels and privacy manifests (including required-reason API declarations for SDKs and your code); Google Play Data safety form. They must match actual data collection, including third-party SDKs.
- **Permission strings** are required for protected resources and must explain the purpose truthfully; vague strings cause rejection.
- **Tracking**: App Tracking Transparency prompt if you track across apps; consent flows where law requires.
- **Minimum content and functionality**: a thin web wrapper, broken links, placeholder content or demo-only accounts get rejected. Provide review credentials and notes.
- **Target API level**: Google Play enforces a minimum target API level that moves up roughly every year (the deadline has recently been 31 August). As of 31 August 2026, per Google's Play Console help page: new apps and app updates must target Android 16 (API level 36) or higher, and existing apps must target at least Android 15 (API level 35) or they become unavailable to new users on devices running a newer Android version than the app targets; Wear OS, Android TV, Automotive and XR have their own, lower minimums. Raising the target API level changes runtime behavior (for example, large-screen devices can ignore orientation and resizability restrictions, and edge-to-edge is enforced from API 35), so test on the new level before the deadline. Check the current policy page; an extension request mechanism exists for impacted apps.
- **OTA updates** must not change the app's primary purpose or bypass review for materially new functionality.
- **Kids and health or finance categories** have extra requirements.

## rollout

Release in stages (phased release on iOS, staged rollout percentage on Android) with crash-free rate and key funnel metrics watched at each step, and a halt criterion decided in advance. Keep a kill switch or remote config for risky features so you can disable them without a binary. Have a rollback plan: prior version to re-promote, OTA fix path, or server-side mitigation.

## crash reporting and analytics

Install crash reporting (Sentry, Crashlytics or equivalent) before the first public build. Upload symbols (dSYMs, ProGuard or R8 mappings, JavaScript source maps) in the release pipeline, or reports are unreadable. Tag events with app version, build, OS and device model. Scrub personal data. Alert on crash-free rate drops and on new top crashes after release.

## CI

Run type checks, lint and unit tests on every PR; build preview binaries for PRs when practical; run end-to-end flows on devices or emulators with a tool such as Maestro or Detox for the critical journeys (install, login, purchase, deep link). Cache dependencies, pin toolchain versions (Xcode, Gradle, Node), and keep signing credentials in the CI secret store. Fail the build on a missing environment variable instead of shipping an empty one.

## QA matrix

Oldest supported OS, current OS, a low-end Android, a small iPhone and a large one, tablet if supported, light and dark, large text, screen reader, RTL if localized, poor network, offline start, fresh install and upgrade from the previous two releases, and permission denied paths. Record what was tested on real devices versus simulators.

## review before release

Version and build numbers correct; production endpoints and keys; no debug menus or test credentials; crash reporting symbols uploaded; privacy answers and metadata current; the exact release binary installed and used on a device; rollback plan named.

## sources

- Google Play Console Help, "Target API level requirements for Google Play apps" and the Android developer page on target API level requirements (31 August 2026: API 36 for new apps and updates, API 35 floor for existing apps' availability).
