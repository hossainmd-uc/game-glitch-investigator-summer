# 💭 Reflection: Game Glitch Investigator

Answer each question in 3 to 5 sentences. Be specific and honest about what actually happened while you worked. This is about your process, not trying to sound perfect.

## 1. What was broken when you started?

When I first ran the game with `python -m streamlit run app.py`, it looked complete — a title, a difficulty selector, a guess box, and Submit / New Game buttons — but it was effectively unplayable. The hints pointed the wrong way, the difficulty settings made no sense, and once a game ended I couldn't actually start a fresh one. Reading through `app.py`, I found that the bugs were a mix of inverted logic, missing state resets, and missing input validation.

Concrete bugs I confirmed in the code:

1. **Hints are inverted.** In `check_guess` (`app.py:37-40`), a guess that is *too high* returns the message "📈 Go HIGHER!" and a guess that is *too low* returns "📉 Go LOWER!". The two messages are swapped, so the game actively steers you the wrong way.
2. **Easy and Normal attempt limits are inverted.** `attempt_limit_map` (`app.py:80-84`) gives Easy only 6 attempts but Normal 8. Easy should be the more forgiving mode, so it should have *more* attempts than Normal, not fewer.
3. **Normal and Hard ranges are inverted.** `get_range_for_difficulty` (`app.py:7-10`) returns 1–100 for Normal but only 1–50 for Hard. Hard has the smaller (easier) range, so the difficulty labels are backwards.
4. **"New Game" doesn't clear the Game Over message.** The New Game handler (`app.py:134-138`) resets `attempts` and `secret` but never resets `st.session_state.status`. Because the status stays `"lost"`/`"won"`, the block at `app.py:140-145` still shows the end-game message and calls `st.stop()`, so the new game never actually starts. (It also forgets to reset `score` and `history`.)
5. **Negative / out-of-range numbers are accepted.** `parse_guess` (`app.py:14-29`) only checks that the input is an integer. There is no bounds check against the difficulty's `low`/`high`, so a guess like `-5` is treated as valid.

Two extra glitches I noticed while reading the code, which explain the README's "you can't win" and "the secret has commitment issues" warnings: on even-numbered attempts the secret is cast to a string (`app.py:158-163`), forcing `check_guess` into a `TypeError` fallback that string-compares the values and makes winning on those turns nearly impossible; and the info banner is hardcoded to "between 1 and 100" (`app.py:109-112`) regardless of the selected difficulty.

**Bug Reproduction Log**

