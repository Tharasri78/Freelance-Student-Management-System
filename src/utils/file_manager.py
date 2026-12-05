import os
import sys
import shutil
from pathlib import Path

# Institute Constants
INSTITUTE_NAME = "NEW PREMIER CNC TRAINING CENTRE"
INSTITUTE_ADDRESS = "19-A, Rathina Sabapathy Street, Saibaba Colony, Coimbatore - 641 038"
INSTITUTE_PHONE = "99424 33200 / 98432 33403"
INSTITUTE_EMAIL = "newpremiertc@gmail.com"
INSTITUTE_WEBSITE = "www.newpremiercnc.com"
INSTITUTE_TAGLINE = "Training since 2005"

def get_app_data_dir() -> Path:
    """
    Returns the persistent user-writable data directory (%LOCALAPPDATA%\\NewPremierCNC\\StudentData).
    Ensures safe operation without requiring admin or write privileges in Program Files.
    """
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        base_dir = Path(local_app_data) / "NewPremierCNC" / "StudentData"
    else:
        # Fallback to user home directory
        base_dir = Path.home() / "NewPremierCNC" / "StudentData"
    
    return base_dir

def get_asset_path(relative_path: str) -> str:
    """
    Get absolute path to bundled asset, working seamlessly in dev mode and PyInstaller .exe bundle.
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent.parent
    
    file_path = base_path / relative_path
    if not file_path.exists():
        # Try relative to current working dir
        cwd_path = Path.cwd() / relative_path
        if cwd_path.exists():
            return str(cwd_path)
    return str(file_path)

class FileManager:
    def __init__(self, custom_base_dir: str = None):
        if custom_base_dir:
            self.base_dir = Path(custom_base_dir)
        else:
            self.base_dir = get_app_data_dir()
        
        self.db_path = self.base_dir / "database.sqlite"
        self.photos_dir = self.base_dir / "photos"
        self.documents_dir = self.base_dir / "documents"
        self.certificates_dir = self.base_dir / "certificates"
        self.agreements_dir = self.base_dir / "agreements"
        self.backups_dir = self.base_dir / "backups"
        self.reports_dir = self.base_dir / "reports"
        
        self.ensure_directories()
        self.ensure_logo()

    def ensure_directories(self):
        """Creates StudentData directory structure if it doesn't exist."""
        for folder in [
            self.base_dir,
            self.photos_dir,
            self.documents_dir,
            self.certificates_dir,
            self.agreements_dir,
            self.backups_dir,
            self.reports_dir
        ]:
            folder.mkdir(parents=True, exist_ok=True)

    def ensure_logo(self):
        """Ensures a valid logo file is accessible in bundled assets or local app data."""
        self.logo_path = get_asset_path("assets/logo.png")

    def save_photo(self, source_path: str, student_id: str) -> str:
        """Copies uploaded student photo to StudentData/photos with standardized filename."""
        if not source_path or not os.path.exists(source_path):
            return ""
        
        ext = os.path.splitext(source_path)[1].lower()
        if not ext:
            ext = ".jpg"
        
        clean_id = student_id.replace("-", "_")
        dest_filename = f"photo_{clean_id}{ext}"
        dest_path = self.photos_dir / dest_filename
        
        try:
            shutil.copy2(source_path, dest_path)
            return str(dest_path)
        except Exception as e:
            print(f"Error saving photo: {e}")
            return source_path

    def save_document(self, source_path: str, student_id: str, doc_category: str) -> str:
        """Copies student document to StudentData/documents/ with unique filename for multi-file support."""
        if not source_path or not os.path.exists(source_path):
            return ""
        
        import time
        ext = os.path.splitext(source_path)[1].lower()
        if not ext:
            ext = ".pdf"
        clean_id = student_id.replace("-", "_")
        clean_cat = doc_category.replace(" ", "_").lower()
        orig_stem = "".join(c for c in Path(source_path).stem if c.isalnum() or c in ("_", "-")).lower()
        if not orig_stem:
            orig_stem = "file"
        timestamp = int(time.time() * 1000)
        dest_filename = f"doc_{clean_id}_{clean_cat}_{timestamp}_{orig_stem[:25]}{ext}"
        dest_path = self.documents_dir / dest_filename
        
        try:
            shutil.copy2(source_path, dest_path)
            return str(dest_path)
        except Exception as e:
            print(f"Error saving document: {e}")
            return source_path

    def save_certificate_copy(self, source_path: str, student_id: str) -> str:
        """Copies certificate file to StudentData/certificates/ with unique filename for multi-file support."""
        if not source_path or not os.path.exists(source_path):
            return ""
        
        import time
        ext = os.path.splitext(source_path)[1].lower()
        if not ext:
            ext = ".pdf"
        clean_id = student_id.replace("-", "_")
        orig_stem = "".join(c for c in Path(source_path).stem if c.isalnum() or c in ("_", "-")).lower()
        if not orig_stem:
            orig_stem = "cert"
        timestamp = int(time.time() * 1000)
        dest_filename = f"cert_{clean_id}_{timestamp}_{orig_stem[:25]}{ext}"
        dest_path = self.certificates_dir / dest_filename
        
        try:
            shutil.copy2(source_path, dest_path)
            return str(dest_path)
        except Exception as e:
            print(f"Error saving certificate copy: {e}")
            return source_path

    def save_agreement_copy(self, source_path: str, student_id: str, company_num: int) -> str:
        """Copies company placement agreement file to StudentData/agreements/."""
        if not source_path or not os.path.exists(source_path):
            return ""
        
        ext = os.path.splitext(source_path)[1].lower()
        clean_id = student_id.replace("-", "_")
        dest_filename = f"agreement_{clean_id}_company{company_num}{ext}"
        dest_path = self.agreements_dir / dest_filename
        
        try:
            shutil.copy2(source_path, dest_path)
            return str(dest_path)
        except Exception as e:
            print(f"Error saving agreement copy: {e}")
            return source_path
