from app.models import Scholarship, StudentProfile
from app.schemas.eligibility import CriterionResult, EligibilityReport

def _norm(value: str | None) -> str:
    return " ".join((value or "").strip().casefold().split())

def assess_eligibility(profile: StudentProfile | None, scholarship: Scholarship) -> EligibilityReport:
    satisfied: list[CriterionResult] = []
    unmet: list[CriterionResult] = []
    missing: list[CriterionResult] = []

    def check_list(label: str, actual: str | None, allowed: list[str], expected_label: str):
        if not allowed:
            return
        if not actual:
            missing.append(CriterionResult(criterion=label, result="unknown", expected=", ".join(allowed), explanation=f"Add your {label.lower()} to your profile so this requirement can be checked."))
        elif any(_norm(actual) == _norm(x) for x in allowed):
            satisfied.append(CriterionResult(criterion=label, result="met", expected=", ".join(allowed), actual=actual, explanation=f"Your {label.lower()} matches this requirement."))
        else:
            unmet.append(CriterionResult(criterion=label, result="not_met", expected=", ".join(allowed), actual=actual, explanation=f"This opportunity lists {expected_label}: {', '.join(allowed)}."))

    if profile is None:
        missing.append(CriterionResult(criterion="Student profile", result="unknown", explanation="Create your student profile to assess eligibility."))
    else:
        check_list("Nationality", profile.nationality, scholarship.eligible_nationalities, "eligible nationalities")
        check_list("Target degree", profile.target_degree or profile.education_level, scholarship.degree_levels, "degree levels")
        if scholarship.eligible_fields:
            if not profile.field_of_study:
                missing.append(CriterionResult(criterion="Field of study", result="unknown", expected=", ".join(scholarship.eligible_fields), explanation="Add your field of study to your profile."))
            elif any(_norm(profile.field_of_study) == _norm(x) or _norm(profile.field_of_study) in _norm(x) or _norm(x) in _norm(profile.field_of_study) for x in scholarship.eligible_fields):
                satisfied.append(CriterionResult(criterion="Field of study", result="met", expected=", ".join(scholarship.eligible_fields), actual=profile.field_of_study, explanation="Your field appears to match an eligible area."))
            else:
                unmet.append(CriterionResult(criterion="Field of study", result="not_met", expected=", ".join(scholarship.eligible_fields), actual=profile.field_of_study, explanation="Your field is not listed among the eligible academic areas."))
        if scholarship.min_cgpa is not None:
            if profile.cgpa is None:
                missing.append(CriterionResult(criterion="CGPA", result="unknown", expected=f"At least {scholarship.min_cgpa:.2f}/4.00", explanation="Add your CGPA to check the academic threshold."))
            elif profile.cgpa >= scholarship.min_cgpa:
                satisfied.append(CriterionResult(criterion="CGPA", result="met", expected=f"At least {scholarship.min_cgpa:.2f}/4.00", actual=f"{profile.cgpa:.2f}/4.00", explanation="Your CGPA meets the listed minimum."))
            else:
                unmet.append(CriterionResult(criterion="CGPA", result="not_met", expected=f"At least {scholarship.min_cgpa:.2f}/4.00", actual=f"{profile.cgpa:.2f}/4.00", explanation="Your CGPA is below the listed minimum."))
        if scholarship.accepted_english_tests:
            if not profile.english_test:
                missing.append(CriterionResult(criterion="English proficiency", result="unknown", expected=", ".join(scholarship.accepted_english_tests), explanation="Add your English test and score, or confirm whether you qualify for an exemption."))
            elif not any(_norm(profile.english_test) == _norm(x) for x in scholarship.accepted_english_tests):
                unmet.append(CriterionResult(criterion="English proficiency", result="not_met", expected=", ".join(scholarship.accepted_english_tests), actual=profile.english_test, explanation="Your recorded test is not in the accepted test list."))
            elif scholarship.min_english_score is not None and profile.english_score is None:
                missing.append(CriterionResult(criterion="English test score", result="unknown", expected=f"At least {scholarship.min_english_score:g}", actual=profile.english_test, explanation="Add your score to check the minimum language requirement."))
            elif scholarship.min_english_score is not None and profile.english_score < scholarship.min_english_score:
                unmet.append(CriterionResult(criterion="English test score", result="not_met", expected=f"At least {scholarship.min_english_score:g}", actual=str(profile.english_score), explanation="Your recorded score is below the listed threshold."))
            else:
                satisfied.append(CriterionResult(criterion="English proficiency", result="met", expected=", ".join(scholarship.accepted_english_tests), actual=profile.english_test, explanation="Your English test type meets the listed accepted-test requirement."))

    if unmet:
        status = "ineligible"
        summary = "One or more recorded profile details do not meet the listed requirements. Review each unmet criterion and confirm the official rules before deciding not to apply."
    elif missing:
        status = "insufficient_information"
        summary = "No definite eligibility mismatch was found, but required profile information is missing. Complete the missing details for a more reliable assessment."
    elif scholarship.manual_review_required or not scholarship.is_verified:
        status = "potentially_eligible"
        summary = "Your recorded details match the structured criteria, but this opportunity needs manual or source verification before you rely on the result."
    else:
        status = "eligible"
        summary = "Your recorded profile matches all structured requirements currently stored for this verified opportunity. Check the official source for any additional conditions."
    return EligibilityReport(status=status, summary=summary, satisfied=satisfied, unmet=unmet, missing_information=missing, manual_review_required=scholarship.manual_review_required or not scholarship.is_verified)