"""
Email Drafting Agent — uses OpenAI's API to analyze incoming emails and
generate context-aware draft replies.
"""

import os
import json
import argparse
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
MODEL = "gpt-4o-mini"  # swap for "gpt-4o" for higher quality


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def analyze_email(email_text: str) -> dict:
    """
    Parse an incoming email and return a structured analysis.

    Returns a dict with:
        sender_name   – inferred name of the sender (or "Unknown")
        subject       – inferred or stated subject
        tone          – e.g. "formal", "friendly", "urgent", "frustrated"
        intent        – one-sentence summary of what the sender wants
        key_points    – list of the main points raised
        urgency       – "low" | "medium" | "high"
        language      – detected language of the email
    """
    system_prompt = (
        "You are an expert email analyst. "
        "Analyze the email provided by the user and return a JSON object with "
        "these exact keys: sender_name, subject, tone, intent, key_points "
        "(array of strings), urgency (low/medium/high), language. "
        "Return ONLY valid JSON — no markdown, no extra text."
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": email_text},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)


def generate_draft(
    email_text: str,
    analysis: dict,
    your_name: str = "Alex",
    instructions: str = "",
) -> str:
    """
    Generate a draft reply for the given email.

    Parameters
    ----------
    email_text   : the full original email
    analysis     : output of analyze_email()
    your_name    : name to sign the reply with
    instructions : optional extra guidance, e.g. "decline politely" or
                   "ask for a 2-week extension"

    Returns
    -------
    A ready-to-send draft reply as a plain string.
    """
    system_prompt = (
        f"You are a professional email assistant writing on behalf of {your_name}. "
        "Draft a clear, polished reply to the email below. "
        "Match the tone of the original (e.g. formal stays formal, friendly stays friendly). "
        "Address every key point raised. Sign off with '{your_name}'. "
        "Return ONLY the email body — no subject line, no meta-commentary."
    ).format(your_name=your_name)

    user_content = (
        f"=== ORIGINAL EMAIL ===\n{email_text}\n\n"
        f"=== ANALYSIS ===\n{json.dumps(analysis, indent=2)}\n\n"
    )
    if instructions:
        user_content += f"=== EXTRA INSTRUCTIONS ===\n{instructions}\n"

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Convenience wrapper
# ---------------------------------------------------------------------------

def draft_reply(
    email_text: str,
    your_name: str = "Alex",
    instructions: str = "",
    verbose: bool = False,
) -> str:
    """
    Analyze an email and return a draft reply in one call.

    Set verbose=True to also print the analysis to stdout.
    """
    analysis = analyze_email(email_text)

    if verbose:
        print("\n=== EMAIL ANALYSIS ===")
        print(json.dumps(analysis, indent=2))
        print("=" * 22 + "\n")

    return generate_draft(email_text, analysis, your_name=your_name, instructions=instructions)


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

SAMPLE_EMAIL = """\
From: Sarah Chen <sarah.chen@acmecorp.com>
Subject: Re: Project Titan — deadline slip

Hi,

I wanted to follow up on our conversation from last week. The engineering team
has flagged that the integration tests are taking longer than expected and we
might not hit the October 15th deadline we agreed on.

Could you let us know by end of day Friday whether you need additional resources
or a revised timeline? We need to update the steering committee before the
Monday all-hands.

Thanks,
Sarah
"""


def main():
    parser = argparse.ArgumentParser(description="Email Drafting Agent")
    parser.add_argument(
        "--email-file",
        help="Path to a .txt file containing the email to reply to. "
             "Defaults to a built-in sample email.",
    )
    parser.add_argument(
        "--name",
        default="Alex",
        help="Your name for the sign-off (default: Alex).",
    )
    parser.add_argument(
        "--instructions",
        default="",
        help='Extra guidance for the reply, e.g. "ask for a two-week extension".',
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print the email analysis before the draft.",
    )
    args = parser.parse_args()

    if args.email_file:
        with open(args.email_file, "r") as fh:
            email_text = fh.read()
    else:
        print("[No --email-file provided — using built-in sample email]\n")
        email_text = SAMPLE_EMAIL

    print("Analyzing email and generating draft reply...\n")
    draft = draft_reply(
        email_text,
        your_name=args.name,
        instructions=args.instructions,
        verbose=args.verbose,
    )

    print("=== DRAFT REPLY ===")
    print(draft)
    print("=" * 19)


if __name__ == "__main__":
    main()
