# Local Workflow: The Reasons

*For humans.* This file explains [`WORKFLOW-LOCAL.md`](WORKFLOW-LOCAL.md). It
carries no rule. For each section it repeats the rule, states its intended
effect, and gives the motivation, most of which is an owner direction with a
date.

## The Two Halves

**Rule.** `WORKFLOW.md` binds where it speaks; this file binds where it is
silent; the root `WORKFLOW.md` is the source of the packaged definition.

**Intended effect.** Contributors can rely on the generic half being the same
everywhere and find the project's own facts in one place.

**Motivation.** DevCapsule is also the project that develops the generic
definition, so its root `WORKFLOW.md` is the source rather than an installed
copy. That is an exception by the definition's own rule and is recorded as
one. Everything else in the local file is what any adopting project would
record.

## Version Scheme

**Rule.** PEP 440; `X.Y.Z.dev0` between releases; the release branch's first
commit sets or confirms `X.Y.Z`; `main` reopens at the next patch; candidate
and local markers are never authored; one authored copy, mirrored by two
frontmatters, set by one command.

**Intended effect.** The source always orders correctly against the release it
works toward, and the three copies of the version never disagree.

**Motivation.** The `dev0` form is what pip and NumPy carry on their main
branches; the suffix stays `dev0` because the commit identifies the build.
Candidate builds are stamped from their tags and local builds from their
environment, so authoring either in the source would make the source lie about
what it is. One command sets all three copies and the gate checks they agree,
because a mismatch between the declaration and the definition's frontmatter is
reported as a defect by the tooling.

## Release Policy And Documentation Refs

**Rule.** The operator guide is the policy; default ref spelling; GitHub
Actions builds candidates; a resolved main disposition gates each candidate;
downloaded-artifact smoke evidence is required; a release includes its
documentation. The integration tests run before a candidate exists: the
workflow runs those it can, and for those that need a Docker daemon it
looks on `main`, where the acceptance record also lives, for the record
of a run on the candidate's source, and refuses the candidate when there
is none or it says the run failed. At least one end-to-end test runs for every release, on
the accepted candidate's own bytes; the same record holds that run, the
release notes say which tests ran and, when not all of them, why those,
and the final-tag job refuses a release whose notes and record disagree. Promote the manifest on the release branch before the final
tag and merge it to `main`. Fork `docs-<version>` at the promotion commit
with `git push origin HEAD:refs/heads/docs-X.Y.Z`. Its `docs/` tree must
match the final tag, which the final-tag job checks. These branches carry
later documentation corrections and are never merged or rebased.

**Intended effect.** A release is reproducible from its tag, its documentation
is published for its version, and a released version's guides can be corrected
after the fact without touching its source. Creating the documentation ref
before the tag lets the content check resolve the promoted manifest during
candidate validation. The download guard prevents premature publication.

**Motivation.** The documentation obligations date from 2026-09-28, when the
owner found the website unpublished since 2026-09-21 and the guides pinned to
an old version. The `docs-<version>` ref exists because the definition closes a
release branch after its final tag while the website publishes each version's
documentation from that version's own source; the branch is where a released
version's guides are corrected. It is never merged because it is not source
and never rebased because the website reads it. The candidate gate does not
apply because nothing executable changes; the website's build check does
because that is what the branch feeds.

**Rule, the throwaway copy.** Each merge of `release-X.Y.Z` into `main` is a
pull request from `4PR-NNN-release-X.Y.Z`, a branch created at the release
branch's tip for that pull request alone; nothing is committed to it and no
tag points into it.

**Intended effect.** The active release branch survives every merge into
`main`, the candidate gate's ancestry check holds because the merge commit's
second parent is the release branch's tip, and nothing that could be
deleted or mistaken for a release ref starts with `release-`.

**Motivation.** Owner decision of 2026-10-18. Since 2026-10-15 the repository
deletes a pull request's head branch on merge, and the release branch is the
one ref that must survive its merges, since it carries the cycle from the cut
to the final tag. The name reads in the order it means: a throwaway, for one
pull request, made off that release branch; the order matters so that no
branch of the kind begins with the `release-` prefix the definition reserves.
The first copy of the 0.3.0 cycle was spelled `release-0.3.0-4PR-1` before
the order was fixed. The copy is an integration ref, never a release ref,
which is why nothing is committed to it and why the candidate workflow looks
only at `release-X.Y.Z` when it checks a tag.

