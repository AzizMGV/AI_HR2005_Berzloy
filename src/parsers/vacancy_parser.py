import re
from typing import Dict, List, Optional
from .pdf_parser import PDFParser


SKILL_LEXICON = {
    "python","pandas","numpy","scikit-learn","sklearn","pytorch","tensorflow","keras",
    "deep learning","machine learning","ml","nlp","cv","computer vision","llm",
    "transformers","huggingface","xgboost","lightgbm","catboost","sql","airflow",
    "mlflow","docker","kubernetes","git","linux","pyspark","spark","databricks",
    "feature engineering","data analysis","statistics","probability","etl","mle",
    #если надо, то можно продолжить увеличивать скиллы
}
MUST_HAVE_MARKERS = {"обязательно","must have","required","требуется","необходимо","mandatory"}


class VacancyParser:
    def __init__(self):
        self.pdf_parser = PDFParser()
        

        self.section_patterns = {
            'company': r'(название компании|company name|компания)',
            'requirements': r'(требования|requirements|candidate requirements)',
            'responsibilities': r'(обязанности|responsibilities|duties|ожидания работодателя)',
            'skills': r'(навыки|skills|компетенции)',
            'location': r'(локация|location|город|city)',
        }
    
    def parse(self, pdf_path: str) -> Dict:
        text = self.pdf_parser.extract_text(pdf_path)
        

        vacancy_data = {
            'raw_text': text,
            'company_name': self._extract_company(text),
            'job_title': self._extract_job_title(text),
            'location': self._extract_location(text),
            'requirements': self._extract_section(text, 'requirements'),
            'responsibilities': self._extract_section(text, 'responsibilities'),
            'required_skills': self._extract_required_skills(text),
            'required_experience': self._extract_required_experience(text),
        }
        
        return vacancy_data
    
    def _extract_company(self, text: str) -> Optional[str]:
        patterns = [
            r'Название компании[:\s]+([^\n]+)',
            r'Company name[:\s]+([^\n]+)',
            r'Компания[:\s]+([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                company = match.group(1).strip()
                company = re.sub(r'\s*(и короткое описание|and brief description).*', '', company, flags=re.IGNORECASE)
                return company
        
        return None
    
    def _extract_job_title(self, text: str) -> Optional[str]:
        patterns = [
            r'Название вакансии[:\s]+([^\n]+)',
            r'Job title[:\s]+([^\n]+)',
            r'Position[:\s]+([^\n]+)',
            r'Вакансия[:\s]+([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_location(self, text: str) -> Optional[str]:
        patterns = [
            r'Локация[:\s]+([^\n]+)',
            r'Location[:\s]+([^\n]+)',
            r'Город[:\s]+([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                if 'remote' in location.lower() or 'удалённо' in location.lower():
                    return 'Remote'
                return location
        
        return None
    
    def _extract_required_experience(self, text: str) -> Optional[int]:
        patterns = [
            r'(?:опыт\s*работы|experience)\s*(?:от|from)?\s*(\d{1,2})\s*\+?\s*(?:лет|года?|years?)',
            r'(\d{1,2})\s*\+?\s*(?:лет|года?|years?)\b',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                years = int(match.group(1))
                return years
        
        return None
    
    def _extract_section(self, text: str, section_name: str) -> str:
        if section_name not in self.section_patterns:
            return ""
        
        pattern = self.section_patterns[section_name]
        
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            return ""
        
        start_pos = match.end()
        remaining_text = text[start_pos:]
        next_section_patterns = '|'.join(self.section_patterns.values())
        next_match = re.search(next_section_patterns, remaining_text, re.IGNORECASE)
        
        if next_match:
            section_text = remaining_text[:next_match.start()]
        else:
            section_text = remaining_text[:1500]
        
        return section_text.strip()
    
    def _extract_required_skills(self, text: str) -> List[str]:
        t = text.lower()
        t = re.sub(r'[\(\)\[\]]', ' ', t)
        parts = re.split(r'[\n\r;•\-–·]|/|,', t)
        skills = []
        for p in parts:
            s = p.strip()
            if not s:
                continue
            for kw in list(SKILL_LEXICON):
                if kw in s:
                    skills.append(kw)

        return sorted(set(skills))[:20]

    def _extract_must_have_skills(self, text: str) -> List[str]:
        t = text.lower()
        lines = re.split(r'[\n\r]', t)
        must = set()
        for line in lines:
            if any(m in line for m in MUST_HAVE_MARKERS):
                for kw in SKILL_LEXICON:
                    if kw in line:
                        must.add(kw)
        return sorted(must)


def parse_vacancy(pdf_path: str) -> Dict:
    parser = VacancyParser()
    return parser.parse(pdf_path)
