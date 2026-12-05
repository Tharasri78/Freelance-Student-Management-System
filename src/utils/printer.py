import os
import sys
import time
import subprocess

def print_pdf_file(pdf_path: str, parent_widget=None) -> tuple[bool, str]:
    """
    Sends the PDF file to the standard Windows printer dialog or system printer.
    If direct Windows 'print' verb fails (e.g. no default printer or shell association),
    falls back to opening the PDF in default viewer with instructions for printing.
    Returns (success: bool, message: str).
    """
    if not pdf_path or not os.path.exists(pdf_path):
        return False, "PDF file does not exist on disk."

    # Pause briefly to ensure OS filesystem handles are fully flushed
    time.sleep(0.3)

    if sys.platform == 'win32':
        abs_path = os.path.abspath(pdf_path)
        try:
            # Trigger standard Windows shell print verb
            os.startfile(abs_path, "print")
            return True, "Print job sent to Windows printer spooler."
        except Exception as pe:
            # If print verb fails (e.g. WinError 1155 / PermissionError / No default printer), fallback to open
            try:
                os.startfile(abs_path, "open")
                return True, "Master Record PDF opened in default viewer for printing. Please press Ctrl+P to print."
            except Exception as ve:
                return False, f"Could not print or open PDF: {ve}"
    else:
        try:
            subprocess.run(["lp", pdf_path], check=True)
            return True, "Print job sent to system printer."
        except Exception as e:
            return False, f"Printing failed: {e}"
