def letter_grade(score):
    """Return the letter grade for a score from 0 to 100.

    - 90 and up returns "A"
    - 80 up to, but not including, 90 returns "B"
    - Below 80 returns "C"

    Raises ValueError if score is below 0 or above 100.
    """
    if score < 0 or score > 100:
        raise ValueError("Score must be between 0 and 100.")

    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    else:
        return "C"
