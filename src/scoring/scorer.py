from typing import Dict, Tuple
import re

from ..utils.config import CONFIG


class MatchScorer:
    def __init__(self):
        self.weights = CONFIG['scoring']['weights']
        self.thresholds = CONFIG['scoring']['thresholds']
    
    def calculate_score(
        self,
        resume_data: Dict,
        vacancy_data: Dict,
        semantic_similarity: float
    ) -> Tuple[float, Dict]:
        skills_score = self._score_skills(resume_data, vacancy_data)
        experience_score = self._score_experience(resume_data, vacancy_data)
        education_score = self._score_education(resume_data, vacancy_data)
        location_score = self._score_location(resume_data, vacancy_data)
        
        additional_score = semantic_similarity
        
        final_score = (
            skills_score * self.weights['skills'] +
            experience_score * self.weights['experience'] +
            education_score * self.weights['education'] +
            location_score * self.weights['location'] +
            additional_score * self.weights['additional']
        )
        
        detailed_scores = {
            'skills': skills_score,
            'experience': experience_score,
            'education': education_score,
            'location': location_score,
            'semantic': semantic_similarity,
            'final': final_score
        }
        
        return final_score, detailed_scores
    
    def _score_skills(self, resume_data, vacancy_data) -> float:
        rs = {s.strip().lower() for s in (resume_data.get('skills') or []) if s}
        rq = [s.strip().lower() for s in (vacancy_data.get('required_skills') or []) if s]
        if not rq:
            return 0.0
        matched = [s for s in rq if s in rs]
        recall = len(matched) / max(1, len(rq))
        return float(recall)

    def _skills_must_have_penalty(self, resume_data, vacancy_data) -> float:
        must = set((vacancy_data.get('must_have_skills') or []))
        if not must:
            return 0.0
        rs = {s.strip().lower() for s in (resume_data.get('skills') or []) if s}
        missing = [m for m in must if m not in rs]
        return 0.4 if missing else 0.0

    
    def _skills_match(self, skill1: str, skill2: str) -> bool:
        if skill1 == skill2:
            return True
        
        if skill1 in skill2 or skill2 in skill1:
            return True
        
        skill1_clean = re.sub(r'[^\w]', '', skill1)
        skill2_clean = re.sub(r'[^\w]', '', skill2)
        
        if skill1_clean == skill2_clean:
            return True
        
        return False
    
    def _score_experience(self, resume_data: Dict, vacancy_data: Dict) -> float:
        resume_years = resume_data.get('experience_years')
        required_years = vacancy_data.get('required_experience')

        if resume_years is None or required_years is None:
            return 0.5
        
        if resume_years >= required_years:
            return 1.0

        score = resume_years / required_years
        score = max(score, 0.3)
        
        return min(1.0, score)
    
    def _score_education(self, resume_data: Dict, vacancy_data: Dict) -> float:
        resume_education = (resume_data.get('education') or '').lower()
        vacancy_requirements = ((vacancy_data.get('requirements') or '') + ' ' + (vacancy_data.get('job_title') or '')).lower()
    
        if not resume_education:
            return 0.5
    
        degree_keywords = ['bachelor','master','phd','бакалавр','магистр','высшее']
        stem_req = ['computer','informatics','information','data','ml','ai','математ','информат','компьютер','data science','машин', 'алгоритм']
        non_stem_fin = ['accounting','бухгалтер','финанс','audit','аудит']
    
        has_degree = any(k in resume_education for k in degree_keywords)
        requires_degree = any(k in vacancy_requirements for k in degree_keywords)
    
        # релевантность направления
        edu_relevant = any(k in resume_education for k in stem_req)
        edu_nonrel = any(k in resume_education for k in non_stem_fin)
    
        base = 0.7 if has_degree else 0.5
        if requires_degree and not has_degree:
            return 0.3
        # усиливаем/ослабляем за профиль
        if edu_relevant:
            base = min(1.0, base + 0.2)
        if edu_nonrel:
            base = max(0.2, base - 0.3)
        return base
    
    def _score_location(self, resume_data: Dict, vacancy_data: Dict) -> float:
        resume_location = resume_data.get('location', '') or ''  # Добавили "or ''"
        vacancy_location = vacancy_data.get('location', '') or ''  # Добавили "or ''"
        
        resume_location = resume_location.lower()
        vacancy_location = vacancy_location.lower()
        
        if 'remote' in vacancy_location or 'удалённо' in vacancy_location:
            return 1.0
        
        if not resume_location or not vacancy_location:
            return 0.5
        
        if resume_location in vacancy_location or vacancy_location in resume_location:
            return 1.0
        
        return 0.3
    
    def get_quality_label(self, score: float) -> str:
        if score >= self.thresholds['excellent']:
            return "Excellent match"
        elif score >= self.thresholds['good']:
            return "Good match"
        elif score >= self.thresholds['acceptable']:
            return "Acceptable match"
        elif score >= self.thresholds['poor']:
            return "Poor match"
        else:
            return "Not suitable"


def calculate_match_score(
    resume_data: Dict,
    vacancy_data: Dict,
    semantic_similarity: float
) -> Tuple[float, Dict]:
    scorer = MatchScorer()
    return scorer.calculate_score(resume_data, vacancy_data, semantic_similarity)
