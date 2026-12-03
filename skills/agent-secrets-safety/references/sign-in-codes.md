# Sign-in codes

## Second factors stay with the person

A second factor exists so that one stolen store or one compromised agent can't open the account alone. Keep it that way.

- Authenticator apps, their setup keys, backup codes and the phone that receives text codes stay with the person the account belongs to.
- Never save a setup key, backup code or one-time code in the secret store, memory, a skill, a task note or a log the agent can read. Never move one there to save a round trip, and never suggest it as the fix for a recurring code request.
- When an account needs a code at every sign-in and the work has to run unattended, ask the owner for access that doesn't need their second factor. A delegated user or role, a scoped API key or a service login of its own usually exists.
- When setting up an account for the owner, switch two-factor on and hand the setup key and backup codes to the owner to enrol on their own device. Record only that two-factor is on and who holds it.

## A code the owner has just sent

This is the one case where the agent types a code. The owner receives it on their own device for a sign-in the agent started, and sends it straight back for that sign-in only.

- Ask through a quick dedicated channel (a push notification or a single urgent message), with one line saying what it's for and how long the code lasts. Task notes and long chat threads are too slow, and the code expires while it sits there.
- Confirm from records first that the owner has the device or app the code goes to.
- Hold the page that asked for the code open in one long-lived process that can accept the code when it arrives. Each relaunch or extra click that reaches the code screen sends a new code, and a burst of codes can get the account blocked. A browser tab left idle between turns can close, and a reopened code page has lost the pending request.
- Type the code inside the script that drives the page. Never print it, log it or keep it after the sign-in.
- One code, one attempt. If it is rejected, or an accepted code still doesn't get you in, stop and offer the owner the manual route.
- An "approve this sign-in" prompt works the same way. The owner taps approve on their device and the agent carries on in the same session.

Some command-line logins stop at an interactive "enter code" prompt and a plain subprocess call hangs until it times out, which looks like a network fault. Drive the prompt with a pseudo-terminal, or use the tool's documented non-interactive option.

## Never ask anyone else for a code

Don't ask a client, a colleague or any third party to read out or forward a sign-in code. Account takeover scams use exactly that request, and a careful person should refuse it. When a client's account is needed, ask the client to grant the business delegated access (a user seat or a role) instead.

## Codes the agent never handles

Codes that authorise a payment, add a payee, or change bank or security settings. The owner enters those directly.

## Human verification

CAPTCHAs, identity checks, selfie or document checks and "confirm it's you" screens belong to the human. Open the session, give the owner a link to the live view, wait for them to finish, then carry on in the same session. Never use solving services, stealth tricks or a different identity to get past a check that blocked the agent.

## When to stop

- A lockout or "too many attempts" message. Stop all retries, report the lockout and its stated duration, and switch to read-only work.
- An app-attestation or device check that rejects automated browsers. One attempt proves it. Ask for access through a trusted route the vendor supports.
- A generic "something went wrong" after valid credentials. This is often the site blocking automation or a network reputation issue. Don't reset the password over it.
