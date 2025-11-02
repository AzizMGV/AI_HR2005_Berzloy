import pytest
from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.parsers.vacancy_parser import VacancyParser
from src.scoring.scorer import MatchScorer


class TestResumeParser:
    def test_parser_initialization(self):
        parser = ResumeParser()
        assert parser is not None
    
    def test_extract_name(self):
        parser = ResumeParser()
        text = "ФИО: Иван Иванов\nEmail: test@example.com"
        name = parser._extract_name(text)
        assert name == "Иван Иванов"
    
    def test_extract_experience_years(self):
        parser = ResumeParser()
        text = "Опыт работы: 5 лет в разработке"
        years = parser._extract_experience_years(text)
        assert years == 5


class TestVacancyParser:
    def test_parser_initialization(self):
        parser = VacancyParser()
        assert parser is not None
    
    def test_extract_company(self):
        parser = VacancyParser()
        text = "Название компании: Tech Corp\nОписание вакансии"
        company = parser._extract_company(text)
        assert company == "Tech Corp"
    
    def test_extract_required_experience(self):
        parser = VacancyParser()
        text = "Требования: Опыт работы от 3 лет"
        years = parser._extract_required_experience(text)
        assert years == 3


class TestMatchScorer:
    def test_scorer_initialization(self):
        scorer = MatchScorer()
        assert scorer is not None
    
    def test_score_skills_match(self):
        scorer = MatchScorer()
        
        resume_data = {
            'skills': ['Python', 'Machine Learning', 'SQL']
        }
        vacancy_data = {
            'required_skills': ['Python', 'SQL', 'Docker']
        }
        
        score = scorer._score_skills(resume_data, vacancy_data)
        assert 0.6 <= score <= 0.7
    
    def test_score_experience_exact_match(self):
        scorer = MatchScorer()
        
        resume_data = {'experience_years': 5}
        vacancy_data = {'required_experience': 5}
        
        score = scorer._score_experience(resume_data, vacancy_data)
        assert score == 1.0
    
    def test_score_experience_more_than_required(self):
        scorer = MatchScorer()
        
        resume_data = {'experience_years': 7}
        vacancy_data = {'required_experience': 5}
        
        score = scorer._score_experience(resume_data, vacancy_data)
        assert score == 1.0
    
    def test_score_experience_less_than_required(self):
        scorer = MatchScorer()
        
        resume_data = {'experience_years': 3}
        vacancy_data = {'required_experience': 5}
        
        score = scorer._score_experience(resume_data, vacancy_data)
        assert score < 1.0
        assert score >= 0.3
    
    def test_calculate_overall_score(self):
        scorer = MatchScorer()
        
        resume_data = {
            'skills': ['Python', 'SQL'],
            'experience_years': 5,
            'education': 'Bachelor degree',
            'location': 'Remote'
        }
        
        vacancy_data = {
            'required_skills': ['Python', 'SQL'],
            'required_experience': 3,
            'requirements': 'Bachelor degree required',
            'location': 'Remote'
        }
        
        semantic_similarity = 0.8
        
        final_score, detailed_scores = scorer.calculate_score(
            resume_data, vacancy_data, semantic_similarity
        )
        
        assert 0 <= final_score <= 1
        assert 'skills' in detailed_scores
        assert 'experience' in detailed_scores
        assert 'final' in detailed_scores


if __name__ == '__main__':
    pytest.main([__file__])
