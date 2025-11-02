from typing import Dict, Tuple

from ..parsers.resume_parser import parse_resume
from ..parsers.vacancy_parser import parse_vacancy
from ..models.embedding_model import get_embedding_model
from ..scoring.scorer import calculate_match_score
from ..scoring.explainer import generate_explanation


class HybridMatcher:
    def __init__(self):
        self.embedding_model = get_embedding_model()
    
    def match(
        self,
        resume_path: str,
        vacancy_path: str
    ) -> Dict:
        print("Parsing resume...")
        resume_data = parse_resume(resume_path)
        
        print("Parsing vacancy...")
        vacancy_data = parse_vacancy(vacancy_path)
        
        print("Calculating semantic similarity...")
        semantic_score = self._calculate_semantic_similarity(
            resume_data, vacancy_data
        )
        
        print("Calculating match score...")
        final_score, detailed_scores = calculate_match_score(
            resume_data, vacancy_data, semantic_score
        )
        
        print("Generating explanation...")
        explanation = generate_explanation(
            resume_data, vacancy_data, detailed_scores
        )
        
        result = {
            'score': final_score,
            'explanation': explanation,
            'detailed_scores': detailed_scores,
            'resume_data': {
                'name': resume_data.get('name'),
                'position': resume_data.get('desired_position'),
                'experience_years': resume_data.get('experience_years'),
            },
            'vacancy_data': {
                'company': vacancy_data.get('company_name'),
                'title': vacancy_data.get('job_title'),
                'required_experience': vacancy_data.get('required_experience'),
            }
        }
        
        return result
    
    def _calculate_semantic_similarity(
        self,
        resume_data: Dict,
        vacancy_data: Dict
    ) -> float:
        resume_text = self._prepare_text_for_comparison(resume_data)
        vacancy_text = self._prepare_text_for_comparison(vacancy_data)
        
        similarity = self.embedding_model.similarity(resume_text, vacancy_text)
        
        return similarity
    
    def _prepare_text_for_comparison(self, data: Dict) -> str:
        text_parts = []
        
        if 'experience_text' in data:
            text_parts.append(data['experience_text'])
        
        if 'skills' in data and data['skills']:
            text_parts.append(' '.join(data['skills']))
        
        if 'requirements' in data:
            text_parts.append(data['requirements'])
        
        if 'responsibilities' in data:
            text_parts.append(data['responsibilities'])
        
        if not text_parts and 'raw_text' in data:
            text_parts.append(data['raw_text'][:1000])
        
        return ' '.join(text_parts)


def match_resume_vacancy(resume_path: str, vacancy_path: str) -> Dict:
    matcher = HybridMatcher()
    return matcher.match(resume_path, vacancy_path)
