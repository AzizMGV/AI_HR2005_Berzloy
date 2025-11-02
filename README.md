# Resume Matcher System

Automated system for matching resumes with job descriptions using NLP and machine learning.

Developed during AI Hackathon 2025.

## Installation

```bash
conda create -n resume-matcher python=3.12 -y
conda activate resume-matcher
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Quick Start

```bash
python main.py
```

Then open http://localhost:7860 in your browser.

## How It Works

1. Parse resume and job description PDFs  
2. Extract information: skills, experience, education  
3. Encode texts using sentence-transformers  
4. Combine rule-based and semantic similarity scores  
5. Rank resumes by final score

## Scoring Weights

Configured in `config.yaml`:

```yaml
scoring:
  weights:
    skills: 0.55
    experience: 0.20
    education: 0.10
    location: 0.05
    semantic: 0.10
```

## Generate Rankings

```bash
python generate_rankings.py   --resumes data/raw/resumes   --vacancies data/raw/vacancies   --output results.csv
```

Example output:

```csv
job_file,rank,resume_file
Vacancy1.pdf,1,Resume5.pdf
Vacancy1.pdf,2,Resume12.pdf
```

## Models Used

- all-MiniLM-L6-v2 — English embeddings  
- paraphrase-multilingual-MiniLM-L12-v2 — multilingual embeddings  
- Automatic language detection for mixed inputs

## Структура проекта

1. `main.py` – точка входа приложения, инициализирует интерфейс и логику сопоставления резюме с вакансиями.

2. `api/` – содержит FastAPI и Gradio приложения.  
   - `fastapi_app.py` – REST API для получения совпадений между резюме и вакансиями.  
   - `gradio_app.py` – графический интерфейс для локального запуска.

3. `src/` – основная логика проекта.  
   - `parsers/` – парсинг PDF-файлов резюме и вакансий.  
   - `models/` – модели для генерации эмбеддингов.  
   - `scoring/` – функции для подсчёта совпадений и итогового рейтинга.  
   - `matching/` – объединение правил и семантического сравнения.  
   - `utils/` – вспомогательные функции и обработка конфигурации.

4. `configs/` – настройки проекта, включая `config.yaml` с весами метрик и параметрами моделей.

5. `data/` – входные данные и примеры PDF-файлов.  
   - `data/raw/resumes/` – резюме.  
   - `data/raw/vacancies/` – вакансии.

6. `scripts/` – вспомогательные скрипты, например `generate_rankings.py` для формирования CSV с итоговыми рейтингами.

7. `models_cache/` – кешированные модели sentence-transformers для ускорения загрузки.

8. `tests/` – базовые юнит-тесты для проверки корректности функций парсинга и подсчёта.

9. `Dockerfile` – конфигурация контейнера приложения.  
10. `docker-compose.yml` – сборка и запуск проекта в Docker.  
11. `Makefile` – команды для быстрого запуска и сборки.  
12. `requirements.txt` – зависимости проекта.  
13. `README.md` – описание проекта и инструкция по установке.

## API Example

Run API:

```bash
uvicorn src.api.fastapi_app:app --host 0.0.0.0 --port 8000
```

Request:

```bash
curl -X POST "http://localhost:8000/api/match"   -F "resume=@resume.pdf"   -F "vacancy=@vacancy.pdf"
```

## Requirements

- Python 3.12+
- 500 MB RAM
- Works on Windows, macOS, Ubuntu

## License

MIT
