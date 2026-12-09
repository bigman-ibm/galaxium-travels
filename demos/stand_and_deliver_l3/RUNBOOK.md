# Stand & Deliver — IBM Bob Level 3 Demo Runbook

This runbook prepares the environment for your IBM Bob Level 3 Stand & Deliver recording.
Follow **every setup step** before you start recording. Steps marked ⚠️ require manual action.

---

## Demo overview

**Scenario:** You are showing a hypothetical client — *Meridian Financial Services, a mid-sized UK asset manager* — how IBM Bob accelerates their software delivery team. The demo is built around **Galaxium Travels**, a realistic multi-service booking application (Python backend + React frontend + Java microservice).

**What you will show on camera:**
1. A product backlog item (GitHub issue) describing a real feature request
2. Bob reading the codebase, understanding the architecture, planning the work
3. Bob implementing the feature across multiple files and services — live
4. Tests passing, build succeeding, a pull request opened — all autonomously

**AI Maturity Curve positioning:** **Delegate** — moving beyond assist (tab-completion) to giving Bob a complete task and trusting it to deliver a working, tested result.

**Duration:** ~12 minutes of recording.

---

## Part 1 — Setup (do this before recording)

### Step 1 — Verify prerequisites

```bash
node --version    # must be 18+
python3 --version # must be 3.11+
git --version
gh auth status    # must show bigman-ibm/galaxium-travels
```

### Step 2 — Install frontend dependencies (first time only)

```bash
cd /path/to/galaxium-travels/booking_system_frontend
npm install
cd ..
```

### Step 3 — Install backend dependencies (first time only)

```bash
cd booking_system_backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd ..
```

### Step 4 — Create a fresh demo branch

Always create a **new** branch — never reuse one from a previous run.

```bash
git checkout main
git pull origin main
git checkout -b stand-deliver-ma-01   # increment NN for each new run
git push -u origin stand-deliver-ma-01
```

> If `git checkout -b` fails with "already exists", increment the counter.

### Step 5 — Verify the branch is clean

```bash
# Check 1: feature not already implemented
git show HEAD:booking_system_backend/schemas.py | grep CancellationPreviewOut
# Expected: no output

# Check 2: clean working tree
git status --short
# Expected: empty or only untracked files (??)
```

If Check 1 returns a match, the feature was merged into main. Revert it before continuing.

### Step 6 — Open browser tabs

```bash
open -a "Google Chrome" \
  "https://github.com/bigman-ibm/galaxium-travels/issues/3" \
  "https://github.com/bigman-ibm/galaxium-travels" \
  "http://localhost:5173"
```

### Step 7 — Start the application ⚠️ Manual

Open a **new terminal tab** and run:

```bash
./start.sh
```

Wait until you see:
```
  ➜  Local:   http://localhost:5173/
```

### Step 8 — Start Bob Shell ⚠️ Manual

Open **another** new terminal tab and run:

```bash
bob
```

You are now ready to record.

---

## Part 2 — Stand & Deliver script

> **Recording tip:** Read the [SAY] lines to camera. Perform the [DO] actions live. Pause naturally between sections — this is a conversation, not a race.

---

### 🎬 OPENING — set the scene (60 seconds)

**[SAY]**

> "Hi — I'm [your name], and today I want to show you something that changes how a software team works day to day.
>
> The challenge I hear most from engineering leaders — especially in financial services — is not a shortage of developers. It's the gap between what the business asks for and what the team can actually ship. Product backlogs keep growing, context-switching burns cycles, and the work that actually creates customer value — building features, writing tests, reviewing code — gets squeezed.
>
> At Meridian Financial Services, the picture is familiar. A twelve-person team, a backlog of around forty open tickets, and a sprint velocity that's been flat for three quarters. They're not slow because they're not working hard. They're slow because every feature requires three or four people to coordinate, every PR needs a manual review, and every junior engineer needs guidance on where to start.
>
> IBM Bob changes that equation. I'm going to show you, live, how Bob takes a feature request from a GitHub issue all the way to a working, tested, committed implementation — without me writing a single line of code."

---

### 🎬 ACT 1 — show the problem (90 seconds)

**[DO]** Switch to Chrome. Navigate to `http://localhost:5173`. Show the running Galaxium Travels app.

**[SAY]**

> "This is Galaxium Travels — a realistic booking application. It has a Python REST API, a React frontend, and a Java microservice handling flight reservations. It's a reasonable stand-in for a production system: three services, shared database, end-to-end tests.
>
> Let me show you something that's missing."

**[DO]** Click **My Bookings**. Show the booking list. Click the **Cancel** button on a booking. Show that the cancel dialog just says "Are you sure?" with no information.

**[SAY]**

> "If I try to cancel a flight, I'm asked to confirm. But I have no idea what I'll get back. Will I get a full refund? A partial credit? Nothing at all? Every real travel site — British Airways, easyJet, Trainline — shows you the breakdown before you confirm. This app doesn't. It's a gap that's been sitting in the backlog for three months."

**[DO]** Switch to Chrome. Open the GitHub issue tab: `https://github.com/bigman-ibm/galaxium-travels/issues/3`

**[SAY]**

> "Here it is in the backlog — issue number three: *Refund preview on cancel*. It's a medium-sized feature: a new backend endpoint, a schema change, frontend UI, unit tests. Under normal circumstances, a mid-level developer would spend half a sprint on this. Let me show you what happens when Bob picks it up."

---

### 🎬 ACT 2 — delegate to Bob (3 minutes)

**[DO]** Switch to the terminal running Bob. Type:

```
Implement issue #3 from bigman-ibm/galaxium-travels. Read the issue, understand the codebase, plan what needs to change, then implement it on the current branch. Run the tests before committing.
```

