"""
AI Negotiation Strategy Generator.

Primary path: Google Gemini API generates a tailored negotiation strategy
summary and a professional settlement/negotiation letter.

Fallback path: if GEMINI_API_KEY is not configured, or the API call fails
for any reason (network, quota, invalid key), we fall back to a rule-based
template generator so the feature never hard-fails for the user.
"""

from app.core.config import settings

_gemini_configured = False
if settings.GEMINI_API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        _gemini_configured = True
    except Exception:
        _gemini_configured = False


def _build_prompt(borrower_name, lender_name, loan_type, outstanding_amount,
                   emi_amount, overdue_months, monthly_income, monthly_surplus,
                   settlement_percentage, settlement_amount, tone) -> str:
    return f"""
You are an expert financial negotiation assistant helping a borrower draft a
settlement negotiation communication to their lender. Write in a {tone} tone.

Borrower: {borrower_name}
Lender: {lender_name}
Loan type: {loan_type}
Outstanding amount: {outstanding_amount}
Current EMI: {emi_amount}
Months overdue: {overdue_months}
Borrower's monthly income: {monthly_income}
Borrower's monthly surplus after EMIs: {monthly_surplus}
Suggested settlement target: {settlement_percentage}% of outstanding
(approximately {settlement_amount})

Produce two clearly separated sections:

1) STRATEGY SUMMARY: 3-4 bullet points on how the borrower should approach
this negotiation (what to emphasize, what to avoid, opening offer logic).

2) NEGOTIATION LETTER: a complete, ready-to-send email/letter from the
borrower to the lender proposing a lump-sum settlement at the suggested
percentage, referencing financial hardship appropriately, and requesting
written confirmation of terms if accepted. Keep it realistic, respectful,
and specific to the numbers above. Sign off as "{borrower_name}".

Format your response exactly as:
STRATEGY SUMMARY:
<content>

NEGOTIATION LETTER:
<content>
"""


def _rule_based_generation(borrower_name, lender_name, loan_type, outstanding_amount,
                            emi_amount, overdue_months, monthly_income, monthly_surplus,
                            settlement_percentage, settlement_amount, tone) -> tuple:
    """Deterministic template-based fallback, used when Gemini is unavailable."""

    tone_openers = {
        "professional": "I am writing to discuss the current status of my account and propose a resolution.",
        "assertive": "I am writing to formally propose a final settlement on this account, which I would like to resolve promptly.",
        "empathetic": "I hope this message finds you well. I'm reaching out because I want to responsibly resolve my account despite some financial hardship.",
    }
    opener = tone_openers.get(tone, tone_openers["professional"])

    strategy_summary = (
        f"- Open with an offer near {settlement_percentage}% of the outstanding balance "
        f"(~{settlement_amount}), leaving room to negotiate upward slightly if needed.\n"
        f"- Emphasize the {overdue_months} month(s) overdue status and limited monthly surplus "
        f"({monthly_surplus}) as evidence of genuine hardship, not unwillingness to pay.\n"
        "- Request the settlement be documented in writing before making any payment, "
        "and ask for confirmation that it will be reported as 'settled' to credit bureaus.\n"
        "- Avoid over-committing to a repayment date until terms are confirmed in writing."
    )

    letter_content = f"""Subject: Settlement Proposal Regarding {loan_type} Account – {borrower_name}

Dear {lender_name} Team,

{opener}

I currently owe {outstanding_amount} on my {loan_type} account, which is
{overdue_months} month(s) overdue. Given my present monthly income of
{monthly_income} and a limited monthly surplus of {monthly_surplus} after
essential obligations, I am unable to continue with the original repayment
schedule.

I would like to propose a one-time settlement of {settlement_amount}
(approximately {settlement_percentage}% of the outstanding balance) as full
and final resolution of this account. I am prepared to make this payment
promptly upon written confirmation of the agreed terms, including
confirmation that the account will be reported as "settled" to relevant
credit bureaus.

I value this relationship and would like to resolve this matter amicably
and efficiently. Please let me know if this proposal is acceptable, or if
there is a counter-offer you would like to discuss.

Thank you for your consideration.

Sincerely,
{borrower_name}
"""
    return strategy_summary.strip(), letter_content.strip()


def generate_negotiation(borrower_name, lender_name, loan_type, outstanding_amount,
                          emi_amount, overdue_months, monthly_income, monthly_surplus,
                          settlement_percentage, settlement_amount, tone="professional") -> dict:
    """
    Returns dict: { strategy_summary, letter_content, generated_by }
    Tries Gemini first if configured; falls back to rule-based template on
    any failure so the feature is always available.
    """
    if _gemini_configured:
        try:
            import google.generativeai as genai
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            prompt = _build_prompt(
                borrower_name, lender_name, loan_type, outstanding_amount,
                emi_amount, overdue_months, monthly_income, monthly_surplus,
                settlement_percentage, settlement_amount, tone
            )
            response = model.generate_content(prompt)
            text = response.text.strip()

            strategy_summary, letter_content = "", ""
            if "NEGOTIATION LETTER:" in text:
                parts = text.split("NEGOTIATION LETTER:")
                strategy_summary = parts[0].replace("STRATEGY SUMMARY:", "").strip()
                letter_content = parts[1].strip()
            else:
                # Model didn't follow format exactly; use full text as the letter
                # and fall back to a rule-based strategy summary.
                letter_content = text
                strategy_summary, _ = _rule_based_generation(
                    borrower_name, lender_name, loan_type, outstanding_amount,
                    emi_amount, overdue_months, monthly_income, monthly_surplus,
                    settlement_percentage, settlement_amount, tone
                )

            if strategy_summary and letter_content:
                return {
                    "strategy_summary": strategy_summary,
                    "letter_content": letter_content,
                    "generated_by": "gemini",
                }
        except Exception:
            pass  # fall through to rule-based

    strategy_summary, letter_content = _rule_based_generation(
        borrower_name, lender_name, loan_type, outstanding_amount,
        emi_amount, overdue_months, monthly_income, monthly_surplus,
        settlement_percentage, settlement_amount, tone
    )
    return {
        "strategy_summary": strategy_summary,
        "letter_content": letter_content,
        "generated_by": "rule_based",
    }
