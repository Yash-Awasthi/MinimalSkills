# apple-hig

Load for iOS, iPadOS, macOS, watchOS, tvOS or visionOS surfaces. Apple's design language and components change with major OS releases (for example the Liquid Glass material introduced across the 2025 releases). Use system components and semantic styles so apps pick up updates automatically, and read the current Human Interface Guidelines for the OS version you target before relying on any detail here.

## platform fit

| platform | primary input | layout default |
| --- | --- | --- |
| iOS | touch, one hand | tab bar, stack navigation |
| iPadOS | touch, pointer, keyboard | sidebar plus detail, multitasking windows |
| macOS | pointer, keyboard | toolbar, menu bar, resizable windows |
| watchOS | glance, crown | vertical pages, one action |
| tvOS | focus engine, remote | focus-driven grid |
| visionOS | eyes and hands | spatial windows with depth |

A direct iOS port to macOS keeps touch-sized targets and lacks the menu bar, keyboard shortcuts and window behavior Mac users expect. Adapt, do not scale.

## navigation

- Tab bar for top-level destinations (a handful, five at most on iPhone); stack navigation pushes detail; modals and sheets are for self-contained tasks with a clear end.
- Back behavior must be predictable and the swipe-back gesture must not be broken.
- Deep links resolve to the same screen as in-app navigation.
- On iPad and Mac prefer sidebar navigation and support multiple windows, keyboard shortcuts and drag and drop.

## controls

| control | use |
| --- | --- |
| button | one primary action per view; destructive actions styled and confirmed |
| segmented control | a few mutually exclusive views |
| toggle | immediate effect with no save step |
| picker, menu | selection from a list; menus for secondary actions |
| sheet | a focused task with a clear end |

Minimum touch target 44x44 points. Use standard controls so behavior, accessibility and updates come for free.

## typography

Prefer the system font and text styles; they support Dynamic Type automatically. Test the largest accessibility sizes and layouts that must reflow (stack vertically, avoid fixed heights). Do not set body text below the platform minimum (about 11pt). A custom font needs every weight used and must scale with Dynamic Type.

## color, materials and appearance

Use semantic colors that adapt to light and dark, increased contrast and accessibility settings. Test every appearance and Increase Contrast, Reduce Transparency and Reduce Motion. Materials and translucency convey hierarchy; keep text legible over them and do not stack material on material. Respect the user's tint and system accent where appropriate.

## motion and haptics

Transitions explain spatial change. Honor Reduce Motion with cross-fades. Use haptics for meaningful feedback (completion, selection change, warning), not every tap.

## accessibility

Labels and traits for all controls and meaningful images; VoiceOver order matches visual order; support Dynamic Type, Voice Control, Switch Control and full keyboard access; avoid conveying information by color alone. Test with the Accessibility Inspector and a real screen reader pass, not code reading.

## privacy and permissions

Ask for permission in context with a clear purpose string; support limited access options (such as limited photo library access); explain what changes if the user declines; provide Sign in with Apple where third-party sign-in rules require it; disclose data practices accurately.

## review

Run on the smallest and largest supported devices, in both orientations (where supported), with the largest text size, dark mode, Reduce Motion and VoiceOver. Check empty, loading and error states, and interruption handling (calls, backgrounding, low power mode).