Rule 9 is from 2026-11-06. Until then the Docker-backed proofs ran only
at the final acceptance, against the downloaded final candidate, so every
candidate before it was published with integration tests nobody had run,
and a candidate is what testers download. The owner's rule is that a
candidate is not produced without them, and since the hosted runner may
not run Docker, the proof of a run elsewhere must be something the
workflow can find and check. The record goes where the acceptance record
already goes, on `main`, read by the gate at tag time, and names the
source revision it tested; a record in the tagged revision itself would
force a commit after the tested one, and the final tag must point at the
accepted candidate's own commit. Change the source after the run, and the
record names the wrong revision and the workflow says so. The workflow's own run of the
Docker-free tests stays, since a run on the hosted runner is the stronger
evidence of the two.

Rule 10 is from the same day. The acceptance record already required
smoke evidence from the downloaded candidate, and the 0.3.0 record lists
eight end-to-end tests in prose. What was missing was the obligation in
a form a reader of the release notes sees and a machine can check: which
end-to-end tests ran on the bytes being released, and when it was not
all of them, the reason for the choice. The owner asked for a forcing
function, because a convention that only a reviewer remembers is skipped
the first time nobody remembers. Hence one test-run record per release,
with the candidate's checksum on every end-to-end entry, a notes section
rendered from it so the two cannot drift, and a check at the final tag.
The subset argument is required rather than the full suite, since the
full suite takes hours and some of it, the IDE smoke under an agent for
instance, proves things a given release did not touch; the argument is
what makes that judgement visible instead of silent.

## Base Images

**Rule.** The `component-catalog` workstream owns base recipes, dependencies,
builds and native checks on every supported platform. It publishes each new
base under an immutable name with the product owner's approval. It reviews
digest pins as catalog changes and preserves old locks. It sends verified
digests and evidence to the release driver, who tests the downloaded
candidate and owns release acceptance.

**Intended effect.** The same workstream can update a base and verify the
components that use it. A CLI release can reuse a validated base.

**Motivation.** During 0.4.0 preparation, the catalog team checked the
installed tools but had to hand the refresh to maintenance. Keeping that
work together removes the handoff. The release driver still checks the
artifacts that users download.

## Blog Entries

**Rule.** On request, write a dated entry under `engineering-docs/blog/` with
the blog front matter, attribute quotations, link evidence by mainline SHA, and
index it.

**Intended effect.** The human's request supplies the topic and occasion, and
the website picks the entry up without further ceremony.

**Motivation.** The website reads the date from the filename and the draft flag
from the front matter, so those two facts are the only website-specific
requirements. Mainline SHAs keep evidence links stable when branches are
deleted. There is no proposal, schedule, or approval procedure because the blog
is the owner's voice, released by the owner.

## Validation Commands

**Native base checks.** Use the manual base workflow or request it with
`[check-bases]` on a catalog branch push. Inspect both platform reports.
This checks both native images without a registry push. A developer
with one architecture can verify the other before asking for publication.

The 0.3.0 CI order adds advisory changed-line coverage to the existing serial
unit suite. Use the PR's actual target when comparing; low coverage informs
review without blocking it. Test and reporting failures still block their
checks. Parallel execution is deliberately deferred beyond 0.3.0.

**Rule.** Every command runs from `devcapsule-src` in its `.venv`; the kinds
are the definition's; each has a command runnable as written; the gate is
`nox -s build`. An integration test runs a subsystem with the real things
it uses, the executable, a subprocess, git, the Docker daemon, and fakes
what it is not testing; it runs on demand, and a test that needs the
daemon says so with a marker; the type check and the documentation
contract are checks of the gate, not tests. An end-to-end test drives the
product as a user does, fakes nothing, and reads the result from outside;
it runs on demand, at least one runs for every release, smoke-run logs land
under `devcapsule-src/dist/e2e-evidence/`, and recorded scenarios land under
`devcapsule-src/tests/e2e/evidence/<scenario-id>/scenario-video.webm` outside
`dist/`.

**Intended effect.** Any agent on any machine can build and test the project
without guessing, and "the tool is missing" is a finding only after following
the section.

