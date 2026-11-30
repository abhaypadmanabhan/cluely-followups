# cluely-followups

Turns a finished Cluely meeting session into a checklist of follow-ups: what each person promised, what was asked of someone, and what is still an open question. Python stdlib only, plus the open-source [`cluely` CLI](https://github.com/cluely/cluely-cli) for the live path.

## Status, read this first

| Part | State |
|---|---|
| `cluely` CLI 0.3.0 installed from `brew tap cluely/tap` | Done, `cluely --version` works |
| Signed in to a Cluely account | **Not done.** The sign-in page (Google, Apple, or email + password) needs a password only the account owner has |
| A real session transcript from the Cluely app or CLI | **Not done**, so nothing here is real Cluely output |
| `followups.py`, tests, synthetic meeting | Done and tested against a **synthetic** fixture |

The input shape (`id`, `title`, `summary`, `attendees[]`, `transcript[{relativeMs, role, text}]`) is copied from the CLI's public source (`cmd/sessions_get.go`). The `role` values the real API sends are unverified; the fixture assumes `user` and `other`, and the script treats roles as opaque labels.

## Try it

```sh
python3 -I -m unittest discover -s tests           # 8 tests
python3 -I followups.py fixtures/synthetic-session.json
python3 -I followups.py fixtures/synthetic-session.json --json
./make_audio.sh                                    # optional: audio/meeting.wav (46 s, two macOS voices)
```

The meeting in `meeting-script.txt` is made up (two people, "Example Co"). Play `audio/meeting.wav` into the Cluely app to produce a real session once signed in.

## With the real CLI, once signed in

```sh
brew tap cluely/tap && brew install cluely
cluely auth login                                   # opens a browser; the human step
cluely sessions list --since 24h
cluely sessions get <id> --json | python3 -I followups.py
cluely sessions watch --on end --exec ./watch-hook.sh   # writes out/<id>.md after each meeting
```

## Limits

- Matching is simple phrase rules ("I'll", "can you", weekday words), not a model. It will miss indirect promises.
- Nothing is sent anywhere. The tool only reads a session and prints text.