| Input | Expected Behavior | Actual Behavior | Console Output / Error |
|-------|-------------------|-----------------|------------------------|
| Guess of 60 (secret = 50) | Hint says "Go LOWER" | Hint shows "📈 Go HIGHER!" | none |
| Select **Easy** difficulty | More attempts than Normal | Only 6 attempts (Normal gets 8) | none |
| Select **Hard** difficulty | Range larger/harder than Normal | Range is 1–50 (smaller than Normal's 1–100) | none |
| Click **New Game** after losing | Board resets and "Game over" message clears | "Game over. Start a new game..." persists; `st.stop()` blocks play | none |
| Guess of -5 | Rejected as out of range | Accepted as a valid guess | none |
| `pytest tests/` (logic not yet refactored) | All 3 tests pass | All 3 tests fail | `NotImplementedError: Refactor this function from app.py into logic_utils.py` |

---

## 2. How did you use AI as a teammate?

- Which AI tools did you use on this project (for example: ChatGPT, Gemini, Copilot)?

I used Claude (Claude Code) as my primary AI assistant throughout this project to help identify bugs, fix logic, refactor code, and write tests.

**Correct AI suggestion:**

When asked to fix the inverted hint messages in `check_guess`, the AI correctly identified that the messages `"📈 Go HIGHER!"` and `"📉 Go LOWER!"` were assigned to the wrong branches in `logic_utils.py`. It suggested swapping them so that a guess greater than the secret returns `"📉 Go LOWER!"` and a guess lower than the secret returns `"📈 Go HIGHER!"`. I verified this by reading the fixed `check_guess` logic, then running `pytest`, where `test_too_high_message_says_lower` and `test_too_low_message_says_higher` both passed — confirming the messages now steer the player in the correct direction.

**Incorrect / misleading AI suggestion:**

When fixing the bug where negative or out-of-range numbers were accepted, the AI initially suggested adding `low` and `high` parameters directly to the `parse_guess` function in `logic_utils.py`. This was misleading — `parse_guess` is a general-purpose input parser whose only job is to check whether the input *is* a number; it does not and should not know about game-specific range constraints. Adding those parameters would have changed the function's signature unnecessarily and forced the caller to always pass extra arguments. When I pointed this out, the AI corrected itself and instead placed the bounds check at the call site in `app.py`'s submit handler, where `low` and `high` were already available — leaving `parse_guess` unchanged. I verified this was the right call by checking that the existing tests for `parse_guess` (which pass no range arguments) continued to pass without modification.

---

## 3. Debugging and testing your fixes

I decided a bug was really fixed when two things were both true: the code change matched the expected logic when I read it, and `pytest` confirmed the behavior automatically. Reading the code alone wasn't enough — the original code looked reasonable at a glance, which is exactly how the bugs survived in the first place.

The most revealing test run was the first time I ran `pytest` after the refactor into `logic_utils.py`. The output showed all three tests failing with `AssertionError: assert ('Too High', '📉 Go LOWER!') == 'Too High'`. That one line told me the tests were written against a different contract than what the app actually used — `check_guess` had always returned a tuple `(outcome, message)`, but the tests expected only the outcome string. That discrepancy would have gone unnoticed without running the tests, because the app worked fine and the tests simply couldn't import the function before the refactor.

The AI helped design the new targeted tests for the bug fixes — specifically `test_too_high_message_says_lower` and `test_too_low_message_says_higher`, which check `result[1]` for the correct direction word, and the full set of `get_range_for_difficulty` tests that pin the exact expected values for Easy, Normal, and Hard. What was useful was that the AI explained *why* each test targeted a specific bug — not just what to assert, but what the bug would have caused the old code to return, making it easier to understand what the test was actually proving.

---

## 4. What did you learn about Streamlit and state?

Streamlit reruns the entire script from top to bottom every time a user interacts with something — clicks a button, types in a box, changes a dropdown. That means any regular Python variable gets reset to its initial value on every interaction. `st.session_state` is the solution: it is a dictionary that Streamlit keeps alive across those reruns, so values you store in it persist between interactions.

The New Game bug was a concrete example of why this matters. The handler reset `attempts` and `secret` in session state, but it never reset `status`. So when Streamlit ran the script again after the button click, the block that checks `st.session_state.status` still saw `"lost"`, displayed the Game Over message, and called `st.stop()` — which halted the rest of the script before the game could start. The fix was simply adding `st.session_state.status = "playing"` to the New Game handler. One missing line in state was enough to make the entire reset appear broken, even though every other variable was correctly updated.

---

## 5. Looking ahead: your developer habits

One habit I want to reuse is placing `# FIXME` comments directly at the broken line *before* making any changes. It forced me to read and understand the bug precisely — what the code was doing, what it should have been doing, and why the two differed — before touching anything. That separation between "understand the bug" and "fix the bug" made each change deliberate rather than trial-and-error.

One thing I would do differently is to question AI suggestions about function signatures earlier. In this project the AI initially proposed adding `low` and `high` parameters to `parse_guess`, which would have changed its contract unnecessarily. The right fix turned out to be two lines at the call site in `app.py`. In future projects I want to ask "does this change belong here, or does it belong at the caller?" before accepting a suggestion that modifies a function's interface.

This project changed how I think about AI-generated code by showing me that the AI can produce code that looks completely correct and still contain multiple logic bugs that only surface when you test it against real inputs. The original game ran without errors and had a clean structure — the bugs were in the *reasoning*, not the syntax — which means reading or running code once is not enough to trust it.

