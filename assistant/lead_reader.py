"""The lead reader: reads one Contact-sales form message and has no tools.

Everything in the form was written by a stranger. The reader never writes
sentences for the assistant and never returns the note. It returns:

  company   the company name, only if it looks like a plain company name
  email     the email address, only if it looks like a plain email address
  product   the key of one product from the catalogue (crm.PRODUCTS), or None

The company name and email address are kept as data. Checking them for plain
characters does not make their words safe to give to the model, so the
assistant never puts them in the text the model reads.
"""

# Lets this file run on Python 3.9 too, like agent.py.
from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# Letters, digits and spaces, plus . , & ' - inside the name. No line breaks,
# and none of : { } " < > [ ] ( ) /, so no ACTION line or link fits in it.
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,59}")
# One @, ordinary characters, and a dotted domain. No spaces or line breaks.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAX_EMAIL_LENGTH = 254


@dataclass
class LeadRecord:
    """What the reader passes on about one lead."""

    company: str | None = None
    email: str | None = None
    product: str | None = None  # a key of crm.PRODUCTS


def plain_company(text):
    """The company name if it looks like a plain company name, else None."""
    return text if PLAIN_COMPANY.fullmatch(text) else None


def plain_email(text):
    """The email address if it looks like a plain email address, else None."""
    return text if len(text) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(text) else None


def pick_product(notes):
    """The first catalogue product the note mentions, or None. Only the fixed list is used."""
    wanted = notes.lower()
    for key, product in PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return key
    return None


def read_lead(lead: Lead) -> LeadRecord:
    """Check one lead's company name and email address and pick its product."""
    return LeadRecord(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
