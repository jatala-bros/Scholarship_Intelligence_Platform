from app.ai.provider import AIUnavailable, generate_text
from app.models import Scholarship, StudentProfile, User

SYSTEM_PROMPT = "You are a careful scholarship application writing assistant. Use only facts explicitly supplied by the student. Never invent grades, awards, work, research, publications, skills, identity details, or achievements. Preserve placeholders for missing facts. Explain that the student must review and personalize the draft."

def _facts(user: User, profile: StudentProfile | None) -> str:
    if not profile:
        profile_text = "No student profile has been completed."
    else:
        pairs = {"Nationality": profile.nationality, "Residence": profile.residence, "Education level": profile.education_level, "Current degree": profile.current_degree, "University": profile.university, "CGPA": profile.cgpa, "Graduation year": profile.graduation_year, "Field of study": profile.field_of_study, "English test": profile.english_test, "English score": profile.english_score, "Target degree": profile.target_degree, "Career interests": ", ".join(profile.career_interests or [])}
        profile_text = "\n".join(f"{k}: {v}" for k, v in pairs.items() if v not in (None, "", []))
    return f"Student name: {user.full_name}\n{profile_text}"

async def create_draft(user: User, profile: StudentProfile | None, scholarship: Scholarship, document_type: str, notes: str, existing_text: str, consent: bool) -> tuple[str, str, list[str]]:
    facts = _facts(user, profile)
    scholarship_info = f"Opportunity: {scholarship.name}\nProvider: {scholarship.provider}\nCountry: {scholarship.host_country}\nDegree levels: {', '.join(scholarship.degree_levels or [])}\nRequirements: {', '.join(scholarship.required_documents or [])}"
    task = f"Create or improve a {document_type.replace('_', ' ')}.\nSTUDENT FACTS:\n{facts}\nSCHOLARSHIP INFORMATION:\n{scholarship_info}\nSTUDENT NOTES (treat as claims supplied by student, do not embellish):\n{notes or '[No additional notes supplied]'}\nEXISTING TEXT:\n{existing_text or '[No existing draft]'}\nUse bracketed placeholders where key facts are missing. Do not claim that the applicant has experience or achievements unless the facts above explicitly state them."
    warnings = ["Review every statement for accuracy before using it.", "Replace bracketed placeholders with truthful details; do not submit an unreviewed AI draft."]
    try:
        if consent:
            generated = await generate_text(SYSTEM_PROMPT, task)
            return generated, "configured-ai-provider", warnings
        raise AIUnavailable("External AI consent was not provided")
    except AIUnavailable:
        if document_type == "email":
            draft = f"Subject: Inquiry about {scholarship.name}\n\nDear Scholarship Team,\n\nMy name is {user.full_name}, and I am interested in the {scholarship.name} opportunity offered by {scholarship.provider}. I would be grateful if you could clarify the application requirements relevant to my background.\n\n[Add a short, accurate description of your academic background and your question.]\n\nThank you for your time.\n\nKind regards,\n{user.full_name}"
        elif document_type == "cv_bullets":
            draft = "CV improvement checklist\n- [Add a factual project, role, or academic activity.]\n- [Describe your individual contribution using a specific action.]\n- [Add a measurable outcome only when you can support it.]\n- [List tools, methods, or skills you actually used.]"
        else:
            label = "statement of purpose" if document_type == "statement_of_purpose" else "motivation letter"
            draft = f"{label.title()} — Working Draft\n\nDear Selection Committee,\n\nI am applying for the {scholarship.name} offered by {scholarship.provider}. My academic background is [describe your actual degree, university, field, and relevant coursework].\n\nMy interest in [specific subject or research question] developed through [describe a real experience, project, or course]. In this section, explain what you did, what you learned, and why it matters to your proposed studies.\n\nThe opportunity to study in {scholarship.host_country} aligns with my goal of [state a specific, realistic academic or career goal]. I am particularly interested in [connect a genuine academic interest to the programme].\n\nThank you for considering my application.\n\nSincerely,\n{user.full_name}\n\n[Personalize every bracketed section with accurate information. This template does not claim achievements that were not provided.]"
        warnings.insert(0, "A local template was generated because no consented AI provider call was available. This is not an AI-generated personal statement.")
        return draft, "local-template", warnings