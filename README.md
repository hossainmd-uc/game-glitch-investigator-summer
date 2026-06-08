# 🎮 Game Glitch Investigator: The Impossible Guesser

## 🚨 The Situation

You asked an AI to build a simple "Number Guessing Game" using Streamlit.
It wrote the code, ran away, and now the game is unplayable. 

- You can't win.
- The hints lie to you.
- The secret number seems to have commitment issues.

## 🛠️ Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the broken app: `python -m streamlit run app.py`

## 🕵️‍♂️ Your Mission

1. **Play the game.** Open the "Developer Debug Info" tab in the app to see the secret number. Try to win.
2. **Find the State Bug.** Why does the secret number change every time you click "Submit"? Ask ChatGPT: *"How do I keep a variable from resetting in Streamlit when I click a button?"*
3. **Fix the Logic.** The hints ("Higher/Lower") are wrong. Fix them.
4. **Refactor & Test.** - Move the logic into `logic_utils.py`.
   - Run `pytest` in your terminal.
   - Keep fixing until all tests pass!

## 📝 Document Your Experience

**Purpose:** The game generates a secret number within a range determined by the chosen difficulty (Easy: 1–20, Normal: 1–50, Hard: 1–100). The player has a limited number of attempts to guess it, receiving a "Too High" or "Too Low" hint after each wrong guess, with a score that updates based on attempt number and outcome.

**Bugs found:**
- Hint messages were inverted — "Too High" told the player to go higher and "Too Low" told them to go lower, steering them the wrong direction every time.
- Normal and Hard difficulty ranges were swapped — Hard had the smaller (easier) range of 1–50 while Normal had 1–100.
- Easy and Normal attempt limits were swapped — Easy allowed only 6 attempts while Normal allowed 8, making Easy the harder mode.
- Clicking "New Game" after a game ended did not clear the Game Over message because `st.session_state.status` was never reset to `"playing"`, causing `st.stop()` to block the new game.
- On every even-numbered attempt, the secret number was cast to a string before comparison, causing `check_guess` to fall back to string comparison and making it nearly impossible to win on those turns.
- The guess input accepted negative numbers and values outside the difficulty range with no validation error.
- The info banner was hardcoded to "between 1 and 100" regardless of the selected difficulty.

**Fixes applied:**
- Swapped the hint messages in `check_guess` so "Too High" now shows "📉 Go LOWER!" and "Too Low" shows "📈 Go HIGHER!".
- Corrected `get_range_for_difficulty` so Normal returns 1–50 and Hard returns 1–100.
- Corrected `attempt_limit_map` so Easy grants 8 attempts and Normal grants 6.
- Added `st.session_state.status = "playing"` (plus resets for `score` and `history`) to the New Game handler.
- Removed the even-attempt string cast; the secret is now always compared as an integer.
- Added an out-of-range check at the submit call site that rejects guesses outside `[low, high]`.
- Replaced the hardcoded range text in the info banner with `{low}` and `{high}` interpolation.
- Refactored all four logic functions (`get_range_for_difficulty`, `parse_guess`, `check_guess`, `update_score`) from `app.py` into `logic_utils.py` and imported them.

## 📸 Demo Walkthrough

A sample game on Normal difficulty (range 1–50, 6 attempts). Assume the secret number is 33.

1. The player opens the app, selects **Normal** from the difficulty dropdown, and sees the info banner: "Guess a number between 1 and 50. Attempts left: 6."
2. The player types **25** and clicks **Submit Guess**. The hint reads "📈 Go HIGHER!" — correct, because 25 is below 33. Attempts left drops to 5.
3. The player types **40** and clicks **Submit Guess**. The hint reads "📉 Go LOWER!" — correct, because 40 is above 33. Attempts left drops to 4.
4. The player types **33** and clicks **Submit Guess**. The app shows "🎉 Correct!" with balloons and the success message: "You won! The secret was 33. Final score: 60."
5. The player clicks **New Game**. The Game Over / win message disappears, a fresh secret is drawn within 1–50, and the attempt counter resets to 6 — the game is immediately playable again.

## 🧪 Test Results

```
$ pytest tests/ -v
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.0.3, pluggy-1.6.0
cachedir: .pytest_cache
rootdir: /home/nerdystorm/web-103-summer/game-glitch-investigator-summer
plugins: anyio-4.13.0
collecting ... collected 12 items

tests/test_game_logic.py::test_winning_guess PASSED                      [  8%]
tests/test_game_logic.py::test_guess_too_high PASSED                     [ 16%]
tests/test_game_logic.py::test_guess_too_low PASSED                      [ 25%]
tests/test_game_logic.py::test_too_high_message_says_lower PASSED        [ 33%]
tests/test_game_logic.py::test_too_low_message_says_higher PASSED        [ 41%]
tests/test_game_logic.py::test_normal_range_is_smaller_than_hard PASSED  [ 50%]
tests/test_game_logic.py::test_hard_range PASSED                         [ 58%]
tests/test_game_logic.py::test_normal_range PASSED                       [ 66%]
tests/test_game_logic.py::test_easy_range PASSED                         [ 75%]
tests/test_game_logic.py::test_parse_guess_rejects_letters PASSED        [ 83%]
tests/test_game_logic.py::test_parse_guess_accepts_valid_integer PASSED  [ 91%]
tests/test_game_logic.py::test_parse_guess_rejects_empty PASSED          [100%]

============================== 12 passed in 0.01s ==============================
```

## 🚀 Stretch Features

- [ ] [If you choose to complete Challenge 4, describe the Enhanced UI changes here — a screenshot is optional]
