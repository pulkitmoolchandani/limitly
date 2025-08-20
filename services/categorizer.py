
import re
from typing import Tuple

MERCHANT_MAP = [
    (re.compile(r"swiggy", re.I), ("Swiggy", "food.delivery")),
    (re.compile(r"zomato", re.I), ("Zomato", "food.delivery")),
    (re.compile(r"uber|ola", re.I), ("Rides", "mobility")),
    (re.compile(r"amazon", re.I), ("Amazon", "shopping")),
    (re.compile(r"blinkit|bigbasket|zepto", re.I), ("Groceries", "groceries")),
    (re.compile(r"electric|tata power|bescom|mseb|bills?|bbps", re.I), ("Utilities", "utilities")),
]

AMOUNT_PATTERNS = [
    re.compile(r"INR\s*([0-9,]+\.?[0-9]*)", re.I),
    re.compile(r"Rs\.?\s*([0-9,]+\.?[0-9]*)", re.I),
    re.compile(r"₹\s*([0-9,]+\.?[0-9]*)", re.I),
]

def extract_amount(text: str) -> float | None:
    for pat in AMOUNT_PATTERNS:
        m = pat.search(text)
        if m:
            val = m.group(1).replace(",", "")
            try:
                return float(val)
            except:
                pass
    return None

def categorize(sender: str, text: str) -> Tuple[str | None, str | None]:
    for pat, (merchant, category) in MERCHANT_MAP:
        if pat.search(text) or pat.search(sender or ""):
            return merchant, category
    return None, None
