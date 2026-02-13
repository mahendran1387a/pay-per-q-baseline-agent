import json
import csv
import os
from pathlib import Path
from fpdf import FPDF
from docx import Document
from datetime import datetime

def export_baseline(baseline_json: str, technology_name: str) -> dict:
    """
    Generates CSV, PDF, and Word reports from the security baseline JSON.
    
    Args:
        baseline_json (str): The structured JSON string returned by the supporting agent.
        technology_name (str): The name of the technology (used for filenames).
        
    Returns:
        dict: Status and absolute paths to the generated files.
    """
    try:
        data = json.loads(baseline_json)
        # Handle cases where the model might wrap the JSON in markdown blocks
        if isinstance(data, str):
            data = json.loads(data)
    except Exception as e:
        return {"status": "error", "message": f"Failed to parse baseline JSON: {str(e)}"}

    # Create exports directory if it doesn't exist
    # We save to the project root's 'exports' folder
    project_root = Path(__file__).resolve().parent.parent
    export_dir = project_root / "exports"
    export_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join([c if c.isalnum() else "_" for c in technology_name])
    base_filename = f"{safe_name}_baseline_{timestamp}"

    results = {"status": "success", "files": {}}

    # Flatten baseline for CSV and report content
    flat_controls = []
    baseline_data = data.get("baseline", {})
    for category, controls in baseline_data.items():
        if not isinstance(controls, list):
            continue
        for ctrl in controls:
            flat_controls.append({
                "Category": category.upper(),
                "Control Name": ctrl.get("control_name", "N/A"),
                "Control Statement": ctrl.get("control_statement", "N/A"),
                "Rationale": ctrl.get("rationale", "N/A"),
                "Implementation": ctrl.get("implementation", "N/A")
            })

    # 1. Generate CSV
    csv_path = export_dir / f"{base_filename}.csv"
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["Category", "Control Name", "Control Statement", "Rationale", "Implementation"])
        writer.writeheader()
        writer.writerows(flat_controls)
    results["files"]["csv"] = str(csv_path.absolute())

    # 2. Generate PDF
    pdf_path = export_dir / f"{base_filename}.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"Security Baseline: {data.get('technology', technology_name)}", ln=True, align='C')
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')
    pdf.ln(10)

    for ctrl in flat_controls:
        # Check for page break
        if pdf.get_y() > 250:
            pdf.add_page()
            
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, f"[{ctrl['Category']}] {ctrl['Control Name']}", ln=True)
        
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 8, "Control Statement:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, ctrl['Control Statement'])
        pdf.ln(2)
        
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 8, "Rationale:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, ctrl['Rationale'])
        pdf.ln(2)
        
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 8, "Implementation Guide:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, ctrl['Implementation'])
        pdf.ln(5)
        
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

    pdf.output(str(pdf_path))
    results["files"]["pdf"] = str(pdf_path.absolute())

    # 3. Generate Word Document
    doc_path = export_dir / f"{base_filename}.docx"
    doc = Document()
    doc.add_heading(f"Security Baseline: {data.get('technology', technology_name)}", 0)
    doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    for ctrl in flat_controls:
        doc.add_heading(f"[{ctrl['Category']}] {ctrl['Control Name']}", level=1)
        doc.add_heading("Control Statement", level=2)
        doc.add_paragraph(ctrl['Control Statement'])
        doc.add_heading("Rationale", level=2)
        doc.add_paragraph(ctrl['Rationale'])
        doc.add_heading("Implementation Guide", level=2)
        doc.add_paragraph(ctrl['Implementation'])
        doc.add_paragraph("_" * 40)

    doc.save(str(doc_path))
    results["files"]["word"] = str(doc_path.absolute())

    return results
