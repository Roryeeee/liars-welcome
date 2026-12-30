# Liars Welcome: design

28 December 2026. Approved by you on the condition that the interface is clean, friendly and well executed. Lines marked (my call) are my proposals.

**Where we are:** stage 1 is built: 30 tables, 91 dailies and 150 endless tables, all proven solvable by reasoning, with hints that explain. The interface is done early, and so are 16 of the 24 guests: sculpted and lit in Blender with a painted 1940s noir finish, inspired by Deadlock's character cards but all our own inventions. `studio/` makes them (`bash run.sh <name>`, then `python cast.py`). `python android/build.py` makes the Android app. Next is the stage 1 test with 5 new players.

## What it is

You host parties where some guests lie. Every guest says who sits right beside them. Swap seats until every honest guest is right and every masked liar is wrong.

**Why we're making it:** you want a unique puzzle game for everyone, not only kids, that people open when they are bored, and that can earn money worldwide.

**The one sentence that sells it:** "Seat the liars where they're wrong."

## Goals

- A new player understands the rule within 20 seconds, without reading.
- Every table can be solved by thinking. Nobody needs luck or random swapping.
- It is good for 2 minutes or 40. No timer, works offline and on mute.
- Players recognise and talk about the guests.

## What would make it a failure

- Players win by swapping at random until everything lights up.
- It feels like homework, or like a kids' game.
- It annoys people with ads, lives, coins or fake urgency.
- We spend months on it before strangers have shown that they come back.

## The first prototype's biggest weakness (now fixed)

The computer picked tables that had few answers. It did not check that a person can *reason* their way there, and many tables had several answers. That was the first thing to fix, because the quality of the tables is the game.

## The full game

### Tables

- 120 tables in 8 parties of 15, opened strictly in order (my call, same as Thumb).
- Each table has exactly one answer, not counting identical guests trading places.
- A reasoning solver proves every table can be solved in small steps, such as "only this seat has three neighbours, so the guest who claims three goes there". It also rates difficulty by which steps are needed, and how many.
- Difficulty rises across the whole game. Each party opens a little easier than the last one closed, and ends on a hard table.

### Each party adds one new idea

| Party | New idea | What it changes in your head |
|---|---|---|
| 1. House party | Honest guests, then the first liar | The basic rule |
| 2. Wedding | Bigger rooms, four suits, more liars (locked guests now start in party 1, because most rooms need one to have a single answer) | Longer chains of thought |
| 3. Night train | Odd rooms with gaps and corners | Seats are not equal |
| 4. Theatre | Guests who talk about their whole row | Look along a line, not only beside |
| 5. Embassy | Guests who talk about liars: "one liar beside me" | Masks become clues |
| 6. Casino | Someone whose mask is hidden: honest or lying? | Work out who they are and where they go |
| 7. Island hotel | Couples who move as one | Two seats at a time |
| 8. The last party | Everything together | Mastery |

Ideas 4 to 7 are untested. Each must be fun in a rough version before it gets art. Weak ones are cut, and the game gets shorter, not padded.

### Daily and endless

- **Daily:** the same table for everyone in the world, harder towards the weekend. After solving, share a small picture-only result that gives nothing away.
- **Endless:** made on the phone, using the same solver, so the quality matches.

### Help that teaches

- First tap on Hint: lights up the guest to think about and the seats that matter.
- Second tap: shows the move.
- Hints are free (my call). Selling hints would reward us for making unfair tables.

### Guests

- A cast of 24 adults from around the world. Each has a name, a face you would know in silhouette, a way of dressing and a small habit when happy or annoyed.
- The same people return at different parties, and a few running stories play out in who arrives with whom. No text is needed to follow them.
- Anyone can be a liar on a given night. The mask is the only sign, so no kind of person is ever "the liar type".
- The prototype's faces are placeholders built from eight repeated heads. They will all be redrawn.

### Feel and sound

- Picking up a guest has weight. Neighbours glance at them. Setting them down gives a chair scrape and settle.
- Each guest who becomes happy gives a soft, tight pop. No beeps or notes, as with Peel.
- The last guest sets off the party: lights warm up, everyone reacts, about one second, always skippable.
- Works fully with sound and vibration off.

### Everyone can play

- Suits have both a shape and a colour, so colour blindness is no problem.
- Works one-handed, by dragging or by tapping two guests. Large text is respected.
- Very few words: about 40 short lines to translate for the first release.

## How it earns

- Free: parties 1 to 3 (45 tables), the daily and ten endless tables a day.
- One payment opens everything for good. No forced ads, lives or coins (my call).
- **The trade-off:** ads would probably earn more per player at first. But ads were the main complaint in most of the hit games whose reviews we read, and a small game needs people to recommend it. If players stay but nobody pays, we look at this again.

## Approaches considered

1. **Prove it, then grow it (recommended).** Perfect the first 30 tables, show them to strangers, and only build the rest if they come back. Slower to look finished, but cheap to be wrong.
2. **Build all 120 tables and full art, then release.** Looks impressive sooner. If the core is not sticky, months are lost.
3. **Release the prototype now with ads.** Fastest. The tables are not good enough, and first ratings are hard to repair.

## Order of work, with stop signs

| Stage | What gets built | Go on only if |
|---|---|---|
| 1. Fair tables | Reasoning solver, 30 hand-checked tables, teaching hints | 5 people who have never seen it reach table 10 without help, and at least 3 ask for more |
| 2. The feel | Three style pictures to choose from, then 8 finished guests, movement and sound | You and those players clearly prefer it to the prototype |
| 3. Closed test | Android app with the 30 tables and the daily | 12 or more testers for 14 days, and about a third still open it in week two |
| 4. Small release | 45 to 60 tables in one or two countries, a few hundred players | Day 1 return is above 30% and day 7 above 10% |
| 5. Full game | All 8 parties, languages, iPhone, worldwide release | |

If a stage fails, we fix that one thing and test once more. If it fails again, we stop, and we have lost weeks instead of months.

**About those numbers:** GameAnalytics' 2026 medians, as reported second-hand, are roughly 22% on day 1 and 4% on day 7, so the stage 4 targets are deliberately well above ordinary. Check them against the original report before using them to decide.

**About stage 3:** Google requires personal developer accounts created after 13 November 2023 to run a closed test with at least 12 testers, opted in for 14 days in a row, before they can release to everyone. The testers have to be real people. Do not buy them.

## How it is made (my calls)

- Web technology wrapped as an Android and iPhone app, the same way as Peel, so the build steps already exist.
- The rules stay in one file with no drawing code, so every table can be tested automatically.
- Player counts for stage 4 are measured anonymously, and the store page says so.

## Only you can do these

- Create the Google Play developer account, pay its fee and confirm your identity.
- Find the first 5 players, then the 12 testers.
- Choose the art style from finished examples.

## Not in the first release

Multiplayer, accounts, a level editor, seasonal events, and any chat or player-made content.

## What nobody can promise

That it will be a hit. The plan is built to find out quickly and cheaply, and to give the game its best chance if players do like it.