**Motivation.** The definition makes this section required because it is what
lets a contributor act without asking. The `.venv` is the only place the tools
live so that a check never depends on what else is installed. The `/tmp`
remark exists because a capsule's `/tmp` is a 2 GB tmpfs that the gate's
scratch overflows, which cost a resumed session a failed gate before the cause
was found.

The integration sentences are from 2026-11-06. Until then the guide said an
integration test crosses a packaging or process boundary without Docker,
and counted the type check and the documentation contract among them.
The owner found the ordinary meaning better: a subsystem tested together
with the real services it uses, some of them faked when they are not what
is being tested. Docker had got into the definition because the hosted
runner has no daemon the project trusts, which is a fact about where the
gate runs, not about what an integration test is. A test of the image
build against the real daemon with a Dockerfile the test wrote, or of a
container start from an image named by digest, is an integration test;
building a real base is not, because it is slow, reaches the network and
does not give the same answer twice. The marker exists so the candidate
workflow can leave the daemon tests out without anyone editing a list.

The end-to-end sentence is from the same day. The local guide had defined
these tests by their need, real Docker, which is true here and says
nothing about what makes a test end-to-end anywhere: that the product is
driven through the door a user uses, with nothing faked, and that the
test looks at what happened from outside rather than asking the product.
The guide now states that, with the practices the repository already had,
the shipped bytes, the fresh workspace, the evidence directory, and two
it did not have in words: an explicit deadline is the only kind of wait,
and a second run that passes is a finding, never a pass.

## Unit Tests

**Rule.** A unit test file is named after its module and mirrors the
package tree; a test is a precondition it establishes, one call to a public
operation, and a postcondition the unit promises; every test says in a
docstring what contract it tests; existing files are marked legacy and are
retired whole, never edited piecemeal, the moment one is touched or a
mirror file of the same name gains, loses or changes a test; the
gate checks what a machine can check and the reviewer checks the rest. A
unit test's result depends
on nothing the test did not build: not the clock, not another process,
not a service, local or remote, not the host it runs on. A unit that needs
the time is handed the time. A test starts another program only when
running that program is the unit's job, and then with inputs the test
chose. What the test can work out in its own process, a digest of a file
it just wrote for instance, it works out there. A test that needs a
program for what the program does is an integration test and runs on
demand. Only the mirror test of `cli.py` runs the command line inside the
test process; every other test either tests the module that does a
command's work or starts the program as an integration test. A unit test
uses no network: it talks to no machine but its own and asks no name
server.

**Intended effect.** A reader sees which unit a test tests from its path
and what it tests from its first line. A test fails only when the unit
breaks its contract, never because a release moved, a lock was regenerated,
or the capsule that runs it has already accepted a vendor's terms. The
same test gives the same answer on a laptop, on the hosted runner and
inside a capsule, at noon and at midnight, with Docker and without. When
it fails, the unit broke its promise, and the reader knows which unit.

**Motivation.** On 2026-11-03 the gate failed eighteen tests in the owner's
own capsule. None was a bug. Thirteen read the owner's accepted trust
record through the launcher's mounted settings, because the isolation
fixture moved the home and the product's fallback did not know. Four
asserted the repository's own lock, byte for byte, down to the release
candidate that built the base. One scanned every file under `tests/` and
found a forbidden word inside a sample project's virtualenv. These tests
had been written by three different models under pair review, and the
reviewer had named one of them "the right test". A test that copies the
value it finds is a change detector, not a contract: both a bug and an
intentional change fail it, and the fix is always to update the string.
The triple forces the precondition into the open, which is exactly what
the thirteen had left to chance. The mirror makes the unit obvious before
the first line is read. The legacy marker turns 1525 existing tests into a
debt that is paid whole at the moment someone touches the file or adds unit
tests for its module, rather than leaving two test files for one unit or a
rewrite nobody will order. Function-at-a-time shrinkage produced thirty-eight
mirror files while retiring only two legacy files, splitting one module's
tests across two places; requiring whole-file retirement finishes each module
once touched. The gate pairs a legacy file with its mirror by file name
alone, because a legacy file does not declare which module it tests; a
mirror of another module that happens to share the name retires the legacy
file too, and a legacy file named after no module is retired when a change
touches it. The gate carries the mechanical part because a
rule an agent must read is a rule an agent can skim.

