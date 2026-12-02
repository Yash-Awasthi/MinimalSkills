# ux

Load for flows, forms, states, microcopy, navigation and usability review.

## start from the task

State the user's goal, the context (device, interruption, expertise, stress), and the success measure. Map the shortest path from intent to done and remove steps that exist only because of the implementation. Report friction as "the user stops at step X because Y", not "this screen looks wrong". Test the redesigned path with real or representative content.

## heuristics to review against

Visibility of system status; match between the system and the user's language; user control and freedom (undo, cancel, back); consistency and standards; error prevention; recognition over recall; flexibility for novices and experts; minimal design; help users recover from errors; help and documentation. Walk each flow and note every place one fails.

Useful lenses, used carefully: fewer choices speed decisions (Hick); bigger and closer targets are easier to hit (Fitts); familiar patterns win because users spend most of their time on other products (Jakob); chunk information, but do not cite a magic number of items as a rule.

## forms

- Ask for as little as possible; each field costs completion. Remove or defer what is not needed now.
- Visible labels above fields (placeholders are not labels). Mark optional fields rather than required ones when most are required.
- Correct input types, `autocomplete` and `inputmode`; let users paste; support password managers.
- Inline validation after the user leaves a field (and on submit), with a specific message next to the field and a summary for screen readers; focus the first error.
- Say what is wrong and how to fix it ("Use 8 or more characters"), not "Invalid input".
- Keep entered values after an error. Preserve progress across steps and on reload where feasible.
- One column unless fields are clearly related. Group related fields. Make the primary action unambiguous and the destructive one distinct.
- Confirm destructive actions with the consequence stated, or better, offer undo.

## states

| state | design it as |
| --- | --- |
| loading | skeletons or progress that match the final layout; avoid spinners with no context; show something quickly |
| empty | explain what belongs here, why it is empty, and the primary next action; first-use empties are onboarding |
| error | what happened, what the user can do, how to retry, and where to get help; keep user data |
| partial / degraded | show what is available and label what is not |
| success | confirm what happened and what comes next; undo where possible |
| permission denied | say what access is needed and how to request it |
| long or missing content | truncation rules, wrapping, fallbacks |

## navigation and information architecture

Name things in the user's words. Keep a small, stable set of top-level destinations, with the current location always visible. Group by user goals, not the org chart or database tables. Make search available where content is large, and design its empty and no-results states. Provide breadcrumbs or clear back behavior on deep hierarchies. Keep primary actions in consistent places. Deep links and the back button must work.

## microcopy

- Use verbs on buttons that say what happens ("Save changes", "Send invoice"), not "OK" or "Submit".
- Plain language, active voice, the user's vocabulary; one term per concept across the product.
- Error messages are polite, specific, and blame the situation, not the user.
- Do not use humor or cleverness in errors, payments or health contexts.
- Write for translation: avoid concatenated fragments, allow text expansion (30-50%), do not bake text into images, and format dates, numbers and currency by locale.

## onboarding and trust

Let people reach value before asking for signup where possible; ask for permissions in context with a reason. Do not use dark patterns (confirmshaming, hidden costs, forced continuity, hard-to-find cancel). Be honest about data use. Make cancellation and deletion as easy as signup.

## accessibility in flows

Logical focus order and visible focus; every action possible by keyboard; announce dynamic changes (live regions); do not time out without warning; provide text alternatives; avoid motion that cannot be disabled; ensure touch alternatives for gestures (drag, swipe). Test with a screen reader on the key task, not just an automated scan.

## evaluate

Prefer observation to opinion: five representative users on the key task reveal most major usability problems. Instrument key funnels, review session recordings where permitted, and compare variants with proper experiments (data-ml/references/analysis.md) rather than preference polls. Record decisions and the evidence behind them.
