from logic_utils import check_guess, get_range_for_difficulty, parse_guess

def test_winning_guess():
    # If the secret is 50 and guess is 50, it should be a win
    result = check_guess(50, 50)
    assert result[0] == "Win"

def test_guess_too_high():
    # If secret is 50 and guess is 60, hint should be "Too High"
    result = check_guess(60, 50)
    assert result[0] == "Too High"

def test_guess_too_low():
    # If secret is 50 and guess is 40, hint should be "Too Low"
    result = check_guess(40, 50)
    assert result[0] == "Too Low"


# --- Bug fix: inverted hint messages ---
# Bug: "Too High" said "Go HIGHER!" and "Too Low" said "Go LOWER!" — opposite
# of correct. The message (result[1]) must steer the player the right way.

def test_too_high_message_says_lower():
    # Guess is above the secret, so the player should be told to go LOWER
    outcome, message = check_guess(80, 50)
    assert outcome == "Too High"
    assert "LOWER" in message

def test_too_low_message_says_higher():
    # Guess is below the secret, so the player should be told to go HIGHER
    outcome, message = check_guess(20, 50)
    assert outcome == "Too Low"
    assert "HIGHER" in message


# --- Bug fix: Normal and Hard difficulty ranges were swapped ---
# Bug: Normal returned 1..100 and Hard returned 1..50, making Hard easier.
# Hard should have the wider (harder) range.

def test_normal_range_is_smaller_than_hard():
    _, normal_high = get_range_for_difficulty("Normal")
    _, hard_high = get_range_for_difficulty("Hard")
    assert normal_high < hard_high, (
        f"Normal range top ({normal_high}) should be smaller than Hard ({hard_high})"
    )

def test_hard_range():
    low, high = get_range_for_difficulty("Hard")
    assert low == 1 and high == 100

def test_normal_range():
    low, high = get_range_for_difficulty("Normal")
    assert low == 1 and high == 50

def test_easy_range():
    low, high = get_range_for_difficulty("Easy")
    assert low == 1 and high == 20


# --- Bug fix: negative and non-numeric input ---
# parse_guess should reject non-numbers; bounds checking happens at the call
# site in app.py. These tests confirm the parser's own responsibilities.

def test_parse_guess_rejects_letters():
    ok, value, err = parse_guess("abc")
    assert ok is False
    assert value is None

def test_parse_guess_accepts_valid_integer():
    ok, value, err = parse_guess("42")
    assert ok is True
    assert value == 42

def test_parse_guess_rejects_empty():
    ok, value, err = parse_guess("")
    assert ok is False