The isolation sentences were added on 2026-11-06, when the owner and the
agent compared notes before repairing those tests. The oldest example
is from 2026-09-22: a test of the coordination claim failed on the hosted
runner and passed on the rerun, at the same revision. It called the claim
operation twice and expected the second call to change nothing. That is
true when both calls fall within the same second and false when they
straddle one, and a git subprocess runs between them. The operation
already took the time as a parameter; the test had not used it. The owner
declined a quick fix and kept the test as a sample of how not to test.
The thirteen of 2026-11-03 are the same mistake with a different hidden
input, the trust record of the capsule that ran them. Hence the general
form: anything that can change the answer is an input, and a unit test
either sets it or the unit never reads it. The line on other programs
is drawn by two questions, does the test control every input of that
program, and is running it what the unit is for. A digest of a file the
test wrote passes the first and fails the second, so it is computed in
process. Git on a scratch repository can pass both, and even then its
commit dates come from the clock unless the test sets them. A Docker
build passes neither.

The allowance in rule 5 was added on 2026-11-12. Rule 5 made every change
to a function's signature cost the whole legacy file of each test that
called it: in PR #26 one removed keyword retired a file of 22 tests, and
making the listing take the host's environment as an argument would have
retired five files for nineteen one-line calls. The owner's ruling: a call
in a legacy test may follow the signature, by keyword arguments added or
removed, and by nothing else. The test stays legacy and asserts what it
asserted; when the new argument is the host itself, the call now says so.
The gate holds the form of the change, by comparing the two versions of
the test as syntax: positional arguments, the values of the keywords that
stay, every other statement, the decorators and the test's own parameters
must be the same, and a change of layout alone is still refused. That the
signature did change is left to the reviewer. Beside it the owner allowed,
for two functions that five legacy files call, an argument that is optional
until those files are retired; see *Host Inputs*.

The rules on the command line and on the network were added on 2026-11-12,
from one test. `test_offered_agent_still_needs_consent_and_can_be_omitted`
calls `cli.main` four times and expects the second call to stop for consent
to a vendor's channel. In the owner's capsule the consent was already given,
through the mounted settings, so the command went on as it does in
production and downloaded 1.5 GB of vendor software, in every run of the
unit suite. A run with the network refused took 78 seconds where the
ordinary one took thirteen and a half minutes, and that test was the only
one in the suite that tried to connect. The owner's ruling: unless a test is
in `test_cli.py`, it has no business invoking the command line. `cli.main`
is the top of the product; it loads the developer's settings before it
dispatches, and everything the product can do is reachable from it, so a
test that calls it is held offline only by where its author expected the
flow to stop. 32 of the 102 legacy files and 8 files under the mirror did so on that
day. The legacy files meet the rule when they are retired; the 8 are listed
as a debt that the gate lets shrink and never grow. The check follows a
test's imports through the helpers under `tests`, because a helper that
calls `cli.main` is how a test would otherwise keep doing it with a clean
import list. The network rule is held at run time, by the interpreter's
audit hook, since no reading of a test's source can tell what the code it
calls will open. Loopback stays open because a test may serve itself. Both
checks are what a compiler would have refused in a language that tracks
effects; in Python the gate has to.

## Host Inputs

**Rule.** Only the top layer of a program reads the host: the environment,
the user, the clock, the network, other programs, the paths the code knows
by name. It hands what it read to the modules below as ordinary values, and
they require them. A class binds the values that are used again and again,
and its constructor only stores them. A module decides and returns what
should happen; the top layer makes it happen. A unit test therefore builds
values, calls the unit and looks at the answer, and patches nothing. The
top layer stays a few plain statements, and an integration test runs it as
the real program. The pull request says what the hosted gate stopped
catching, and the reviewer checks all of this.

**Intended effect.** An inner module does not know that a value came from
an environment variable, so no test needs to set that variable or to
replace `os.getenv` to reach it. A test reads as a table of inputs and
outputs. It cannot leak into the next test, because it changed nothing
that the next test shares. It survives a refactoring of how the unit reads
its inputs, because the unit no longer reads them. The part of the code
that can only be tested with the real host is small enough to read in one
screen and is tested as a program.

