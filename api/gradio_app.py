import os
import tempfile
from pathlib import Path

import gradio as gr

from ..matching.hybrid_matcher import match_resume_vacancy
from ..utils.config import CONFIG


def process_match(resume_file, vacancy_file):
    if resume_file is None or vacancy_file is None:
        return 0.0, "Please upload both resume and vacancy files.", ""
    
    try:
        resume_path = resume_file.name if hasattr(resume_file, 'name') else resume_file
        vacancy_path = vacancy_file.name if hasattr(vacancy_file, 'name') else vacancy_file

        result = match_resume_vacancy(resume_path, vacancy_path)
        
        score = result['score']
        explanation = result['explanation']
        detailed_info = format_detailed_info(result)
        
        return score, explanation, detailed_info
        
    except Exception as e:
        error_msg = f"Error processing files: {str(e)}"
        print(error_msg)
        return 0.0, error_msg, ""


def format_detailed_info(result):
    """Format detailed information for display."""
    lines = []
    
    resume_info = result.get('resume_data', {})
    if resume_info.get('name'):
        lines.append(f"Candidate: {resume_info['name']}")
    if resume_info.get('position'):
        lines.append(f"Desired Position: {resume_info['position']}")
    if resume_info.get('experience_years'):
        lines.append(f"Experience: {resume_info['experience_years']} years")
    
    lines.append("")
    
    vacancy_info = result.get('vacancy_data', {})
    if vacancy_info.get('company'):
        lines.append(f"Company: {vacancy_info['company']}")
    if vacancy_info.get('title'):
        lines.append(f"Position: {vacancy_info['title']}")
    if vacancy_info.get('required_experience'):
        lines.append(f"Required Experience: {vacancy_info['required_experience']}+ years")
    
    lines.append("")
    lines.append("Score Breakdown:")
    
    detailed_scores = result.get('detailed_scores', {})
    for key, value in detailed_scores.items():
        if key != 'final':
            lines.append(f"  {key.capitalize()}: {value:.2%}")
    
    return "\n".join(lines)


def create_interface():
    custom_css = """
    .gradio-container {
        font-family: 'Arial', sans-serif;
    }
    .output-class {
        font-size: 16px;
    }
    """

    with gr.Blocks(css=custom_css, title="Resume Matcher") as demo:
        gr.Markdown(
            """
            # Stream 1 (advanced): Automated Resume Matching System for Job Descriptions
            
            Загрузите CV кондидата (Upload Resume (PDF)) и описание вашей вакансии(Upload Job Description(PDF)), чтобы узнать, насколько хорошо они совпадают.
            Система анализирует скиллы, опыт, образование и т.д.
            """
        )
        
        with gr.Row():
            with gr.Column():
                resume_input = gr.File(
                    label="Upload Resume (PDF)",
                    file_types=[".pdf"],
                    type="filepath"
                )
                
            with gr.Column():
                vacancy_input = gr.File(
                    label="Upload Job Description (PDF)",
                    file_types=[".pdf"],
                    type="filepath"
                )
        
        match_button = gr.Button("Calculate Match Score", variant="primary", size="lg")
        
        gr.Markdown("---")
        
        with gr.Row():
            with gr.Column(scale=1):
                score_output = gr.Number(
                    label="Match Score",
                    precision=2,
                    interactive=False
                )
            
            with gr.Column(scale=2):
                detailed_output = gr.Textbox(
                    label="Candidate & Job Info",
                    lines=10,
                    interactive=False
                )
        
        explanation_output = gr.Textbox(
            label="Detailed Explanation",
            lines=12,
            interactive=False
        )

        match_button.click(
            fn=process_match,
            inputs=[resume_input, vacancy_input],
            outputs=[score_output, explanation_output, detailed_output]
        )
        
        gr.Markdown(
            """
            ---
            ### P.S. ДЛЯ HRов как использовать:
            1. Загрузите PDF-файл резюме
            2. Загрузите PDF-файл с описанием вакансии
            3. Нажмите «Calculate Match Score»
            4. Ознакомьтесь с результатом и объяснением
            
            **Интерпретация оценки:**
            - 0.85 и выше — Отличное совпадение
            - 0.70–0.85 — Хорошее совпадение
            - 0.50–0.70 — Приемлемое совпадение
            - Ниже 0.50 — Слабое совпадение
            """
        )
    
    return demo


def main():
    demo = create_interface()
    demo.launch(
        server_name=CONFIG['gradio']['server_name'],
        server_port=CONFIG['gradio']['server_port'],
        share=CONFIG['gradio']['share'],
        debug=CONFIG['gradio']['debug']
    )


if __name__ == "__main__":
    main()