**[SAY]** *(while Bob reads the issue and explores the codebase)*

> "Watch what happens first. Bob doesn't start typing code immediately. It reads the issue, then goes into the codebase — the backend services, the schemas, the existing tests, the frontend. It's building a mental model of the system before it touches anything.
>
> This is what we mean by *Delegate* on the AI Maturity Curve. We're not asking Bob to autocomplete a function. We're handing it a complete task — a user story with acceptance criteria — and trusting it to deliver. That's a different category of capability."

**[DO]** Let Bob continue. Point to what it's reading — `booking.py`, `schemas.py`, `server.py`.

**[SAY]**

> "Notice Bob found a subtlety without being told — the departure time format is inconsistent across the codebase. Seed data uses ISO 8601, but test fixtures use a different format. If a junior developer missed that, the feature would work in development and break in production. Bob caught it in the planning phase."

---

### 🎬 ACT 3 — watch the implementation (3 minutes)

**[SAY]** *(as Bob writes code)*

> "Now it's writing. It's adding the cancellation policy logic to the booking service — the tier calculation based on days to departure. Then it's adding the new endpoint to the server, above the MCP mount point, so the tool is automatically exposed to AI agents. Then the schema. Then the frontend.
>
> Every change it makes is consistent with the existing code style. It's using the same Union type pattern the rest of the service layer uses. It's not inventing a new pattern — it's following the ones already there."

**[DO]** When Bob opens files, zoom in briefly to show it editing `booking_system_backend/services/booking.py`, then `server.py`, then the frontend.

**[SAY]**

> "The frontend gets a segmented proportion bar — refund, fee, and travel credit shown as colour-coded bands. That's not a spec we gave Bob. It inferred that from the design notes in the issue. It read the design intent and translated it into code."

---

### 🎬 ACT 4 — tests pass, PR opens (2 minutes)

**[DO]** Watch Bob run the test suite. Show it passing.

**[SAY]**

> "Before it commits anything, Bob runs the test suite. Not just for the new code — it runs the full backend suite to make sure nothing regressed. The tests include the new cancellation policy unit tests Bob wrote itself, covering all four refund tiers, including edge cases around the date boundary."

**[DO]** Watch Bob commit and push to the branch, then open the pull request.

**[SAY]**

> "And there it is — a pull request, on the branch I created for this demo, with a description that covers what changed, why, and how to verify it. That is a complete feature cycle: issue to PR, with tests, in under ten minutes."

**[DO]** Switch to Chrome. Navigate to `https://github.com/bigman-ibm/galaxium-travels`. Show the new PR.

**[SAY]**

> "In a real Meridian engagement, that PR would trigger a Bob-powered review workflow — a second agent reads the diff and posts a structured review comment, flagging anything it finds before a human even looks at it. Code review as a service, running on every push."

---

### 🎬 ACT 5 — the value case (90 seconds)

**[SAY]**

> "Let me bring this back to Meridian. They have forty items in the backlog. If a third of those are medium-sized features like this one — and that's a conservative estimate — that's roughly three hundred developer-hours that could be recaptured. At a fully-loaded day rate of £650 for a mid-level engineer in London, that's close to £200,000 of capacity sitting in a backlog.
>
> Bob doesn't replace your team. It removes the friction that stops your team from moving fast. Junior engineers stop being blocked waiting for guidance. Senior engineers stop spending mornings on PR reviews. Architects stop being pulled into implementation detail. Everyone operates at their highest level.
>
> And this is where Meridian is right now — at the **Delegate** stage of the AI Maturity Curve. They're past co-pilot assistance. They're ready to hand Bob complete tasks. The next step, **Tailor**, is where you train Bob on your internal standards — your coding guidelines, your security policies, your architecture patterns — so every piece of code it ships is already compliant before it reaches a reviewer."

---

### 🎬 CLOSE — call to action (60 seconds)

**[SAY]**

> "What I'd propose as the immediate next step is a focused proof-of-experience workshop with the Meridian engineering leadership team. Three hours, on-site, using their actual codebase and their actual backlog. By the end of that session, we'd have Bob running against a real Meridian ticket, their team would have seen it work in their environment, and we'd have a concrete view of where the highest-value automation sits.
>
> I can hold three dates in January — it would be good to get the VP of Engineering and two or three tech leads in the room. Can we agree on that today?"

---

## Part 3 — Post-demo cleanup

After the recording, clean up the demo branch to leave the repo clean for the next run:

```bash
# Delete local branch
git checkout main
git branch -D stand-deliver-ma-01

# Delete remote branch
git push origin --delete stand-deliver-ma-01

# Close the PR if it was opened as a draft
gh pr close <PR_NUMBER> --repo bigman-ibm/galaxium-travels
```

---

## Checklist — evaluator scoring guide

| Criterion | Where it appears in this script |
|---|---|
| **1. Pain point + value proposition** | Opening + Act 1: backlog growth, sprint velocity, £200k capacity |
| **2. Use case** | Act 2–4: Delegate — full issue-to-PR lifecycle, live |
| **3. AI Maturity Curve** | Act 2 (Delegate explained), Act 5 (Delegate → Tailor roadmap) |
| **4. Call to action** | Close: specific PoX workshop, January dates, named stakeholders |

**Target scores:**
- Criterion 1: 5 — specific client (Meridian), quantified value (£200k), inaction feels costly
- Criterion 2: 5 — robust use case, live implementation, unanticipated obstacle raised (date format)
- Criterion 3: 5 — Delegate stage explained, next step (Tailor) outlined as progression
- Criterion 4: 5 — specific PoX ask, timing (January), named attendees, explicit commitment request
