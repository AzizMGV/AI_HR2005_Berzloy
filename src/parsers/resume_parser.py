import re
from typing import Dict, List, Optional

from .pdf_parser import PDFParser


class ResumeParser:
    def __init__(self):
        self.pdf_parser = PDFParser()
        
        self.section_patterns = {
            'experience': r'(опыт работы|professional experience|work experience|employment history)',
            'education': r'(образование|education|уровень образования)',
            'skills': r'(навыки|skills|компетенции|professional skills)',
            'contact': r'(контакт|contact|email|phone|телефон)'
        }
    
    def parse(self, pdf_path: str) -> Dict:
        text = self.pdf_parser.extract_text(pdf_path)
        
        resume_data = {
            'raw_text': text,
            'name': self._extract_name(text),
            'desired_position': self._extract_position(text),
            'contact': self._extract_contact(text),
            'experience_years': self._extract_experience_years(text),
            'experience_text': self._extract_section(text, 'experience'),
            'education': self._extract_section(text, 'education'),
            'skills': self._extract_skills(text),
            'location': self._extract_location(text),
        }
        
        return resume_data
    
    def _extract_name(self, text: str) -> Optional[str]:
        patterns = [
            r'ФИО:\s*([А-Яа-яЁё\s]+)',
            r'Имя:\s*([А-Яа-яЁё\s]+)',
            r'Name:\s*([A-Za-z\s]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        first_line = text.split('\n')[0].strip()
        if len(first_line) < 50 and len(first_line.split()) <= 4:
            return first_line
        
        return None
    
    def _extract_position(self, text: str) -> Optional[str]:
        patterns = [
            r'Желаемая позиция:\s*([^\n]+)',
            r'Desired position:\s*([^\n]+)',
            r'Position:\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_contact(self, text: str) -> Dict[str, str]:
        contact = {}
        
        # Email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            contact['email'] = email_match.group(0)
        
        # Phone
        phone_match = re.search(r'\+?\d[\d\s\(\)-]{8,}\d', text)
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        return contact
    
    def _extract_experience_years(self, text: str) -> Optional[int]:
        patterns = [
            r'(?:более|свыше|over|approximately|about|~)?\s*(\d{1,2})\s*\+?\s*(?:лет|года?|years?)\s*(?:опыта|experience)?',
            r'опыт[а-я\s]*:\s*(\d{1,2})',
            r'experience\s*:\s*(\d{1,2})',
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
            section_text = remaining_text[:1000]
        
        return section_text.strip()
    
    def _extract_skills(self, text: str) -> List[str]:
        skills_section = self._extract_section(text, 'skills')
        
        if not skills_section:
            return []
        
        skills = re.split(r'[,;•\n]', skills_section)
        
        cleaned_skills = []
        for skill in skills:
            skill = skill.strip()
            if 2 < len(skill) < 50:
                cleaned_skills.append(skill)
        
        return cleaned_skills[:20]
    
    def _extract_location(self, text: str) -> Optional[str]:
        patterns = [
            r'Локация:\s*([^\n]+)',
            r'Location:\s*([^\n]+)',
            r'Город:\s*([^\n]+)',
            r'City:\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None


def parse_resume(pdf_path: str) -> Dict:
    parser = ResumeParser()
    return parser.parse(pdf_path)
