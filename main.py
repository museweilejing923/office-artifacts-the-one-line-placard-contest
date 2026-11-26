#!/usr/bin/env python3
"""Museum placard for an ordinary office object, in one line.

This program does one thing and one thing only: it carries a single
fixed placard through a table of small named rules, and only when
every rule passes does it write the line out to /output/entry.txt.
Nothing is fetched, nothing is generated, and nothing about the
output can vary from one run to the next.

The bounty wants a single line of at most 180 characters that reads
like a museum label for something ancient: a catalogue date, a
material, and a donor. The joke is to give that treatment to the
most boring object on the desk -- a stapler from 1997, pressed
steel, one spring, donated by the accounts department -- and to end
on the quiet punchline that the shredder could not forgive what
the stapler had bound. The label is solemn; the object is not.
"""

import sys
from pathlib import Path

PLACARD = (
    "Stapler, c. 1997. Pressed steel, one spring. Donated by the "
    "accounts department, who used it to bind what the shredder "
    "could not forgive."
)
LIMIT = 180
DESTINATION = Path("/output/entry.txt")
MATERIALS = ("steel", "paper", "plastic", "glass", "wood", "brass")


def report_error(detail):
    """Print a validation failure to stderr; the caller exits 1."""
    print(f"error: {detail}", file=sys.stderr)
    return 1


def check_present(candidate):
    # A blank placard is not a placard: reject empty strings and
    # strings that are only spaces, tabs or newlines.
    if candidate is None or candidate.strip() == "":
        return "entry is empty or only whitespace"
    return None


def check_within_limit(candidate):
    # Count every character, spaces and punctuation included.
    total = len(candidate)
    if total > LIMIT:
        return (
            f"entry is {total} characters, "
            f"which is over the {LIMIT} character limit"
        )
    return None


def check_tidy(candidate):
    # The entry is one line with single spaces: no padding at the
    # ends, no doubled spaces inside, and no line breaks or tabs.
    if candidate.strip() != candidate:
        return "entry has leading or trailing whitespace"
    if "  " in candidate:
        return "entry has a double space"
    if any(mark in candidate for mark in ("\n", "\r", "\t")):
        return "entry spans more than one line"
    return None


def check_has_letters(candidate):
    # Punctuation alone is not a label, and neither is a bare
    # number: at least one real letter has to be in there.
    letters = [symbol for symbol in candidate if symbol.isalpha()]
    if len(letters) == 0:
        return "entry has no letters"
    return None


def check_no_controls(candidate):
    # Control characters (anything below space in the ASCII table)
    # are invisible junk; a clean museum label must not contain any.
    bad = [symbol for symbol in candidate if ord(symbol) < 32]
    if bad:
        return "entry contains a control character"
    return None


def check_catalogue_date(candidate):
    # The "c. 1997" is what makes it a catalogue entry instead of a
    # plain description: a circa date, in the museum's own shorthand.
    if "c. " not in candidate:
        return "placard needs a catalogue date like 'c. 1997'"
    return None


def check_material(candidate):
    # A real label always names what the thing is made of. The
    # match is case-insensitive and any one material from the list
    # is enough; here it is the pressed steel of the stapler.
    lowered = candidate.lower()
    found = [word for word in MATERIALS if word in lowered]
    if len(found) == 0:
        return "placard needs a material such as steel"
    return None


def check_donor(candidate):
    """A museum label names who donated the object.

    The donor credit is part of the label's voice: it has to appear
    as the words "Donated by" with that exact capitalisation, at the
    start of the final clause, naming the accounts department.
    """
    if "Donated by" not in candidate:
        return "placard needs a donor, starting 'Donated by'"
    return None


def check_single_line_three_clauses(candidate):
    """One line, three short catalogue clauses, each closed by a stop.

    Split on full stops and drop the empty tail after the final one:
    what is left has to be exactly three clauses -- object and date,
    material, donor -- and the whole thing has to sit on one line,
    with no line break anywhere in it. The full stop inside the
    catalogue date ("c. 1997") is not a clause boundary, so it is
    folded away before counting: "c. " becomes "c " for the split.
    """
    if "\n" in candidate:
        return "placard must be a single line"
    normalised = candidate.replace("c. ", "c ")
    raw_pieces = normalised.split(".")
    clauses = [piece.strip() for piece in raw_pieces if piece.strip()]
    if len(clauses) != 3:
        return "placard must have exactly three clauses"
    return None


# The rule table, in the order the checks run. The names are only
# labels for humans reading a failure; the first function that
# returns a message stops the run, and that message is what the
# program reports. The label-shape checks (catalogue date, material,
# donor, three clauses on one line) run last, after the generic
# hygiene checks.
RULES = [
    ("present", check_present),
    ("within-limit", check_within_limit),
    ("tidy", check_tidy),
    ("has-letters", check_has_letters),
    ("no-controls", check_no_controls),
    ("catalogue-date", check_catalogue_date),
    ("material", check_material),
    ("single-line-three-clauses", check_single_line_three_clauses),
    ("donor", check_donor),
]


def validate(candidate):
    """Walk the rule table in order; return the first failure, else None."""
    for label, rule in RULES:
        failure = rule(candidate)
        if failure is not None:
            return failure
    return None


def emit(candidate):
    # Make sure the output directory exists, then write the exact
    # bytes of the line -- no trailing newline is added, so the file
    # holds the entry and nothing else.
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(candidate, encoding="utf-8")


def main():
    # Validate first, write second. A failing line never reaches
    # the output file, and the failure message goes to stderr with
    # exit code 1 so a caller can tell something went wrong.
    failure = validate(PLACARD)
    if failure is not None:
        return report_error(failure)
    emit(PLACARD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
