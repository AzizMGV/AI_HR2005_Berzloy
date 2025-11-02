import json
from pathlib import Path
from typing import List, Dict
import argparse
from tqdm import tqdm
from src.matching.hybrid_matcher import match_resume_vacancy


def process_batch(
    resume_dir: str,
    vacancy_dir: str,
    output_file: str = "batch_results.json"
) -> List[Dict]:
    resume_path = Path(resume_dir)
    vacancy_path = Path(vacancy_dir)
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume directory not found: {resume_dir}")
    
    if not vacancy_path.exists():
        raise FileNotFoundError(f"Vacancy directory not found: {vacancy_dir}")
    
    resumes = list(resume_path.glob("*.pdf"))
    vacancies = list(vacancy_path.glob("*.pdf"))
    print(f"Found {len(resumes)} resumes and {len(vacancies)} vacancies")
    
    if not resumes:
        print("No resume PDFs found")
        return []
    
    if not vacancies:
        print("No vacancy PDFs found")
        return []

    all_results = []
    total_combinations = len(resumes) * len(vacancies)
    
    print(f"Processing {total_combinations} combinations...")
    
    with tqdm(total=total_combinations, desc="Processing") as pbar:
        for vacancy in vacancies:
            vacancy_results = {
                'vacancy_file': vacancy.name,
                'vacancy_path': str(vacancy),
                'matches': []
            }
            
            for resume in resumes:
                try:
                    result = match_resume_vacancy(str(resume), str(vacancy))
                    
                    match_result = {
                        'resume_file': resume.name,
                        'resume_path': str(resume),
                        'score': result['score'],
                        'detailed_scores': result['detailed_scores'],
                        'explanation': result['explanation']
                    }
                    
                    vacancy_results['matches'].append(match_result)
                    
                except Exception as e:
                    print(f"\nError processing {resume.name} with {vacancy.name}: {e}")
                
                pbar.update(1)
            
            vacancy_results['matches'].sort(key=lambda x: x['score'], reverse=True)
            all_results.append(vacancy_results)

    output_path = Path(output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to {output_path}")
    
    for vacancy_result in all_results:
        print(f"\nVacancy: {vacancy_result['vacancy_file']}")
        print(f"Top 3 matches:")
        
        for i, match in enumerate(vacancy_result['matches'][:3], 1):
            print(f"  {i}. {match['resume_file']}: {match['score']:.3f}")
    
    return all_results


def process_vacancy_with_resumes(
    vacancy_file: str,
    resume_dir: str,
    output_file: str = "results.json"
) -> List[Dict]:
    vacancy_path = Path(vacancy_file)
    resume_path = Path(resume_dir)
    if not vacancy_path.exists():
        raise FileNotFoundError(f"Vacancy file not found: {vacancy_file}")
    
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume directory not found: {resume_dir}")
    
    resumes = list(resume_path.glob("*.pdf"))
    
    if not resumes:
        print("No resume PDFs found")
        return []
    
    print(f"Matching {len(resumes)} resumes with {vacancy_path.name}")
    results = []
    
    for resume in tqdm(resumes, desc="Processing resumes"):
        try:
            result = match_resume_vacancy(str(resume), str(vacancy_path))
            
            match_result = {
                'resume_file': resume.name,
                'resume_path': str(resume),
                'score': result['score'],
                'detailed_scores': result['detailed_scores'],
                'resume_data': result['resume_data'],
                'explanation': result['explanation']
            }
            
            results.append(match_result)
            
        except Exception as e:
            print(f"Error processing {resume.name}: {e}")

    results.sort(key=lambda x: x['score'], reverse=True)
    output_path = Path(output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to {output_path}")
    
    for i, match in enumerate(results[:10], 1):
        print(f"{i}. {match['resume_file']}: {match['score']:.3f}")
        if match['resume_data'].get('name'):
            print(f"   Name: {match['resume_data']['name']}")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Batch process resumes and vacancies"
    )
    
    parser.add_argument(
        "--mode",
        choices=["one-to-many", "many-to-many"],
        default="one-to-many",
        help="Processing mode"
    )
    
    parser.add_argument(
        "--vacancy",
        type=str,
        help="Path to vacancy PDF (for one-to-many mode)"
    )
    
    parser.add_argument(
        "--resumes",
        type=str,
        required=True,
        help="Directory containing resume PDFs"
    )
    
    parser.add_argument(
        "--vacancies",
        type=str,
        help="Directory containing vacancy PDFs (for many-to-many mode)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="batch_results.json",
        help="Output JSON file"
    )
    
    args = parser.parse_args()
    
    if args.mode == "one-to-many":
        if not args.vacancy:
            print("Error: --vacancy is required for one-to-many mode")
            return
        
        process_vacancy_with_resumes(
            args.vacancy,
            args.resumes,
            args.output
        )
    
    elif args.mode == "many-to-many":
        if not args.vacancies:
            print("Error: --vacancies is required for many-to-many mode")
            return
        
        process_batch(
            args.resumes,
            args.vacancies,
            args.output
        )


if __name__ == "__main__":
    main()
