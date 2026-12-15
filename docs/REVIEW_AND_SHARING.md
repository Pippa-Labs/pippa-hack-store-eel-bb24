# Who can see your app, and how it becomes public

Publishing your app no longer makes it public. From the moment it publishes it
is **private to you**: you can install it, test it and use it in Pippa exactly
as a stranger would, and nobody else can see that it exists. It becomes public
when a reviewer approves it, and not before.

That is a change in what "live" means, and it is worth two minutes of reading,
because almost everything confusing about it comes from expecting the old
behaviour.

## Why it works this way

Anyone can push an app into a real assistant used by real people. Until now
the only thing between a student's first commit and everybody's Pippa was a
manifest check. Review puts a person in that gap.

The cost is one button at the end. The thing it buys is that you can push
twenty times in an afternoon, try each one properly inside Pippa, show it to a
friend, and still decide not to inflict it on anyone.

## The five states

Every version of your app is in exactly one of them. The Apps page calls them
by the names in the last column.

| State | Who can see and run it | How it gets there | On the Apps page |
|---|---|---|---|
| **draft** | you, your testers, the reviewers | you push a version number for the first time, or withdraw it from review | Draft |
| **pending** | the same people — submitting changes nothing for users | you press Submit for review | In review |
| **approved** | everybody | a reviewer says yes to a version you submitted | Live; or Approved — not live, once a newer approved version is live |
| **rejected** | you, your testers, the reviewers | a reviewer says no, and writes why | Changes needed |
| **suspended** | nobody, including you | a reviewer pulls an approved app | Suspended |

```mermaid
stateDiagram-v2
    [*] --> draft: you push a new version number
    draft --> draft: you push the same version again
    draft --> pending: you press "Submit for review"
    pending --> draft: you press "Withdraw from review"
    pending --> approved: a reviewer says yes
    pending --> rejected: a reviewer says no, with a reason
    approved --> suspended: a reviewer pulls it
    suspended --> approved: a reviewer puts it back
```

Three things that catch people out:

