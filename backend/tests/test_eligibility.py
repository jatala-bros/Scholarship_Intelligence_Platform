from app.models import Scholarship, StudentProfile
from app.services.eligibility import assess_eligibility

def make_scholarship(**kwargs):
    values = dict(name="Test Award", provider="Test University", host_country="Germany", degree_levels=["Master's"], eligible_nationalities=["Pakistan"], eligible_fields=["Computer Science"], min_cgpa=3.0, accepted_english_tests=["IELTS"], min_english_score=6.5, funding_coverage="fully_funded", status="active", is_verified=True, is_demo=False)
    values.update(kwargs)
    return Scholarship(**values)

def test_fully_matching_profile_is_eligible():
    profile = StudentProfile(nationality="Pakistan", target_degree="Master's", field_of_study="Computer Science", cgpa=3.6, english_test="IELTS", english_score=7.0)
    report = assess_eligibility(profile, make_scholarship())
    assert report.status == "eligible"
    assert len(report.satisfied) == 5

def test_missing_data_is_not_treated_as_negative():
    profile = StudentProfile(nationality="Pakistan", target_degree="Master's", field_of_study="Computer Science", cgpa=None, english_test=None)
    report = assess_eligibility(profile, make_scholarship())
    assert report.status == "insufficient_information"
    assert len(report.missing_information) == 2

def test_known_mismatch_is_ineligible():
    profile = StudentProfile(nationality="India", target_degree="Master's", field_of_study="Computer Science", cgpa=3.6, english_test="IELTS", english_score=7.0)
    report = assess_eligibility(profile, make_scholarship())
    assert report.status == "ineligible"
    assert any(x.criterion == "Nationality" for x in report.unmet)

def test_unverified_match_is_potentially_eligible():
    profile = StudentProfile(nationality="Pakistan", target_degree="Master's", field_of_study="Computer Science", cgpa=3.6, english_test="IELTS", english_score=7.0)
    report = assess_eligibility(profile, make_scholarship(is_verified=False))
    assert report.status == "potentially_eligible"
    assert report.manual_review_required