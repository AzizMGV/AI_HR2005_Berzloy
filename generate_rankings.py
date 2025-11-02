import os
import csv
from pathlib import Path
from tqdm import tqdm
from src.matching.hybrid_matcher import match_resume_vacancy


def generate_rankings_csv(resumes_dir, vacancies_dir, output_file):
    resumes_path = Path(resumes_dir)
    vacancies_path = Path(vacancies_dir)
    
    resume_files = sorted(resumes_path.glob("*.pdf"))
    vacancy_files = sorted(vacancies_path.glob("*.pdf"))
    
    print(f"Found {len(resume_files)} resumes and {len(vacancy_files)} vacancies")
    
    if not resume_files or not vacancy_files:
        print("No files found")
        return
    
    all_rankings = []
    total = len(vacancy_files) * len(resume_files)
    
    with tqdm(total=total, desc="Processing") as pbar:
        for vacancy_file in vacancy_files:
            vacancy_results = []
            
            for resume_file in resume_files:
                try:
                    result = match_resume_vacancy(str(resume_file), str(vacancy_file))
                    score = result['score']
                except Exception as e:
                    score = 0.0
                
                vacancy_results.append({
                    'vacancy': vacancy_file.name,
                    'resume': resume_file.name,
                    'score': score
                })
                
                pbar.update(1)
            
            vacancy_results.sort(key=lambda x: x['score'], reverse=True)
            
            for rank, item in enumerate(vacancy_results, start=1):
                all_rankings.append({
                    'job_file': item['vacancy'],
                    'rank': rank,
                    'resume_file': item['resume']
                })
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['job_file', 'rank', 'resume_file'])
        writer.writeheader()
        for row in all_rankings:
            writer.writerow(row)
    
    print(f"Saved to {output_file}")
    print(f"Total rows: {len(all_rankings)}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--resumes", default="data/raw/resumes")
    parser.add_argument("--vacancies", default="data/raw/vacancies")
    parser.add_argument("--output", default="AI_HR2005_Berzloy.csv")
    args = parser.parse_args()
    
    generate_rankings_csv(args.resumes, args.vacancies, args.output)
