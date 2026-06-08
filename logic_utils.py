def get_range_for_difficulty(difficulty: str):
    """Return (low, high) inclusive range for a given difficulty."""
    if difficulty == "Easy":
        return 1, 20
    # FIXME: Logic breaks here — Normal and Hard ranges are inverted.
    # Normal returned 1..100 but Hard returned 1..50, so the "harder" mode
    # actually had the smaller (easier) range. Hard should have the wider range.
    # ADDRESSED: swapped so Normal is 1..50 and Hard is 1..100.
    if difficulty == "Normal":
        return 1, 50
    if difficulty == "Hard":
        return 1, 100
    return 1, 50


def parse_guess(raw: str):
    """
    Parse user input into an int guess.

    Returns: (ok: bool, guess_int: int | None, error_message: str | None)
    """
    if raw is None:
        return False, None, "Enter a guess."

    if raw == "":
        return False, None, "Enter a guess."

    try:
        if "." in raw:
            value = int(float(raw))
        else:
            value = int(raw)
    except Exception:
        return False, None, "That is not a number."

    # FIXME: Logic breaks here — no bounds checking on the parsed value.
    # Any integer is accepted, including negatives and values outside the
    # difficulty's low/high range (e.g. -5), which can never match the secret.
    # ADDRESSED: range validation is done at the call site in the submit
    # handler (which has access to low/high) to avoid adding params here.
    return True, value, None


def check_guess(guess, secret):
    """
    Compare guess to secret and return (outcome, message).

    outcome examples: "Win", "Too High", "Too Low"
    """
    if guess == secret:
        return "Win", "🎉 Correct!"

    try:
        # FIXME: Logic breaks here — hint messages are inverted.
        # A guess greater than the secret ("Too High") tells the player to
        # "Go HIGHER!", and a guess that is too low tells them to "Go LOWER!".
        # The two messages are swapped and steer the player the wrong way.
        # ADDRESSED: a "Too High" guess now says "Go LOWER!" and a "Too Low"
        # guess says "Go HIGHER!".
        if guess > secret:
            return "Too High", "📉 Go LOWER!"
        else:
            return "Too Low", "📈 Go HIGHER!"
    except TypeError:
        g = str(guess)
        if g == secret:
            return "Win", "🎉 Correct!"
        if g > secret:
            return "Too High", "📉 Go LOWER!"
        return "Too Low", "📈 Go HIGHER!"


def update_score(current_score: int, outcome: str, attempt_number: int):
    """Update score based on outcome and attempt number."""
    if outcome == "Win":
        points = 100 - 10 * (attempt_number + 1)
        if points < 10:
            points = 10
        return current_score + points

    if outcome == "Too High":
        if attempt_number % 2 == 0:
            return current_score + 5
        return current_score - 5

    if outcome == "Too Low":
        return current_score - 5

    return current_score
