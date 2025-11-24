import pandas as pd
import os
from typing import List, Dict, Any
from app.core.config import settings

def export_to_excel(data: List[Dict[str, Any]], filename: str) -> str:
    """Export data to Excel file"""
    df = pd.DataFrame(data)
    filepath = os.path.join(settings.EXPORT_DIR, filename)
    df.to_excel(filepath, index=False)
    return filepath

def export_to_pdf(data: Dict[str, Any], filename: str) -> str:
    """Export data to PDF file (simplified - in real implementation use reportlab)"""
    # This is a placeholder - real implementation would use reportlab or similar
    filepath = os.path.join(settings.EXPORT_DIR, filename)
    
    with open(filepath, 'w') as f:
        f.write("PDF Export\n")
        f.write("==========\n\n")
        for key, value in data.items():
            f.write(f"{key}: {value}\n")
    
    return filepath