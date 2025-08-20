
from math import pow

def emi(principal: float, annual_rate_pct: float, tenure_months: int) -> tuple[float, float, float]:
    r = annual_rate_pct / 12.0 / 100.0
    if r == 0:
        e = principal / max(1, tenure_months)
    else:
        e = principal * r * pow(1+r, tenure_months) / (pow(1+r, tenure_months) - 1)
    total_payment = e * tenure_months
    total_interest = total_payment - principal
    return r, e, total_interest

def decision(remaining_budget: float, safe_to_spend: float, ask_amount: float):
    reasons = []
    allowed = min(remaining_budget, safe_to_spend)
    if ask_amount <= allowed:
        return "Green", ask_amount, ["Within remaining budget and safe-to-spend."]
    # Amber case: allow partial spend up to allowed
    if allowed > 0:
        return "Amber", allowed, ["Full amount exceeds limits; partial allowed up to safe cap."]
    return "Red", 0.0, ["Budget exhausted or unsafe given upcoming commitments."]