**Motivation.** PR #18 retired four legacy test files and, to keep its new
tests from patching the package, gave eight production signatures twenty
keyword parameters that no production caller passed. Every test passed the
parameter, so no test ran the default, which is the branch a release ships.
The first version of PR #26 removed the parameters and patched each host
input where the code read it, with `monkeypatch`, twenty-six times. The
owner rejected both on 2026-11-11: a patch changes a global for the length
of a test and ties the test to how the unit reads its input, and a
parameter with a host-reading default hides the same global behind a
signature. The direction was the one Haskell forces and Spring came to
late: a dependency is a value passed at construction, and only a very top
layer, written declaratively, maps the host to those values. When the
agent proposed to forbid classes made only to have a constructor, the
owner corrected it: Python has no functors, and a class is how values that
are used again and again get bound. The rewrite of PR #26 is the worked
example. `CapsuleUser`, `ConsoleInstallation`, `Session` and
`DecisionTools` bind the values; `entrypoint.run` reads `os.geteuid()` and
`os.environ` once and performs what the session answers; the list of owner
changes that a test used to record from a patched `os.chown` is now the
return value of `CapsuleUser.owner_changes`. The touched test files went
from twenty-six `monkeypatch` uses to none. The cost is stated because it
is real: of the twenty-six faults planted in the first version, the hosted
unit gate caught twenty-five with patches and catches twenty-one without;
integration tests that the hosted gate does not run catch two more, and
three are caught by nothing. That is why rule 7 asks for the statement and
why the entry layer must stay small. A value that is costly to read, the
installed version for instance, is passed as a function so that the top
layer does not pay for it on every start.

One exception stands by the owner's ruling of 2026-11-12. `assess_checkout`
and `Configuration` take what the host says, its environment and its
directories, as arguments that may be left out, and then ask this machine
themselves. Five legacy test files call them nineteen times and rely on
that. The launch passes the arguments. The defaults go when those files are
retired, or sooner by the allowance of *Unit Tests* rule 5.

## Reasoning And Code Navigation

**Rule.** Start from the contract, state the uncertainty, navigate from the
entry point, search by pattern only as a last resort and say why, and never
treat a match as proof.

**Intended effect.** An agent reads the code that answers the question rather
than the code that matches a word.

**Motivation.** Pattern searches are cheap and feel productive, and they are
the most common way an agent convinces itself that a contract holds when it
has only found a name. Reasoning from the contract first makes the code read
targeted, which is both cheaper and more reliable.

## Publication Refs

**Rule.** `component-status` and `badges` are generated branches their actions
advance by fast-forward; never a workstream, never merged, never force-pushed;
nothing generated is committed to `main`.

**Intended effect.** The compatibility feed, the status page and the coverage
badge publish without a human and without touching `main`, so every
first-parent commit on `main` is a pull-request merge.

**Motivation.** A generated branch that anyone could select as a workstream
would eventually receive authored commits; keeping it out of the workflow's
vocabulary keeps the action the only writer. The badge moved off `main` on
2026-10-15 by owner direction: its direct pushes were the one thing that
prevented a repository rule requiring pull requests on `main`, and they
interleaved single-parent commits with the merge record.

## Host Capabilities

**Rule.** The `[host.*]` tables declare what the checkout needs with
justifications; the coordination baseline records the hosting facts.

**Intended effect.** Every host access this project takes is declared and
justified in one place.

**Motivation.** The product's own containment model asks adopters to declare
host access; the project holds itself to the same rule.

### Dogfooding CLI Selection

**Rule.** The configuration recommends `devcapsule0`; the shipped runtime is
`devcapsule0` and the development installation is `devcapsule`; use each
deliberately; never fall back silently.

**Intended effect.** A test against released behavior and a test against
current work are never confused.

**Motivation.** Owner direction of 2026-09-24. A development capsule that runs
inside DevCapsule has two launchers available, and a silent fallback from one
to the other is how a passing check stops meaning anything.

### Keep The Development Checkout Launchable

**Rule.** Commands are the only writers of configuration; validate with the
running `devcapsule0` before and after any change; an inspection is not a
validation; self-hosting is a managed exception with an identifiable baseline
and an independent recovery path; 0.3 distinguishes mandatory from optional
needs.

**Intended effect.** The shared checkout can always be launched by a known
launcher, and a contribution from a newer launcher degrades gracefully rather
than breaking older ones.

