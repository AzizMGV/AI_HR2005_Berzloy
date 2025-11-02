import json
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np

from src.matching.hybrid_matcher import match_resume_vacancy


def calculate_ndcg(relevance_scores: List[float], predicted_scores: List[float], k: int = None) -> float:
    if not relevance_scores or not predicted_scores:
        return 0.0
    
    if len(relevance_scores) != len(predicted_scores):
        raise ValueError("Relevance and predicted scores must have same length")

    sorted_indices = np.argsort(predicted_scores)[::-1]
    
    if k is not None:
        sorted_indices = sorted_indices[:k]
    
    sorted_relevance = [relevance_scores[i] for i in sorted_indices]

    dcg = 0.0
    for i, rel in enumerate(sorted_relevance):
        dcg += rel / np.log2(i + 2)

    ideal_relevance = sorted(relevance_scores, reverse=True)
    if k is not None:
        ideal_relevance = ideal_relevance[:k]
    
    idcg = 0.0
    for i, rel in enumerate(ideal_relevance):
        idcg += rel / np.log2(i + 2)

    if idcg == 0:
        return 0.0
    
    ndcg = dcg / idcg
    return ndcg


def load_test_data(test_data_path: str) -> List[Dict]:
    with open(test_data_path, 'r') as f:
        test_data = json.load(f)
    
    return test_data


def evaluate_on_test_set(test_data_path: str) -> Dict:
    print("загрузка теста")
    test_cases = load_test_data(test_data_path)
    
    print(f"Found {len(test_cases)} test cases")
    
    ndcg_scores = []
    ndcg_at_3_scores = []
    ndcg_at_5_scores = []
    
    for i, test_case in enumerate(test_cases):
        print(f"\nProcessing test case {i+1}/{len(test_cases)}")
        
        vacancy_path = test_case['vacancy']
        resumes = test_case['resumes']
        relevance_scores = [r['relevance'] for r in resumes]

        predicted_scores = []
        for resume in resumes:
            try:
                result = match_resume_vacancy(resume['path'], vacancy_path)
                predicted_scores.append(result['score'])
                print(f"  {Path(resume['path']).name}: {result['score']:.3f} (true: {resume['relevance']:.3f})")
            except Exception as e:
                print(f"  Error processing {resume['path']}: {e}")
                predicted_scores.append(0.0)
        
        ndcg = calculate_ndcg(relevance_scores, predicted_scores)
        ndcg_at_3 = calculate_ndcg(relevance_scores, predicted_scores, k=3)
        ndcg_at_5 = calculate_ndcg(relevance_scores, predicted_scores, k=5)
        
        print(f"  NDCG: {ndcg:.4f}, NDCG@3: {ndcg_at_3:.4f}, NDCG@5: {ndcg_at_5:.4f}")
        
        ndcg_scores.append(ndcg)
        ndcg_at_3_scores.append(ndcg_at_3)
        ndcg_at_5_scores.append(ndcg_at_5)

    results = {
        'avg_ndcg': np.mean(ndcg_scores),
        'avg_ndcg_at_3': np.mean(ndcg_at_3_scores),
        'avg_ndcg_at_5': np.mean(ndcg_at_5_scores),
        'std_ndcg': np.std(ndcg_scores),
        'num_test_cases': len(test_cases)
    }
    
    return results


def main():
    test_data_path = "data/test_set.json"
    
    if not Path(test_data_path).exists():
        print(f"TEST данных нет в {test_data_path}")
        
        example_data = [
            {
                "vacancy": "data/raw/vacancies/Vacancy1.pdf",
                "resumes": [
                    {"path": "data/raw/resumes/Resume1.pdf", "relevance": 1.0},
                    {"path": "data/raw/resumes/Resume2.pdf", "relevance": 0.7},
                    {"path": "data/raw/resumes/Resume3.pdf", "relevance": 0.3}
                ]
            }
        ]
        
        with open(test_data_path, 'w') as f:
            json.dump(example_data, f, indent=2)
        
        print(f"Example test data saved to {test_data_path}")
        return
    
    print("START model eval\n")
    
    results = evaluate_on_test_set(test_data_path)
    print(f"\n NUM test case: {results['num_test_cases']}")
    print(f"AVG NDCG: {results['avg_ndcg']:.4f} (±{results['std_ndcg']:.4f})")
    print(f"AVG NDCG@3: {results['avg_ndcg_at_3']:.4f}")
    print(f"AVG NDCG@5: {results['avg_ndcg_at_5']:.4f}")

    results_path = "data/evaluation_results.json"
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to {results_path}")


if __name__ == "__main__":
    main()