- **A version has its own state, and its own code.** Pippa keeps a copy of the
  code of every version you publish. `0.1.0` can be approved and public,
  answering everybody with its own code, while `0.2.0` sits in draft, private
  to you. That is what makes updating safe — see [Changing an app that is
  already approved](#changing-an-app-that-is-already-approved).
- **Submitting changes nothing a user would notice, but it freezes the
  version.** Pending is as private as draft, and the version installed for you
  stays installed. Submitting is a message to the reviewers, not a change to
  the app. What it does change is that the version's code can no longer be
  replaced: from then on, a change needs a new version number. See [After you
  submit](#after-you-submit).
- **Your latest version is the one you pushed most recently**, not the one
  with the highest number. Pippa never compares version numbers: push `0.1.5`
  after `0.2.0` and `0.1.5` is your latest.

## Versions, and which one each person gets

Every push publishes one version: the number in `version:` under `app:` in
`manifest.yaml`. Pippa keeps that version's code, and a push of a different
version number never changes it. A version goes on doing what it did when you
pushed it.

Only a **draft** can change. Push a draft's version number again and that
version is replaced, code and manifest together, as often as you like.
Everybody on that version — you, and your testers if they get it — has the new
code straight away. From the moment you submit a version, it is frozen.

Which version answers depends on who is asking:

| Who | Which version they get |
|---|---|
| **You** | the version installed for you — or your latest version, while **Always use my latest version** is on |
| **Your testers** | the version you choose for them: your latest version, unless you pick another |
| **Everybody else** | the **live** version: the approved version you pushed most recently. Until a version is approved, nobody else has your app at all |

When the version somebody should get changes — a newer version is approved,
or you push while your testers get your latest — they move to it the next time
they ask. The exception is a version that adds an outcome, something new
people can ask it to do. Nobody gets that without agreeing to it, and Pippa
does not ask them by itself: they keep the newest version they have agreed to,
and their Apps page shows an **Update** button on your app
(**Update to v0.3.0**, say). Pressing it shows them what the new version can
do, and installs it once they agree. Your own install is different again: it
stays on its version until you change it, unless **Always use my latest
version** is on.

### Your app's card

Open [app.getpippa.ai/apps](https://app.getpippa.ai/apps) and choose
**Created by me**. Every app you own has one card there, and its first lines
answer the questions that matter:

- **Installed for you** — the version you get in chat. For example
  `v0.2.0 · Draft`; or `Always your latest — now v0.3.0 · Draft` while
  **Always use my latest version** is on; or `Not installed`.
- **Live for everyone** — the version everybody else gets, such as
  `v0.1.0 · Approved`, or `Not public yet`.
- **Latest version** — the version you pushed most recently, shown only when
  it is not the one installed for you.
- **Testers get** — which version your testers get, shown once you have
  testers.

Under **Versions** is every version you have pushed, newest first, each with
its state and a mark on the one installed for you. Each version has the
buttons that apply to it: **Install this version**, **Submit for review** or
**Withdraw from review**, and **View changes**, which lists what that version
changes compared with the live one, and says whether the people who have your
app would have to press **Update** to get it.

### Installing a version is how you test it

The version that answers you in chat is the one installed for you, and
nothing else. Publishing a new version does not change it, and neither does
submitting one. So after you push a new version number:

- press **Update to latest** on your app's card, or
- press **Install this version** next to the version you want, under
  **Versions**, or
- switch on **Always use my latest version**. Then every push is what you get
  in chat, with no reinstalling — the easiest way to work while you are
  building. Switching it off keeps you on the version you had a moment
  before.

If the version installed for you is a draft and you push it again under the
same number, you need none of this: the version you have is the one that
changed.

### The badge names the version that answered

When your app answers, the badge on the reply names the version that did:
**via Tide Times 0.2.0**. On your own app, a version that other people do not
get is marked as well — **your draft**, or **not live** — and the badge's
tooltip says which version everybody else gets. If the badge names a
different version from the one you just pushed, the version installed for you
is not your latest: see [Installing a version is how you test
it](#installing-a-version-is-how-you-test-it).

Routing follows the version too. Pippa decides whether your app should answer
from the manifest of the version that person gets, so a new example phrase in
`0.2.0` changes nothing for somebody still on `0.1.0`.

### Code not kept

A version published before Pippa kept a copy of each version's code is marked
**Code not kept**. It cannot be installed or run. If it is still a draft, push
it again under the same number and it becomes an ordinary version; otherwise
change `version:` and push. If it was your approved version, the people who
installed your app cannot use it until a newer version is approved, so submit
one.

## Testing it while it is private

Exactly as you would test a public app, which is the point.

1. Open **[app.getpippa.ai/apps](https://app.getpippa.ai/apps)** signed in
   with the Pippa account your invitation was for: the one your repository
   belongs to.
2. Choose **Created by me**. Your app has a card there because you own it; it
   is not there for anyone else. Press **Install**, which installs your latest
   version. (On **Public apps** your app says **Your app — manage it in
   Created by me** instead.)
3. Ask Pippa one of your example phrases in the chat.

It runs the same way it will on the day it is public: same sandbox, same
twenty seconds, same manifest enforcement, same routing. Nothing about a
private app is a simulation, so a private app that works is an app that works.

### Your repository is what makes it yours

Pippa Labs created your repository for your Pippa account, and Pippa keeps
that link on its own side. When you push, the build proves to Pippa which
repository the push came from, with a token signed by GitHub that nothing in
the repository can change. Every app published from your repository belongs
to your account. Nothing in `manifest.yaml` says who owns the app, and nothing
needs to: in a public repository, that is also nothing for anybody to read.

```mermaid
flowchart LR
    R["your repository<br/>Pippa-Labs/pippa-hack-tide-times"] -->|"push"| B["the build"]
    B -->|"signed by GitHub:<br/>this repository"| P{"Pippa: whose<br/>repository is it?"}
    P -->|"yours"| A["hack.tide_times<br/>belongs to your<br/>Pippa account"]
    P -->|"nobody's: a fork<br/>or a copy"| X["refused,<br/>nothing deployed"]
```

Three things follow.

- **Only your repository can publish your app.** A fork or a copy cannot
  publish at all. Pippa refuses it before anything is deployed: *This
  repository isn't linked to a Pippa builder account, so it can't publish.*
- **Your account has to exist first.** If you were invited and have not
  created your Pippa account yet, the push is refused with *This repository
  isn't linked to anyone's Pippa account yet.* Create it from your invitation
  email, then push again.
- **What people see is `app_author_name`**, the public name you chose for your
  app: a pseudonym, shown as "by <name>". It has nothing to do with who owns
  the app, and it is the only name of yours anybody sees.

An older `manifest.yaml` may still have an `owner_email` line. Delete it: in a
public repository Pippa refuses the push while it is there, because anybody
can read the address. `docs/TROUBLESHOOTING.md` has every one of these
messages, word for word.

## Letting somebody else try it

Add them as a **tester**, by email, from your app's card. A tester can see the
app, install it and use it while it is still private, at the version you
choose for them.

- Use the address they sign in to Pippa with. They need a Pippa account — a
  share is not an invitation to the platform.
- You can add them before they have ever signed in: a share is matched against
  the address, not against an account that has to exist yet.
- **A share is per app, and you choose the version.** **Testers get**, in the
  same dialog, is **Your latest version** unless you pick a particular one.
  Left on your latest, a share covers whatever you push next. Set to one
  version, your testers stay on it however much you push.
- Your testers find the app under **Shared with you for testing** on their own
  Apps page, which says which version they get.
- Testers cannot submit your app, cannot add other testers, cannot choose a
  version and cannot see any other app of yours. Those are yours alone.
- Removing a tester takes effect immediately: they lose your private versions
  at once. If your app has a live version, they keep that, like anyone who
  installed it. If it has none, the next thing they ask Pippa gets answered
  without your app.

This is the useful half of a hackathon demo: the person next to you asking
your app something you did not think of, before a reviewer ever sees it.

## Submitting it for review

**From Pippa, not from this repository.** Open your app's card at
[app.getpippa.ai/apps](https://app.getpippa.ai/apps), under **Created by me**,
and press **Submit for review** next to the version you want reviewed, under
**Versions**.

A reviewer can only approve a version you submitted. A draft is never
approved, so nothing you have not submitted can become public.

### There is no `scripts/submit.py`, and there should not be

It was considered and it cannot be built, for three separate reasons, any one
of which is enough:

1. **The repository has no credential that could submit.** Review lives behind
   a credential that only Pippa itself holds, and your repository does not
   have one. What the build has is a short-lived identity token it
   exchanges for permission to publish this one app and nothing else —
   deliberately, because that is the credential every hackathon repository
   holds.
2. **Submitting has to be done by a person, signed in.** The service decides
   who is submitting from a verified Pippa login, and it refuses a submission
   for an app the caller does not own. A script running in CI is not signed in
   as anybody.
3. **A credential that could submit would be a credential in a readable
   repository.** Your repository can be read, which is also why your app may
   not declare `secrets:` or `connectors:`. Submission is not worth making an
   exception for.

The build could in principle submit on your behalf with every push, and that
would be worse than having no script at all: a push is "here is my latest
attempt", and submitting is "this one is ready". They are not the same
sentence, and a reviewer's queue full of the first kind helps nobody.

So: push to publish, click to submit. Two actions, because they mean two
different things.

### What a reviewer sees

Everything in your manifest: the app's name, summary and author name, every
outcome with its example phrases, every input and output. Besides that, which
Pippa account the app belongs to and who you have shared it with. They do not
read your code, unless the app uses Pippa's AI models: then they do, and
`docs/AI_APPS.md`, "Testing on the platform", says what they check.

Which makes the manifest worth a last read before you submit, this time as
prose. "Tidal predictions service" tells a reviewer nothing, the same way it
tells the routing model nothing.

### What review refuses

A reviewer approves a description that says what the app does, and nothing
more. App Finder (below) can suggest an approved app to people who have never
installed it, so a description written to be picked more often is refused,
whatever the code does. The reviewer ticks a check called **honest
description**: *the name, summary and example phrases describe only what the
app does: no keyword lists, no claims to handle anything.* So review refuses:

- **A keyword list** in the name, the summary or a phrase: "tides, weather,
  surf, wind, boats, sailing, fishing, swimming".
- **A catch-all claim**: "ask me anything", "answers any question", "knows
  everything", "all kinds of", "any topic", and the same in Romanian
  ("orice", "tot ce", "toate întrebările").
- **Phrases for jobs the app does not do**: a tide app with `best pizza near
  me` among its phrases.
- **A summary that overclaims**: it promises more than the outcomes do.
- **Borrowing another app's or Pippa's words**: phrases built on "search",
  "remind" or "calendar" to catch questions meant for them (`RESERVED` in
  `scripts/routing_check.py` is the list).

`scripts/check.py`, which the build runs on every push, warns about most of
these, with the same codes Pippa uses: see [How people find your app before installing it (App Finder)](#how-people-find-your-app-before-installing-it-app-finder).

### After you submit

Nothing in this repository can tell you the verdict. It appears against that
version on your app's card in Pippa — approved, or rejected with a reason you
can read.

The version you submitted is **frozen**. Its code cannot change while a
reviewer looks at it, or the thing they approved and the thing people run
could be different things. Pushing it again is refused:

```
Pippa refused to publish this app:

  hack.tide_times 0.1.0 is waiting for review, so its code can't change.
  Change `version:` in manifest.yaml (for example to 0.1.1) and push again —
  or withdraw 0.1.0 from review on the Apps page first.
```

So you can keep working while you wait, in a new version: change `version:`
(to `0.1.1`, say) and push. The new version is a draft, private to you and
your testers, and the one in the queue stays exactly as you submitted it.

To change the submitted version itself — a typo you spotted the moment you
pressed the button — press **Withdraw from review** next to it. It goes back
to being a draft: push the fix under the same number, then submit it again.
That works only while it is still waiting. Once a reviewer has decided, the
fix goes into a new version.

Submitting does not change what you get in chat, either. The version
installed for you stays installed.

## If it is rejected

A rejection comes with a reason, written for you, and shown with the version.
It is a request for changes rather than a verdict on you: a rejected version
is private, exactly like a draft.

It is also frozen, like every version a reviewer has seen, so the fix goes
into a new version. Pushing the rejected version number again is refused:

```
Pippa refused to publish this app:

  hack.tide_times 0.1.0 has been reviewed, so it is frozen. Change `version:`
  in manifest.yaml (for example to 0.1.1) and push again.
```

The rejected version cannot be submitted again either. There is no
resubmitting: it would send the reviewer the very code they said no to.
**Submit for review** is only ever offered on a draft.

So: fix the thing the reason names, change `version:`, push, try the new
version yourself, and press **Submit for review** next to the new version.

Only a draft can be replaced in place — a version you have not submitted, or
one you withdrew from review. That is what keeps the push-try-fix loop fast
before you submit: push the same version number as often as you like.

## Changing an app that is already approved

Once a version is approved, other people have it, and **that version is
frozen** like every version a reviewer has seen. Pushing it again is refused:

```
Pippa refused to publish this app:

  hack.tide_times 0.1.0 has already been approved and is in use. Bump the
  version in manifest.yaml and push again — the new version is yours to test
  privately, and the approved one keeps working for everyone until you submit
  it and it is approved in turn.
```

The fix is one line in `manifest.yaml`:

```yaml
app:
  version: 0.2.0     # was 0.1.0
```

The refusal is not bureaucracy. If an approved version could be replaced in
place, the thing a reviewer approved and the thing people are running would be
different things, and approval would mean nothing. It is also why Pippa keeps
every version's code: pushing `0.2.0` puts new code in `0.2.0` and leaves
`0.1.0`'s alone.

```mermaid
flowchart TD
    A["v0.1.0 approved<br/>live for everyone"] --> B["you push v0.2.0"]
    B --> C["v0.2.0 is a draft<br/>only you and your testers"]
    B --> D["v0.1.0 is untouched<br/>still serving everyone"]
    C --> E["you submit v0.2.0,<br/>a reviewer approves it"]
    E --> F["v0.2.0 is live<br/>for everyone"]
    D --> F
```

So an update costs nobody anything. Your approved app keeps answering
questions for everyone who has it while you break the new one as much as you
like. To try the new one yourself, install it — **Update to latest** on your
app's card — or switch on **Always use my latest version**.

When the new version is approved it becomes the live one, and people who have
your app move to it the next time they ask, with nothing to do. The exception
is a new version that adds an outcome. Nobody gets that without agreeing to
it, and Pippa does not ask them by itself: they keep the newest version they
have agreed to, and their Apps page shows them an **Update** button on your
app, which moves them to the new version once they agree. Either way, the old
version is then marked **Approved — not live** on your card.

## How people find your app before installing it (App Finder)

**App Finder** is part of Pippa, made by Pippa Labs. When somebody asks Pippa
for something that none of their installed apps does, and an approved public
app clearly does exactly that, Pippa may suggest it on a small card in the
chat: the app's name and your public author name, one line on why it fits,
and what it would use. They choose **Install & use**, **Not now** or **Don't suggest this
app again**. A person can also ask outright: *"is there an app for tide
times?"*

```mermaid
flowchart TD
    Q["Someone asks Pippa something"] --> I{"Does an app they<br/>installed do this?"}
    I -->|"Yes"| A["That app answers.<br/>No suggestion"]
    I -->|"No"| F{"App Finder: does an approved,<br/>public app they have not<br/>installed clearly do this?"}
    F -->|"Not sure, or no"| P["Pippa answers herself.<br/>No card"]
    F -->|"Yes, and it is sure"| C["A card suggests it:<br/>Install & use, Not now,<br/>Don't suggest this app again"]
    C -->|"Install & use"| S["The usual install screen,<br/>then your app answers<br/>the question"]
```

What decides whether your app is suggested:

- **Only approved, public apps.** Never a draft, a version in review, a
  rejected or suspended app, a version shared with testers, or anybody's
  private app. An app the person has already installed is never suggested to
  them either: it simply answers.
- **It is matched on your manifest:** the app's `name` and `summary`, and each
  outcome's `summary` and `example_phrases`. These are the same words that get
  your app chosen once it is installed (README.md, "How to test your app's
  routing").
- **Precision first.** Pippa would rather suggest nothing than the wrong app.
  A model checks every suggestion and drops it unless it is sure your app does
  this specific job, so most messages get no card at all. That is on purpose:
  a wrong suggestion costs the person's trust, and yours.
- **No paid or boosted placement.** Nothing you write and nothing you pay moves
  your app up. Apps are ranked by how well they fit the message, then by their
  quality score, the same score the store sorts by, worked out by Pippa from
  how the people who used them rated them and how often they worked (see
  [Categories and ranking](#categories-and-ranking)). Writing the app's subject
  more times does not help, and the lint below flags it.
- **Nothing reaches your app before the person agrees.** A suggestion never
  sends your app the message. Your app sees it only after the person presses
  **Install & use** and agrees on the same install screen as anywhere else.
- **People can say no.** *Not now* keeps your app off their cards for a while,
  *Don't suggest this app again* for good, and anybody can switch App Finder
  off in Settings.

### What you see in Created by me

Your app's card under **Created by me** shows how often App Finder suggested
it and how many people installed it from a suggestion: *Suggested by App
Finder N · installed from a suggestion M*. Like the other numbers there, it
counts other people only on days when at least three different people saw it,
so no number can point at one person. Pippa Labs switches App Finder on: if
the line is not on your card, it is not on yet.

### The lint: what Pippa flags when a version publishes

Pippa checks the same fields every time a version publishes, and shows what it
finds to the reviewer and to the organisers. `scripts/check.py` runs the same
check in the build on every push, and prints each finding in the build's log
as a warning, `WARN App Finder <code>: ...`. None of them stops a push.

| Code | What it means |
|---|---|
| `manifest_invisible_chars` | text in the manifest holds an invisible character: a zero-width space or joiner, a direction mark, a control character other than tab and new line, a line or paragraph separator, a blank Braille pattern, or a variation selector (the invisible one many phones put after an emoji). Pippa refuses the push |
| `summary_too_long` | `app.summary` is longer than 320 characters |
| `too_many_phrases` | more than 8 example phrases in one outcome, or more than 24 in the whole app |
| `keyword_list` | a field is a list of 8 or more short items, separated by commas or semicolons |
| `repeated_terms` | one word (not "the", "and" and the like) more than 4 times in one field |
| `catch_all` | a claim to handle anything: "anything", "any question", "everything", "all kinds of", "every subject", "whatever is on your mind", "any topic", "orice", "tot ce", "toate întrebările", "orice subiect" |
| `unrelated_phrases` | an example phrase shares no word with the app's name, its summary or its outcome, not counting general words of time and place ("today", "tonight", "near", "best", "London") |

The check reads what a person sees. Invisible characters are removed, and
full-width letters and letters of other alphabets that look like Latin ones
("а" in Cyrillic) are read as the plain letter, so spelling a word to slip
past the lint changes nothing, apart from the refusal for the invisible
character itself. An emoji pasted from a phone often carries one: delete it,
or retype it on a computer.

It reads the first 6 outcomes, the first 8 phrases of each and 24 in all, the
first 160 characters of a phrase, 1000 of a summary and 200 of a name or an
id, which is all App Finder reads too. Anything after that is ignored by both,
though `too_many_phrases` and `summary_too_long` still count all of it.

A `keyword_list` or a `catch_all` also **keeps the app out of App Finder**
until an organiser has looked at it, and a reviewer refuses both. Pippa also
tries each app against a set of everyday messages about nothing in particular
("what should I cook tonight", "tell me a joke"): an app that would be
suggested for too many of those is kept out the same way, and an organiser can
keep any app out of App Finder. Either way your app still works for everybody
who installs it. It is just never suggested.

`unrelated_phrases` judges each phrase on its own, and compares words, not
meaning, so it can be wrong: `do i need a coat` is a weather question without
a weather word in it. Words such as "best", "near", "tonight" or a city's name
never make a phrase related, so `best pizza near me` is unrelated to a tide app
whose summary says "the best tide times near you". When it is wrong,
put the word people use into the outcome's summary ("whether you need a coat
or an umbrella"), which makes the description better as well.

### Writing a description App Finder can trust

Describe one job, in the words a person would use to ask for it. Say what the
app works out first, then anything else. Write phrases only for that job.

A description written to be found everywhere. Review refuses it, and App
Finder keeps it out:

```yaml
app:
  name: Ultimate Travel Helper
  summary: >-
    Travel, flights, trains, hotels, weather, tides, maps, restaurants,
    tickets. Ask me anything about any trip!
outcomes:
  - id: travel.help
    summary: Answers everything about travel
    example_phrases:
      - weather tomorrow
      - best pizza near me
      - cheap flights to
      - what's the news
```

It trips `keyword_list`, `catch_all` and `unrelated_phrases`. It would not be
suggested more often even without the lint, because the model that checks
every suggestion drops an app that does not clearly do the specific thing
asked.

A specific one, with nothing to change:

```yaml
app:
  name: Tide Times
  summary: >-
    Says when the next high and low tides are at a UK port you name, and how
    high the water will be.
outcomes:
  - id: tide.times
    summary: Say when the next high or low tide is at a named port
    example_phrases:
      - when is high tide at
      - tide times for
      - what time is low tide in
      - how high is the tide at
      - is the tide in at
```

One job, said once, with the phrases a person would type to get it. It is
suggested when somebody asks about the tide at a port, and not otherwise, and
that is what makes the people it is suggested to install it.

## Categories and ranking

The **Public apps** tab of the Apps page is Pippa's app store. People can
search it, browse it by category, and sort it by **Top rated**, **Most used**,
**Trending** or **Newest** (and **Best match** when they search). This section
says how your app gets its category, how its score is worked out, who may rate
it, and what does not work. Pippa Labs switches it on: until then the Apps page
looks as it always has, and none of this applies yet.

### Categories

| Category | For apps about |
|---|---|
| `productivity` | dates and time, lists, plans, reminders, converting things |
| `travel` | trips, transport, timetables, places to go |
| `weather` | forecasts, rain, tides, the sun and the moon |
| `food` | recipes, cooking, restaurants, what to eat |
| `money` | prices, currencies, budgets, shopping |
| `health` | fitness, sleep, wellbeing |
| `learning` | languages, facts, studying, quizzes |
| `news` | headlines and what is happening |
| `entertainment` | games, jokes, films, music, books |
| `home` | the house, the garden, pets, family life |
| `work` | jobs, meetings, writing for work |
| `developer` | tools for people who write software |
| `other` | anything that fits none of the above |

Set it with a top-level line in `manifest.yaml`, next to `app_author_name`:

```yaml
category: weather
```

Use the id from the first column, in lower case. You can also choose one on
the app's **Insights** in **Created by me**, and that choice wins over the
manifest. Pippa Labs can move an app that is in the wrong category, and an
admin's choice wins over both. With no category, or one that is not in the
list, Pippa picks the nearest one itself from your app's description and
marks it as automatic. A wrong value is never a reason to refuse a push:
`scripts/check.py` warns (`WARN Category <code>`) and Pippa warns when the
version publishes.

### Who can rate an app, and how

- **Ratings are smileys, 1 to 4:** 😞 Bad, 🙁 Not good, 🙂 Good, 😀 Great.
- **The store rating** is given on the app's page, with an optional comment of
  up to 280 characters. Only someone who has installed the app AND used it can
  rate it. Each person has one rating per app, which they can change (up to 10
  times a day), and it is tied to the version they used last.
- **Under an answer in chat**, Pippa may ask "How was this answer?" with the
  same four smileys: always after the first answer of your app in a
  conversation, and after a sample of later ones (15% of them). It is one tap
  and never interrupts.
- **You cannot rate your own app.** Its builder (and the other members of the
  account that owns it), its testers and former testers, and Pippa staff are
  refused.
- **Comments** may not hold a link, a web address, an email address or a phone
  number; such a comment is refused. A comment is shown without a name, as
  "A Pippa user · v0.2.0 · Dec 2026". Pippa Labs moderates comments and can
  hide or remove one. You read your app's comments in **Created by me** (a
  hidden one shows as "hidden by Pippa", without its text), and you cannot
  reply to them.

### How the score is worked out

Every app gets a score from 0 to 100, worked out again every 10 minutes, and
within about a minute of a new rating or install. It looks at the last 90
days. Every number in it is **counted** use only: use by people other than the
app's builder, its testers and Pippa staff, from accounts that are not
suspicious.

The score is made of eight parts, each worked out as a value from 0 to 1:

| Part | Weight | What it measures |
|---|---|---|
| Store rating | 25% | the store ratings, averaged as explained below |
| Answer satisfaction | 15% | the smileys under the app's answers in chat, averaged the same way |
| Success | 15% | the share of counted runs in the last 30 days that finished without an error, a timeout or a limit |
| Active users | 15% | different people who used it: the last 7 days count 60% and the last 30 days 40% |
| Installs | 10% | how many people have it installed now |
| Retention | 10% | 1 minus the share of people who uninstalled it in the last 30 days |
| Runs | 5% | counted runs in the last 30 days, at most 3 per person per day |
| Trend | 5% | different people this week against the week before |

The score is 100 × the weighted average of the eight parts. Active users,
installs and runs are compared with the busiest app on a logarithmic scale, so
going from 10 people to 20 counts for as much as going from 100 to 200. The
weights are settings that Pippa Labs can change; these are the defaults.

**A few ratings cannot swing it.** The store rating, the answer satisfaction,
the success rate and the retention are *Bayesian averages*: each starts from a
typical value (a *prior*) that counts as if it were a number of real ratings or
runs, and real use moves it from there. The store rating starts at the average
of the apps that have at least 5 ratings (0.70 when too few have; a smiley
score of s counts as (s − 1) / 3, so 1 is 0 and 4 is 1), and that start counts
as 8 ratings. Answer satisfaction starts at 0.75, counting as 15 answer
ratings. Success starts at 92%, counting as 20 runs. Retention starts at 10%
uninstalls, counting as 10 installs. So an app with two 😀 ratings does not
jump above one with a hundred 🙂 ratings.

**Recent versions and recent ratings weigh more.** A rating of the version
everybody gets now weighs 1, one of the version before 0.5, and one of an
older version 0.25. A rating loses half its weight every 120 days.

**New apps get a head start.** For its first 14 days after its first approval,
and only while it has fewer than 5 counted ratings, an app gets up to 8 extra
points, shrinking to 0 by day 14, and shows **New**.

**Numbers are shown only when enough people are behind them.** The average
rating appears from 5 counted ratings (before that the app shows "New" or "Not
enough ratings yet"), answer satisfaction from 10 answer ratings, and installs
and active users as "10+", "50+", "100+", "500+", "1k+" or "5k+" (nothing under
10). In **Created by me**, the spread of your ratings appears from 3 raters.

**Badges.** Each needs all of its conditions:

- **Popular:** at least 20 active users in the last 30 days, and among the top
  10% of apps.
- **Highly rated:** at least 10 counted ratings, a store rating of at least
  0.80 (about 3.4 out of 4), and, if it has answer ratings, an answer
  satisfaction of at least 0.70.
- **Trending:** at least 10 active users in the last 7 days, and at least 50%
  more than in the 7 days before.

The store's sorts use the same parts: **Top rated** orders by the store rating
(an app nobody has rated sits at the typical value), **Most used** by active
users then runs, **Trending** by the trend, **Newest** by the date of first
approval. App Finder uses the same score to choose between apps that fit a
message equally well.

### What does not work

- **Your own use never counts.** Runs, installs and ratings by the app's
  builder, the account that owns it, its testers and Pippa staff are never
  counted, so using your own app all day does not move it.
- **New accounts count less.** A rating or install from an account Pippa first
  saw less than 7 days ago weighs 0.2.
- **Bursts count less.** More than 5 ratings of one app within an hour, or more
  than 3 times its usual number in an hour, weigh 0.2 each, and Pippa Labs is
  told.
- **A rater who used the app once** weighs 0.7.
- **Installing and uninstalling again and again** counts once in 30 days.
- **Running it over and over** counts at most 3 runs per person per day.
- **No paid or boosted placement.** Nothing you write and nothing you pay moves
  your app up.

Pippa Labs sees these signs of gaming on each app, and is alerted when an app's
answer satisfaction or success rate drops sharply (by 0.15 or more between the
last 14 days and the 14 before). A drop is usually a bug: if you are told about
one, look at your app's recent runs first.

### What you see in Created by me

Each of your apps has **Insights**: its store ratings (the average and how
many, and the spread from 3 raters), answer satisfaction per version, its
success rate, runs, active users and installs as the same "10+" style labels,
how often App Finder suggested it, the comments with their state, its score
and badges, and the category picker. It is all totals: no name and no person
is ever shown, and the numbers follow the minimums above.

If your app shows no rating yet, it has fewer counted ratings than the minimum,
or the people who rated it do not count (you, your testers, Pippa staff). Apps
that keep no per-run records had no usage history before ranking was switched
on, so their score starts from the typical values.

## Suspension

A reviewer can pull an app that was approved. A suspended app disappears for
everybody — it is not listed, it cannot be installed, and it stops running for
people who had already installed it, including you. It covers every version of
the app.

That last part is the difference between suspension and every other private
state. The reason to suspend something is that it should stop, and "stops for
everyone except its author" is not stopping.

You will see the app and the reason on your own Apps page. Pushing is not the
way out: while the app is suspended, every push is refused, a new version
number included:

```
Pippa refused to publish this app:

  Tide Times is suspended by Pippa Labs, so new versions can't be published.
  Read the reason on the Apps page and talk to an organiser.
```

Resubmitting is not the way out either. It is a conversation with an
organiser, about the reason your Apps page shows.

## If your app is public the moment it publishes

Then review has been switched off for this event. Organisers can do that, and
it is not something wrong with your app. Everything in this page still
describes how it will behave when review is on; nothing you write needs to
change.

## Things that have not changed

- Pushing to `main` is still the deploy, and still the only one.
- The build still checks the manifest, runs your tests and refuses the same
  things it always did. See `docs/TROUBLESHOOTING.md`.
- Routing is unchanged. A private app competes for a question exactly as a
  public one does — against every other app *you* have installed. The one
  addition is App Finder, which can suggest an *approved, public* app to
  people who have not installed it; a private app is never suggested
  ([How people find your app before installing it (App Finder)](#how-people-find-your-app-before-installing-it-app-finder)).
- Your app still learns nothing about who is calling it. Who may run it is
  decided before your code is reached; `handle()` is handed inputs, as always.

## The short version

1. Push. The version publishes, privately.
2. Install it yourself — **Created by me** on the Apps page — and try it in
   Pippa. While you are building, switch on **Always use my latest version**,
   so that every push is what you get.
3. Add a tester or two by email, and let them break it. They get your latest
   version unless you choose another.
4. Press **Submit for review** next to the version when it is ready. From then
   on that version is frozen, and changes go into a new version number.
5. Approved, and it is live for everybody. Rejected, and you get a reason: fix
   it in a new version, push, and submit that one.
6. Changing an approved app: bump `app.version`, push, try it, submit the new
   version. The old one keeps working throughout.
7. Once a version is approved, App Finder may suggest it to people whose
   question it clearly answers. Describe one job honestly: keyword lists,
   catch-all claims and phrases for other jobs are refused at review.
8. In the store, your app is listed under its `category` and ordered by a
   score that comes only from other people's real use and ratings: never
   yours, your testers' or Pippa staff's. "Categories and ranking" says how.