**Motivation.** On 2026-10-04 a component commit changed the shared need and
lock and made the checkout depend on a launcher that had not shipped; the
owner recovered by hand with an incidental build. The 2026-10-05 correction,
"be liberal in what we accept and conservative in what we produce", reframed
compatibility as a contract between contributors with different launchers
rather than a frozen vocabulary. Command-only writes exist because a hand edit
can produce a document no command would have written and no reader can
explain. The validation steps exist because the running instance is the only
launcher known to work. The inspection remark exists because `config list` was
mistaken for a validator. Rule 9 is R-CONFIG-001, now implemented on `main`.

### Local Launch Networking

**Rule.** Host networking for local development and release-validation
launches, as standing authorization; declared network modes in tests stay;
record any fallback.

**Intended effect.** Local launches reach host-bound development services
without a permission dialogue every time.

**Motivation.** Owner direction of 2026-09-24. The authorization is standing
because asking for it on every launch is ceremony without information; it is
local because the product's defaults for other projects are a separate
decision.

## GitHub Integration: The CLI When The Human Provides It

**Rule.** If the human has put GitHub's CLI at
`/opt/xtras/miniconda3/envs/gh/bin/gh`, the agent activates it through
conda's bootstrap script in each shell call, checks once per session that it
is logged in, and then opens, updates and consults pull requests and posts
reviews as comments; a failed login check stops the agent and asks the human
to log in. If the CLI is absent, the human does GitHub, and the agent hands
over the compare link from which one click opens the pull request. Merging
stays the human's either way. Push every branch, mail item, and coordination
update only to `mycodespace-ai/devcapsule`, never to the retired
`ccozianu/devcapsule` repository, and pass `--remote upstream` to
`devcapsule workflow` commands when `origin` points elsewhere. No pull request
is opened or updated before the unit session has run on the branch as pushed
and the agent has good reason to expect the gate to pass; a change that touches
only records is not excused from it.

**Intended effect.** Pull-request work happens from the capsule when the
tool is there, without the agent probing for credentials, and degrades to
a one-click handoff when it is not. An expired token is reported, never
worked around.

The details have reasons. Activation is repeated in every shell call because
shell state does not persist between an agent's calls, and the owner forbids
the usual `conda init` edit of the shell profile. Detection is a file test
because the earlier rule was made to stop agents probing for tools. Reviews
are comments because GitHub refuses the approval of a pull request opened
under the same account, which every pull request here is. The compare link
is the one-click path GitHub offers to open a pull request between two
branches.

**Motivation.** Owner direction of 2026-10-21, replacing the direction of
2026-09-21 made when no `gh` installation existed and probing for one wasted
sessions. Since 2026-10-08 the owner had been installing `gh` in the
checkout's extra tools and directing agents in chat, session after session,
to use it; the rule makes that standing. It names the exact path so that
detection is a file test, not a search. It is a local arrangement, a hack of
this project's own, until the GitHub CLI is a proper DevCapsule component.

<a id="review-partners-in-this-checkout"></a>

The sentence about running the unit session first is from 2026-11-06.
That day the agent opened three pull requests on records and a submodule
pointer without running the suite, on the reasoning that prose cannot
break a test. The reasoning is usually right and sometimes wrong: a
pytest marker, a workflow selection or a file the suite reads as a
fixture, the release notes among them, live beside the prose. The pull
request that carries this sentence proved it the same hour: it added a
pytest marker, and a unit test that holds the isolation fixture's marker
list to the registered set failed on the hosted gate, for something a
three-minute local run would have caught before the queue and the human
saw it. The
rule asks for reasonable confidence, not certainty: the unit session,
and the gate's other steps when the change touches what they check.

The push-destination rule is from 2026-11-25, after the repository moved from
`ccozianu/devcapsule` to `mycodespace-ai/devcapsule` and an existing checkout
still had `origin` pointing at the retired personal repository while `upstream`
pointed at the organization repository. Because `devcapsule workflow` commands
default to `origin`, mail and claim commits went to the retired repository's
`coordination` branch instead of the canonical one. Naming
`mycodespace-ai/devcapsule` as the sole destination keeps branches, mail,
claims, and published state together even when local remote names differ.

## Pair Review Loop In This Checkout

**Rule.** Apply the Pair Review Loop, or Pair Review, in this checkout.
The engines are the three agent command lines signed in once in the
capsule; a pair is named by engine and model; the review partner gets a
worktree under `~/worktrees`, its own venv and its own gate scratch; it runs
detached with the brief as its prompt, in the recorded form for its engine;
the GitHub CLI rule applies to it; assessment comments carry one of two
labels; briefs are committed under the workstream's evidence; the developer
document holds the template, the recipes and the record.

