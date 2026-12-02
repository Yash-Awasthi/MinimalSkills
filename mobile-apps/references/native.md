# native

Load for SwiftUI, Jetpack Compose, native modules, storage, push, deep links and device behavior.

## SwiftUI

- State ownership: `@State` for view-local state, an observable model type for shared state (the Observation framework's `@Observable` on supported OS versions, otherwise `ObservableObject`), `@Environment` for injection. Check the deployment target before choosing.
- `NavigationStack` with a typed path so navigation survives deep links and state restoration; a boolean `isPresented` does not.
- Async work tied to the view's lifetime with `.task`, which cancels on disappearance; handle cancellation.
- Lists: stable identifiers from the model, not indexes.
- Dynamic Type: test at the largest accessibility size; fixed heights and truncation are the usual breakage. Support dark mode, VoiceOver labels and reduced motion.
- Keep business logic out of views so it can be tested without UI.

## Jetpack Compose

- State hoisting: the screen owns state; components take values and lambdas.
- `rememberSaveable` for state that must survive configuration changes and process death; `remember` for the rest. ViewModel for screen-level state.
- `LazyColumn` with stable `key`s; avoid allocating lambdas or objects per row on hot paths.
- Collect flows with lifecycle awareness (`collectAsStateWithLifecycle`) so work stops in the background.
- Edge-to-edge is the norm on current Android targets: apply insets or content hides under system bars.
- Support TalkBack semantics, font scaling, dark theme and different screen sizes and foldables.

## native module boundary (React Native and Expo)

```
TypeScript -> bridge or JSI -> native
```

- Prefer a maintained library or an existing Expo module. Write a custom module only for real gaps.
- Validate arguments in TypeScript, then again in native code; the bridge does not enforce your types.
- One module, one responsibility. Errors cross as typed codes with messages, never as bare strings, so the JavaScript side can branch.
- Do not block the main thread; do heavy work off it and return a promise.
- Handle absence: a build without the module must degrade, not crash (feature check, optional chaining on the module).
- Expo Modules API: scaffold a local module with the Expo module tooling, implement per platform, and rebuild the development build; Expo Go cannot load local native code.

## storage

| need | choice |
| --- | --- |
| secrets, tokens | Keychain (iOS), Keystore-backed secure storage (Android); never plain key-value storage |
| small key-value, fast reads | MMKV or the platform's preferences |
| relational data, queries, offline sync | SQLite (expo-sqlite, Room, Core Data or SwiftData) |
| files | app documents or cache directory; know what is backed up and what the OS may purge |

Plain async key-value storage is unencrypted and not for tokens. Version your stored schemas and migrate them; users upgrade across many versions. Encrypt local databases that hold sensitive data, and clear them on logout.

## offline and sync

Decide the model up front: online-only with good errors, cache-first reads, or full offline with sync. For writes made offline: persist the operation to disk before any network call, with an idempotency key created once and stored with it (never regenerated on a retry); replay in order and stop at the first retryable failure; remove an operation only when the server acknowledges it; dead-letter terminal errors (4xx) and keep going; surface pending and failed states to the user; define conflict resolution (last write wins by server time, merge by field, or ask the user); and make server endpoints idempotent (backend-api). Write the queue file atomically (temp file, then rename). Detect connectivity changes but never trust the flag; attempt the request and handle failure. Handle token expiry mid-sync: refresh once, then pause for sign-in rather than looping. A tested implementation and the failures of the tempting versions are in worked-example.md.

```ts
async function saveInvoice(input: Invoice) {
  const key = crypto.randomUUID();                     // stable across retries
  await db.queue.put({ key, input, tries: 0 });
  if (await online()) return flush();                  // server dedupes by key
}
```

## push notifications

1. Ask for permission after the user has seen the value, not at launch (iOS usually prompts once; Android 13 and later require a runtime permission).
2. Register, obtain the device token, send it to the server tied to the user and device; tokens change, so update on every launch.
3. Server: dedupe tokens, remove invalid ones when the provider reports them, use priorities and collapse keys, and never put sensitive content in the payload.
4. Handle foreground, background and cold start; a notification tap is a deep link and must validate its data.
5. On logout, unregister the token, or the next user on the device receives the previous user's messages.
6. Android notification channels (importance, sound) must be created before posting.

## deep links and universal links

Configure verified app links (universal links on iOS, app links on Android) and a fallback for uninstalled apps. Validate every parameter, require auth for private screens (and resume to the destination after login), and test with the app killed, backgrounded and foregrounded. A link is a request, not a credential.

## performance

Measure cold start, time to interactive and memory on a low-end device with a release build (dev builds are slower). Keep the JS thread free (offload animations to the native or UI thread, defer heavy work), size and cache images, virtualize lists, avoid unneeded re-renders, and profile before optimizing. Respect battery: batch network, avoid constant wake-ups, use the platform's background task APIs with their limits.

## security

Use TLS everywhere; consider certificate pinning only with an update plan for rotation. Do not log tokens or personal data. Protect sensitive screens from screenshots where appropriate. Use biometrics through the platform with the key stored under access control, not as a boolean. Treat WebViews as hostile surfaces: restrict origins and JavaScript bridges. Root and jailbreak detection is a weak signal, not a control.

## device test checklist

Cold start with the network off; background for ten minutes and return (state, timers, sockets); rotate on every form; low-power mode; slow network and airplane-mode toggling mid-request; permission denied and revoked in settings; a low-end Android and the oldest supported OS; large text and screen reader on changed screens; fresh install and upgrade from the previous release.
