# Workflows

## Student onboarding
1. Register using an email and a 10-character-minimum password.
2. Verify the email using an SMTP message. Local development can expose a short-lived development token.
3. Sign in and complete any known profile fields. Blank values remain unknown.
4. Search scholarships, inspect source labels, and run an eligibility assessment.

## Scholarship publishing
1. Admin creates a pending listing.
2. Admin checks the official source URL and confirms criteria, deadlines, and application link.
3. Admin marks it verified and active. This operation records a verification timestamp.
4. Admin revisits listings to update or archive them.

## Eligibility outcomes
- `eligible`: all structured checks match and the scholarship is marked verified.
- `potentially_eligible`: structured details match, but the listing still requires manual/source verification.
- `ineligible`: at least one known profile value conflicts with a stored requirement.
- `insufficient_information`: one or more required profile facts are not known.

An assessment is only as complete as the scholarship record. Students must read the provider's official terms.