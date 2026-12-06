"""
STEP RECORDING
Every cipher keeps a list of steps. The web page will draw one card per step.
"""


def make_step(title, explanation, visual, data, details=()):
    """
    Builds one step.

    In simple words:
        title       -> short heading of the card
        explanation -> what happened, in plain English
        visual      -> which animation to use: "letters", "bits", "grid" or "matrix"
        data        -> the values the animation needs
        details     -> the same step broken into small plain-English lines
    """
    return {"title": title, "explanation": explanation,
            "visual": visual, "data": data, "details": list(details)}
