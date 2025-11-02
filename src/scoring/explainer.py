"""
Explanation generator for match scores.
Creates human-readable explanations of why candidate matches or doesn't match.
"""

from typing import Dict, List


class MatchExplainer:
    """Generate explanations for match scores."""
    
    def __init__(self):
        """Initialize explainer."""
        pass
    
    def generate_explanation(
        self,
        resume_data: Dict,
        vacancy_data: Dict,
        detailed_scores: Dict
    ) -> str:
        """
        Generate explanation for the match score.
        
        Args:
            resume_data: Parsed resume data
            vacancy_data: Parsed vacancy data
            detailed_scores: Detailed score breakdown
            
        Returns:
            Human-readable explanation string
        """
        explanation_parts = []
        
        # Overall assessment
        final_score = detailed_scores['final']
        explanation_parts.append(self._get_overall_assessment(final_score))
        explanation_parts.append("")
        
        # Skills assessment
        skills_explanation = self._explain_skills(
            resume_data, vacancy_data, detailed_scores['skills']
        )
        explanation_parts.append(skills_explanation)
        
        # Experience assessment
        experience_explanation = self._explain_experience(
            resume_data, vacancy_data, detailed_scores['experience']
        )
        explanation_parts.append(experience_explanation)
        
        # Education assessment
        education_explanation = self._explain_education(
            resume_data, vacancy_data, detailed_scores['education']
        )
        explanation_parts.append(education_explanation)
        
        # Location assessment
        location_explanation = self._explain_location(
            resume_data, vacancy_data, detailed_scores['location']
        )
        explanation_parts.append(location_explanation)
        
        return "\n\n".join(explanation_parts)
    
    def _get_overall_assessment(self, score: float) -> str:
        """Get overall assessment text."""
        if score >= 0.85:
            return "EXCELLENT MATCH: This candidate is highly suitable for the position."
        elif score >= 0.70:
            return "GOOD MATCH: This candidate meets most requirements and could be a good fit."
        elif score >= 0.50:
            return "ACCEPTABLE MATCH: This candidate meets some requirements but may need additional evaluation."
        elif score >= 0.30:
            return "POOR MATCH: This candidate does not meet many of the key requirements."
        else:
            return "NOT SUITABLE: This candidate is not a good match for this position."
    
    def _explain_skills(
        self, resume_data: Dict, vacancy_data: Dict, score: float
    ) -> str:
        """Explain skills match."""
        resume_skills = resume_data.get('skills', [])
        required_skills = vacancy_data.get('required_skills', [])
        rs = {s.strip().lower() for s in resume_skills}
        rq = [s.strip() for s in required_skills if s.strip()]
        missing = [s for s in rq if s.lower() not in rs][:5]
        
        if score >= 0.8:
            text = f"SKILLS ({score:.1%}): Strong match. "
            if resume_skills:
                text += f"Candidate has relevant skills including: {', '.join(resume_skills[:5])}"
            return text
        elif score >= 0.5:
            text = f"SKILLS ({score:.1%}): Partial match. "
            if resume_skills:
                text += f"Some relevant skills found: {', '.join(resume_skills[:3])}"
            if missing:
               text += f" | Missing/weak: {', '.join(missing)}"
            return text
        else:
            text = f"SKILLS ({score:.1%}): Skills gap detected. "
            if required_skills:
                text += f"Key requirements not found: {', '.join(missing or required_skills[:5])}"
            return text
    
    def _explain_experience(
        self, resume_data: Dict, vacancy_data: Dict, score: float
    ) -> str:
        """Explain experience match."""
        resume_years = resume_data.get('experience_years')
        required_years = vacancy_data.get('required_experience')
        
        if resume_years is None or required_years is None:
            return "EXPERIENCE: Unable to determine experience level from provided information."
        
        if score >= 0.9:
            return f"EXPERIENCE ({score:.1%}): Excellent. Candidate has {resume_years}+ years of experience (required: {required_years}+)."
        elif score >= 0.7:
            return f"EXPERIENCE ({score:.1%}): Good match. Candidate has {resume_years} years of experience (required: {required_years})."
        else:
            return f"EXPERIENCE ({score:.1%}): Below requirements. Candidate has {resume_years} years of experience (required: {required_years})."
    
    def _explain_education(
        self, resume_data: Dict, vacancy_data: Dict, score: float
    ) -> str:
        """Explain education match."""
        if score >= 0.8:
            return f"EDUCATION ({score:.1%}): Candidate meets educational requirements."
        elif score >= 0.5:
            return f"EDUCATION ({score:.1%}): Candidate has relevant educational background."
        else:
            return f"EDUCATION ({score:.1%}): Educational background may not fully align with requirements."
    
    def _explain_location(
        self, resume_data: Dict, vacancy_data: Dict, score: float) -> str:
        """Explain location match."""
        resume_location = resume_data.get('location') or 'Not specified'
        vacancy_location = vacancy_data.get('location') or 'Not specified'
        
        if 'remote' in vacancy_location.lower() or 'удалённо' in vacancy_location.lower():
            return f"LOCATION ({score:.1%}): Remote position - location is not a constraint."
        elif score >= 0.8:
            return f"LOCATION ({score:.1%}): Good match. Candidate location: {resume_location}, Job location: {vacancy_location}"
        else:
            return f"LOCATION ({score:.1%}): Location mismatch. Candidate: {resume_location}, Job: {vacancy_location}"

def generate_explanation(
    resume_data: Dict,
    vacancy_data: Dict,
    detailed_scores: Dict
) -> str:
    """
    Generate explanation for match score.
    
    Args:
        resume_data: Parsed resume data
        vacancy_data: Parsed vacancy data
        detailed_scores: Detailed score breakdown
        
    Returns:
        Human-readable explanation
    """
    explainer = MatchExplainer()
    return explainer.generate_explanation(resume_data, vacancy_data, detailed_scores)