**Intended effect.** A human can say "implement this with Pair Review,
with that engine as the review partner" and any of the three agents
can run it from the files alone, with the same artifacts as the loops that
came before.

**Motivation.** Owner direction of 2026-10-22, after the agent was asked to
extract the mechanism from the sessions of 2026-10-09 to 2026-10-12. No API
key is used because the capsule's agents are signed in once by the human and
read the repository as their context; the process record of 2026-10-12 lists
the trade-offs against API clients. The worktree exists because the reviewer
must not disturb the implementor's checkout, and the separate scratch because
two gates in one scratch corrupt each other. The Codex form is the one every
loop so far ran; the Claude form was smoke-tested on 2026-10-22; the
Antigravity form is read from its help and is recorded as unproven so that
the first pair to run it knows to verify and record it. The briefs are
committed from now on because the earlier ones lived in a session scratchpad
and died with the capsule, which is why the template had to be rebuilt from
transcripts.

## Commit Authorship

**Rule.** The human's author identity with a `Co-authored-by` trailer per
contributing agent, naming the actual model; verify before pushing; no
rewriting of merged history.

**Intended effect.** Authorship reflects who directed the work and which agent
contributed, and attribution is honest about the model.

**Motivation.** Owner direction of 2026-09-22. Pushing credentials and the
person who clicks merge are not authorship. The model name is read from the
active session because configured defaults and prior sessions have produced
wrong attributions.

## Workflow Definition Changes

**Rule.** Every change to the definition or the local file is written in the
controlled style, in the topic it belongs to, with its reason in the humane
companion in the same commit, a *Changes* entry for every change of meaning,
the parsed headings kept, and the packaged copy regenerated at the release.

**Intended effect.** The rule files stay short and uniform for agents, the
reasons stay complete for humans, and the two never drift apart.

**Motivation.** Owner direction of 2026-10-09, taken the day the
controlled-language edition merged to `main`. The same-commit rule is the
hand-operated form of the dependency that topic 12.12 of `WORKFLOW.md`
describes; when the web console's view registry tracks a paragraph's
dependency on its rule and marks it stale, the rule relaxes to keeping that
dependency fresh. The edition cut the agent's
required session-start reading by about a quarter and the share of sentences
over twenty words from a third to a tenth, while a fidelity quiz answered from
the new text alone came back complete. Those gains last only if every later
change keeps the split; a single reason written into the rule file is the
first step back to the mixed prose the edition replaced. The same-commit rule
exists because a companion paragraph added later is a paragraph never added.
Regeneration at the release matches the definition's own rule that the version
is the release: adopters receive the edition that shipped. The owner took this
decision in project-management, low ceremony, although the subject is
`workflow-improvements`' business, because the rule had to exist before the
next definition change rather than after it.

## Integration Method And Exceptions

**Rule.** Merge commits since 2026-10-03, enforced by the hosting platform
since 2026-10-15 together with head-branch deletion on merge; the recorded exceptions:
release-fix propagation by judgment, the root definition as source, two
adoption exceptions, and pre-`ws-` branch names.

**Intended effect.** Every departure from the generic rules is visible, dated,
reasoned, and has an end condition.

**Motivation.** The synchronization of `release-0.3.0` with `main` during
the cycle, on 2026-10-22 twice, each on the owner's word, exists because the cycle produced workflow rules on `main`,
the GitHub CLI rule and the Pair Review Loop, that the release checkout
must follow too, and `main` had received nothing else outside the
candidate process; the merge kept the release version where `main` carries
the next development version. The release-fix exception exists because the generic rule's
blanket merge-only policy would hold unrelated work back or leave `main`
without a fix; the owner ruled on 2026-09-22 that engineering judgment chooses
merge, cherry-pick, or evidence that `main` lacks the bug, with the disposition
recorded on the bug. The adoption exceptions record history rather than
rewriting it. The branch-name exception records a migration the owner deferred
past 0.2.14 so that candidates were not held for a rename. The platform
enforcement and head-branch deletion came on 2026-10-15, when the owner
settled that a merged branch's record is its merge commit: the second parent
is the merged head and the message names the branch, so the branch itself is
deleted without loss and the branch listing stops growing.
