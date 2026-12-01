# Console

Moved from [`apps/admin/README.md` in aule-sw](https://github.com/meet-aule/aule-sw/blob/main/apps/admin/README.md) at 735df95, which keeps what is needed to build, run, test and configure it. Links to aule-sw point at its `main` branch.

The overview counts family email codes accepted by the mail provider and codes
successfully redeemed, by the local day of each action. Resends count again.
Neither team addresses nor team-console codes count. Collection starts with
the platform update. Missing days show a dash. These are operation totals;
the separate weekly cohorts show unique families, those with a student
profile, and those reaching a ten-minute tutoring session across sign-in methods.

The fraction follow-up tracks each student's first exercise graded by the fraction
engine in the displayed weeks. Among students whose nine-day window has ended,
the panel shows follow-up coverage and the share of assessed students who earned
full credit on the first new, open-response exercise for that skill in another
session, 6 to <9 days after the initial attempt. A new bank ID means no earlier
graded attempt for that student. The panel shows missing and pending follow-ups
separately. This observational rate measures documented performance in the bank
and cannot attribute a change in learning to the tutor.

## Paid family costs

The overview also reports median and 90th-percentile estimated USD service cost
per paying family over the last 30 days. Each family with an approved tutoring
payment linked to a paid entitlement overlapping the window counts once. The
sample includes only families whose child sessions started in paid time and
all have final agent usage and a completed review. A family with no sessions
in paid time contributes zero. Coverage reports all eligible families, inactive
families, and measured sessions out of those started. Estimates apply the
existing daily list rates to recorded usage. Infrastructure and unrecorded
provider charges are outside this measure.

## En vivo

`/live` lists who is in a session now: the family, whose name links to its page,
the child's nickname, since when, whether it is starting or running, «motor» or «libre» (the session engine
or the tutor on its own), and «web» or «aparato». Above it, one line:

- «Ninguna sesión abierta: se puede desplegar.», in ink, only when the platform
  says that no session is open;
- otherwise how many are open and «no despliegues ahora», in red. Every open
  session counts, the team's tests too: restarting the playground or the agent
  ends the sessions in progress (`infra/server/README.md`);
- a session open longer than the session's length and 50 minutes more is said
  apart, as perhaps stuck; it still counts, and the platform's housekeeping
  closes it after 3 hours.

The page asks again every 15 seconds while it is in view, at once when it comes
back into view, and on «Actualizar». A failed answer takes the line away rather
than leave an older «se puede desplegar» standing, and an answer that comes
after a newer one is dropped. A line older than 20 seconds gives way to
«Comprobando…» as soon as the next question goes, so a tab come back to after a
while, or an answer that does not come, never leaves an old «se puede
desplegar» on screen. Right before a restart, the runbook still asks the
database itself (`infra/server/README.md`). A child's conversation is in none of it: the
platform does not send it (`apps/platform`, «Aule's team»).

## Familias

`/families` lists the families, newest first, 100 at a time with «Más
familias»: the family's name, which links to its page, the link it came by, its
guardians' addresses, its children, its plan, its sessions in 7 and 30 days, its
minutes and its last session, with «Regalar plan» and «Quitar» as on the old
panel. After either, only that row asks for the family's plan again: the pages
already loaded and the filters stay as they were. The dialogs name the family
in one short line between «», whatever its name holds. A search box finds a family by any part of a guardian's address or of its
name, a list of links (with how many families came by each) and a list of plans
filter it. The filters live in the page's address (`?q=&source=&status=`, written
with `history.replaceState`), so a reload or Back keeps them; each value read
from the address is checked as the console checks it, and one that is no good
is left out. A plan is known only once the platform works it out family by
family, so a search by plan looks at 300 families at a time: its page can come
back short, and «Seguir buscando» goes on.

## Familia

`/family?id=<uuid>` shows one family: its adults (name, address, language, how
they get notices), its children (nickname, age, grade, and what each kind of
consent says now, with when and how it was given), its plan now and its trial's
dates, every plan it has had with its days, its note and who granted it
(«operador» for the operator's token), its sessions (how many started and the
latest, then date, child, length, how it ended, «motor» or «libre», «web» or
«aparato», 20 at a time with «Más sesiones») and the notices it was sent (kind,
date, child, read, mailed, pushed, with «Más avisos»). «Regalar plan» and
«Quitar» work as on «Familias». An address that names no family's id is told so
and asks nothing; a family the platform no longer has is told so too. What a
child said, a session's review and a notice's words are not there: the platform
does not send them.

«Reconocimiento de voz», on the same page, is which speech recognition provider
hears this family's sessions: the server's own, which the page names («El del
servidor (ahora Deepgram)»), or one of those the platform says a family can be
given, Deepgram and AssemblyAI today. It is how the team compares two providers
by ear with a family that takes part, without a deploy and without touching the
server's settings: the voice of that family's children is sent to the chosen
provider for recognition, from its next session on, and a session already open
keeps the one it had. Marking a choice changes nothing until «Guardar cambios»;
the page then shows what the platform kept. Each session in the list says the
provider that heard it («Reconocimiento»), as its agent reports when the session
ends: «—» until then, and for one that never reported. «En vivo» does not say
it, for that reason. What the choice is and who may make it is the
[platform's](https://github.com/meet-aule/aule-sw/blob/main/apps/platform/README.md#which-provider-hears-a-family); the page
shows nothing of it when the platform does not say.

## Passkeys

`/passkeys` lists the signed-in team member's own passkeys: the name they gave
it, when it was made and when it was last used, with «Borrar» on each, which
asks first and names the passkey in one short line. «Crear passkey» takes a
name (1 to 60 characters, one line), then asks the console for the options,
opens the browser's own dialog (fingerprint, face or PIN), and sends the
passkey back. The page uses the browser's own WebAuthn JSON methods
(`PublicKeyCredential.parseCreationOptionsFromJSON` and the credential's
`toJSON`): no library and no change to the CSP. Some password managers hand
the page a credential whose `toJSON` fails; `public/credential.js` then writes
the same fields by hand, and a credential it cannot read either is told as the
password manager's failure. A browser without the parser is told it cannot,
and the page offers nothing else. At 10 passkeys, the most there can be, the
button is off.

- **The platform decides.** It checks every passkey with webauthn-rs and keeps
  only its public half (`apps/platform`, «Aule's team»), and mails the member
  about every passkey added. Adding one needs a sign-in from the last 15
  minutes, when it starts and when it is kept: an older session is told to
  sign in again, and stays. The page says so before anyone tries. Deleting one
  needs a session only, and ends the sessions that passkey opened.
- **A passkey the console did not keep.** Once the browser has made one, a
  refusal leaves it on the device, where it would open nothing. The page then
  asks the browser to forget it (`PublicKeyCredential.signalUnknownCredential`,
  where the browser has it), says to delete it there, and lists the passkeys
  again; after a failure that may have kept it, it only says to look.
- **The ceremony stays out of the page.** The platform's handle for it travels
  in its own cookie, `__Host-aule_admin_passkey`
  (`Path=/; Max-Age=300; HttpOnly; Secure; SameSite=Strict`), never in a body
  a script can read, and is cleared once it is used.
- **Nothing is passed on as it came.** The console builds the browser's
  credential again from the fields the platform reads (`src/passkeys.ts`),
  each checked for its shape and length, and checks the name as the platform
  does.
- **Deleting a passkey here does not delete it from the device.** The dialog
  says to delete it there too, from the device or the password manager, and
  that the sessions it opened end: this one included, if it came in with
  that passkey, and the page then goes to the sign-in.
