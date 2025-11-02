import argparse
from pathlib import Path

from src.matching.hybrid_matcher import match_resume_vacancy


def main():
    parser = argparse.ArgumentParser(
        description="Resume Matcher - Match resumes with job descriptions"
    )
    
    parser.add_argument(
        "--mode",
        choices=["ui", "cli"],
        default="ui",
        help="Run mode: ui (Gradio interface) or cli (command line)"
    )
    
    parser.add_argument(
        "--resume",
        type=str,
        help="Path to resume PDF file (for CLI mode)"
    )
    
    parser.add_argument(
        "--vacancy",
        type=str,
        help="Path to vacancy PDF file (for CLI mode)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "ui":
        print("Starting Gradio interface...")
        from src.api.gradio_app import main as gradio_main
        gradio_main()
    
    elif args.mode == "cli":
        if not args.resume or not args.vacancy:
            print("Error: Both --resume and --vacancy are required for CLI mode")
            parser.print_help()
            return
        
        resume_path = Path(args.resume)
        vacancy_path = Path(args.vacancy)
        
        if not resume_path.exists():
            print(f"Error: Resume file not found: {resume_path}")
            return
        
        if not vacancy_path.exists():
            print(f"Error: Vacancy file not found: {vacancy_path}")
            return
        
        print(f"\nProcessing:")
        print(f"  Resume: {resume_path}")
        print(f"  Vacancy: {vacancy_path}\n")
        result = match_resume_vacancy(str(resume_path), str(vacancy_path))
        print(f"MATCH SCORE: {result['score']:.2f}")
        print("\nDETAILED SCORES:")
        for key, value in result['detailed_scores'].items():
            if key != 'final':
                print(f"  {key.capitalize()}: {value:.2%}")
        
        print(result['explanation'])


if __name__ == "__main__":
    main()
