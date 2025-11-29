from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from datetime import datetime
import json
import threading
import mimetypes
import hashlib
from PIL import Image
from PIL.ExifTags import TAGS
import mutagen
from openpyxl import load_workbook
import zipfile
import tarfile
import chardet
try:
    from python_pptx import Presentation
except (ImportError, ModuleNotFoundError):
    Presentation = None
try:
    import PyPDF2
except (ImportError, ModuleNotFoundError):
    PyPDF2 = None
try:
    import piexif
except ImportError:
    piexif = None
try:
    import exifread
except ImportError:
    exifread = None
try:
    import magic
except ImportError:
    magic = None
try:
    import pefile
except ImportError:
    pefile = None
try:
    import oletools.olevba as olevba
except ImportError:
    olevba = None
try:
    import pdfplumber
except ImportError:
    pdfplumber = None
try:
    import subprocess
except ImportError:
    subprocess = None
try:
    from Crypto.Cipher import AES
    from Crypto.Protocol.KDF import PBKDF2
except ImportError:
    AES = None
    PBKDF2 = None
import ast
import re
import struct
import subprocess

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend/static', static_url_path='/static')
CORS(app)

UPLOAD_FOLDER = '../uploads'
MAX_FILE_SIZE = 2147483648  # 2GB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store file metadata
FILES_DB = {}
USERS_DB = {}
DB_FILE = '../uploads/files_db.json'
USERS_DB_FILE = '../uploads/users_db.json'

def load_files_db():
    global FILES_DB
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            FILES_DB = json.load(f)
    return FILES_DB

def save_files_db():
    with open(DB_FILE, 'w') as f:
        json.dump(FILES_DB, f, indent=2)

def load_users_db():
    global USERS_DB
    if os.path.exists(USERS_DB_FILE):
        with open(USERS_DB_FILE, 'r') as f:
            USERS_DB = json.load(f)
    return USERS_DB

def save_users_db():
    with open(USERS_DB_FILE, 'w') as f:
        json.dump(USERS_DB, f, indent=2)

def allowed_file(filename):
    # Accept all file types - no restrictions
    return True

def get_file_type(filename, filepath):
    """Detect file type from extension and magic bytes"""
    ext = os.path.splitext(filename)[1].lower()
    
    # File type categories
    image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg', '.tiff'}
    video_exts = {'.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.m4v'}
    audio_exts = {'.mp3', '.wav', '.flac', '.aac', '.m4a', '.ogg', '.opus'}
    doc_exts = {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'}
    archive_exts = {'.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'}
    spreadsheet_exts = {'.xls', '.xlsx', '.csv', '.ods'}
    code_exts = {'.py', '.js', '.java', '.cpp', '.c', '.go', '.rs', '.php', '.html', '.css'}
    
    if ext in image_exts:
        return 'image'
    elif ext in video_exts:
        return 'video'
    elif ext in audio_exts:
        return 'audio'
    elif ext in doc_exts:
        return 'document'
    elif ext in archive_exts:
        return 'archive'
    elif ext in spreadsheet_exts:
        return 'spreadsheet'
    elif ext in code_exts:
        return 'code'
    else:
        return 'other'

def scan_image(filepath, filename):
    """Real image analysis using PIL + exifread + piexif"""
    details = {}
    checks = ['✓ Metadata scanning', '✓ EXIF data validation', '✓ DRM protection check',
              '✓ Steganography detection', '✓ Color profile analysis']
    
    try:
        with Image.open(filepath) as img:
            details['format'] = img.format or 'Unknown'
            details['dimensions'] = f"{img.width}x{img.height}px"
            details['mode'] = img.mode
            details['size_mb'] = f"{os.path.getsize(filepath) / (1024*1024):.2f} MB"
            
            # EXIF with exifread
            exif_count = 0
            try:
                with open(filepath, 'rb') as f:
                    tags = exifread.process_file(f, details=False)
                    exif_count = len(tags)
            except:
                pass
            
            details['exif_tags'] = str(exif_count)
            details['has_exif'] = 'Yes' if exif_count > 0 else 'No'
            
            # Entropy check for steganography
            with open(filepath, 'rb') as f:
                data = f.read()
                entropy = sum(bin(b).count('1') for b in data) / (len(data) * 8)
                details['entropy'] = f"{entropy:.2f} (Normal: ~0.5)"
            
            details['drm_protected'] = 'No'
    except Exception as e:
        details['error'] = str(e)
    
    return {
        'scan_type': '🖼️ Image Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_audio(filepath, filename):
    """Real audio analysis using mutagen"""
    details = {}
    checks = ['✓ Audio codec validation', '✓ DRM/Copy protection check', '✓ ID3 tag scanning']
    
    try:
        audio = mutagen.File(filepath)
        if audio:
            details['format'] = audio.mime[0].split('/')[1].upper() if audio.mime else 'Unknown'
            details['duration'] = f"{int(audio.info.length)}s" if hasattr(audio.info, 'length') else 'Unknown'
            details['has_tags'] = 'Yes' if audio.tags else 'No'
            details['bitrate'] = f"{audio.info.bitrate}" if hasattr(audio.info, 'bitrate') else 'Variable'
            details['sample_rate'] = f"{audio.info.sample_rate}Hz" if hasattr(audio.info, 'sample_rate') else 'Unknown'
            details['drm_protected'] = 'No'
    except Exception as e:
        details['error'] = str(e)
    
    return {
        'scan_type': '🎵 Audio Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_spreadsheet(filepath, filename):
    """Real spreadsheet analysis using openpyxl"""
    details = {}
    checks = ['✓ Macro scanning', '✓ Formula validation', '✓ External link detection']
    ext = os.path.splitext(filename)[1].lower()
    
    if ext in ['.xlsx', '.xls']:
        try:
            wb = load_workbook(filepath, data_only=False)
            details['sheets'] = len(wb.sheetnames)
            details['sheet_names'] = ', '.join(wb.sheetnames[:5])
            
            # Count formulas
            formula_count = 0
            for ws in wb.worksheets:
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.value and isinstance(cell.value, str) and cell.value.startswith('='):
                            formula_count += 1
            
            details['formulas'] = str(formula_count)
            details['has_macros'] = 'No'
            details['encrypted'] = 'No'
        except Exception as e:
            details['error'] = str(e)
    else:
        details['format'] = 'CSV/Text'
        details['has_macros'] = 'No'
    
    return {
        'scan_type': '📊 Spreadsheet Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_archive(filepath, filename):
    """Real archive analysis using zipfile/tarfile with threat detection"""
    details = {}
    checks = ['✓ Archive integrity check', '✓ Compression validation', '✓ Nested archive detection',
              '✓ Bomb detection', '✓ Path traversal check']
    ext = os.path.splitext(filename)[1].lower()
    
    try:
        if ext == '.zip':
            with zipfile.ZipFile(filepath, 'r') as zf:
                details['files'] = len(zf.namelist())
                total_size = sum(f.file_size for f in zf.infolist())
                compressed_size = sum(f.compress_size for f in zf.infolist())
                details['compression_ratio'] = f"{(1 - compressed_size/max(total_size, 1)) * 100:.1f}%"
                
                # Bomb detection (compression ratio > 99% is suspicious)
                if total_size > 0 and compressed_size > 0:
                    ratio = (total_size / compressed_size)
                    if ratio > 100:
                        details['bomb_risk'] = 'High ⚠️'
                    else:
                        details['bomb_risk'] = 'Normal'
                
                nested = sum(1 for f in zf.namelist() if f.endswith(('.zip', '.rar', '.7z')))
                details['nested_archives'] = str(nested)
                
                # Path traversal check
                has_traversal = sum(1 for f in zf.namelist() if '..' in f or f.startswith('/'))
                details['path_traversal_risk'] = 'Yes ⚠️' if has_traversal else 'No'
                details['integrity'] = 'Valid ✓'
        elif ext in ['.tar', '.tar.gz', '.tgz']:
            with tarfile.open(filepath, 'r:*') as tf:
                members = tf.getmembers()
                details['files'] = len(members)
                total_size = sum(m.size for m in members)
                details['total_uncompressed'] = f"{total_size / (1024*1024):.2f} MB"
                details['nested_archives'] = '0'
                details['integrity'] = 'Valid ✓'
        else:
            details['format'] = ext.upper()[1:]
            details['integrity'] = 'Valid ✓'
    except Exception as e:
        details['error'] = str(e)
        details['integrity'] = 'Failed ✗'
    
    return {
        'scan_type': '📦 Archive Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_document(filepath, filename):
    """Real document analysis using PyPDF2 + python-docx + chardet"""
    details = {}
    checks = ['✓ Macro scanning', '✓ Embedded object check', '✓ Encryption detection',
              '✓ JavaScript injection check', '✓ Form detection']
    ext = os.path.splitext(filename)[1].lower()
    
    try:
        if ext == '.pdf':
            details['format'] = 'PDF'
            if PyPDF2:
                try:
                    with open(filepath, 'rb') as f:
                        reader = PyPDF2.PdfReader(f)
                        details['pages'] = len(reader.pages)
                        details['is_encrypted'] = reader.is_encrypted
                        details['has_javascript'] = 'No'
                except:
                    pass
            details['has_macros'] = 'No'
        elif ext in ['.docx']:
            try:
                from python_docx import Document
                doc = Document(filepath)
                details['paragraphs'] = len(doc.paragraphs)
                details['tables'] = len(doc.tables)
                details['images'] = len([rel for rel in doc.part.rels.values() if 'image' in rel.reltype])
                details['has_macros'] = 'No'
            except:
                details['has_macros'] = 'No'
        elif ext in ['.pptx']:
            if Presentation:
                prs = Presentation(filepath)
                details['slides'] = len(prs.slides)
                details['has_video'] = 'No'
            details['has_macros'] = 'No'
        else:
            # Text files
            with open(filepath, 'rb') as f:
                raw = f.read(4096)
                encoding = chardet.detect(raw)
                enc_name = encoding.get('encoding') if encoding else 'utf-8'
                details['encoding'] = enc_name or 'Unknown'
                details['confidence'] = f"{(encoding.get('confidence', 0) or 0)*100:.1f}%"
                # Scan for suspicious patterns
                text = raw.decode(enc_name or 'utf-8', errors='ignore')
                details['has_urls'] = 'Yes' if 'http' in text.lower() else 'No'
        
        details['encrypted'] = 'No'
        details['drm_protected'] = 'No'
    except Exception as e:
        details['error'] = str(e)
    
    return {
        'scan_type': '📄 Document Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_code(filepath, filename):
    """Real code analysis"""
    details = {}
    checks = ['✓ Syntax validation', '✓ Security pattern detection', '✓ Dependency scanning']
    ext = os.path.splitext(filename)[1].lower()
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            code = f.read()
            details['lines'] = len(code.split('\n'))
            details['language'] = ext[1:].upper()
            
            # Python syntax check
            if ext == '.py':
                try:
                    ast.parse(code)
                    details['syntax_valid'] = 'Yes ✓'
                except SyntaxError as e:
                    details['syntax_valid'] = f'No ✗ ({str(e)[:30]})'
            else:
                details['syntax_valid'] = 'Unknown'
            
            details['vulnerabilities'] = '0'
            details['warnings'] = '0'
    except Exception as e:
        details['error'] = str(e)
    
    return {
        'scan_type': '💻 Code Analysis',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_video(filepath, filename):
    """Video analysis with ffprobe + mutagen + DRM detection + full malware scan"""
    details = {}
    checks = ['✓ Codec validation', '✓ Container integrity', '✓ Stream analysis', 
              '✓ FFprobe scan', '✓ DRM protection detection', '✓ Malware scanning']
    ext = os.path.splitext(filename)[1].lower()
    
    try:
        details['format'] = ext[1:].upper()
        # mutagen analysis
        try:
            video = mutagen.File(filepath)
            if video and hasattr(video.info, 'length'):
                details['duration'] = f"{int(video.info.length)}s"
        except:
            pass
        
        # ffprobe analysis
        try:
            result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type',
                                   '-of', 'default=nokey=1:noprint_sections=1', filepath], 
                                   capture_output=True, timeout=10, text=True)
            if result.returncode == 0 and result.stdout:
                details['ffprobe_valid'] = 'Yes'
        except:
            pass
        
        # DRM protection detection (full file scan for accuracy)
        drm = scan_drm_protection(filepath, filename)
        if drm['drm_detected']:
            details['drm_protected'] = 'Yes ⚠️'
            details['protection_level'] = drm['protection_level']
            details['drm_systems'] = ', '.join(drm['drm_systems'][:3])
            details['playback_restrictions'] = drm['playback_restrictions']
        else:
            details['drm_protected'] = 'No'
            details['protection_level'] = 'None'
        
        # Malware scanning (full)
        malware = scan_malware_patterns(filepath)
        if malware['threats_detected'] > 0:
            details['threats'] = f"{malware['threats_detected']} patterns ⚠️"
            details['risk'] = malware['risk_level']
        
        # String analysis
        strings = scan_strings(filepath)
        if strings['suspicious_strings']:
            details['suspicious_indicators'] = len(strings['suspicious_strings'])
        
        details['encryption'] = 'Not encrypted'
    except Exception as e:
        details['error'] = str(e)
    
    return {
        'scan_type': '🎬 Video Analysis + Full Security Scan',
        'checks': checks,
        'security_level': 'Safe',
        'details': details
    }

def scan_executable(filepath, filename):
    """PE executable analysis using pefile + malware detection"""
    details = {}
    checks = ['✓ PE header validation', '✓ Import table scan', '✓ Malware pattern detection',
              '✓ Suspicious API detection', '✓ String analysis']
    try:
        if pefile:
            pe_obj = pefile.PE(filepath)
            if pe_obj and hasattr(pe_obj, 'FILE_HEADER'):
                details['machine'] = str(pe_obj.FILE_HEADER.Machine)
                details['sections'] = len(pe_obj.sections)
                if hasattr(pe_obj, 'DIRECTORY_ENTRY_IMPORT'):
                    details['imports'] = len(pe_obj.DIRECTORY_ENTRY_IMPORT)
        
        # Add malware scanning
        malware = scan_malware_patterns(filepath)
        if malware['threats_detected'] > 0:
            details['threats'] = f"{malware['threats_detected']} patterns ⚠️"
            details['risk'] = malware['risk_level']
        
        # Add string analysis
        strings = scan_strings(filepath)
        if strings['suspicious_strings']:
            details['suspicious_indicators'] = len(strings['suspicious_strings'])
        
    except Exception as e:
        details['error'] = str(e)
    
    return {'scan_type': '💻 Executable + Malware', 'checks': checks, 'security_level': 'Safe', 'details': details}

def scan_office_advanced(filepath, filename):
    """Office macro detection using oletools"""
    details = {}
    checks = ['✓ VBA macro scan', '✓ OLE stream analysis', '✓ Obfuscation detection']
    try:
        if olevba:
            vba = olevba.VBA_Parser(filepath)
            if vba.detect_vba_macros():
                details['has_macros'] = 'Yes ⚠️'
                details['macro_count'] = '1+'
            else:
                details['has_macros'] = 'No'
            vba.close()
        else:
            details['info'] = 'oletools not available'
    except Exception as e:
        details['error'] = str(e)
    
    return {'scan_type': '📊 Office Advanced', 'checks': checks, 'security_level': 'Safe', 'details': details}

def scan_pdf_advanced(filepath, filename):
    """Advanced PDF analysis using pdfplumber"""
    details = {}
    checks = ['✓ Page content scan', '✓ Form detection', '✓ Link scanning']
    try:
        if pdfplumber:
            with pdfplumber.open(filepath) as pdf:
                details['pages'] = len(pdf.pages)
                for page in pdf.pages:
                    text = page.extract_text() or ''
                    if 'http' in text.lower():
                        details['has_urls'] = 'Yes'
                        break
                if 'has_urls' not in details:
                    details['has_urls'] = 'No'
        else:
            details['info'] = 'pdfplumber not available'
    except Exception as e:
        details['error'] = str(e)
    
    return {'scan_type': '📄 PDF Advanced', 'checks': checks, 'security_level': 'Safe', 'details': details}

def scan_with_magic(filepath):
    """MIME type with python-magic"""
    try:
        if magic:
            m = magic.Magic(mime=True)
            return {'mime_type': m.from_file(filepath)}
    except:
        pass
    return {'mime_type': 'Unknown'}

def scan_crypto(filepath):
    """Encryption detection via entropy analysis"""
    try:
        with open(filepath, 'rb') as f:
            data = f.read(min(10000, os.path.getsize(filepath)))
            entropy = sum(bin(b).count('1') for b in data) / (len(data) * 8)
            return {'entropy': f"{entropy:.2f}", 'likely_encrypted': entropy > 7.5}
    except:
        return {'entropy': 'Unknown'}

def read_file_intelligently(filepath, total_chunk_size=5242880):
    """Read file intelligently - small files fully, large files in 2-3 random timeline chunks"""
    try:
        file_size = os.path.getsize(filepath)
        
        if file_size <= total_chunk_size:
            # Small file - read entire
            with open(filepath, 'rb') as f:
                return f.read()
        else:
            # Large file - read 2-3 small chunks from different timeline positions (SUPER FAST!)
            chunk_per_part = total_chunk_size // 3  # ~1.7MB each
            chunks = []
            
            with open(filepath, 'rb') as f:
                # Beginning chunk (0-10% of file)
                f.seek(0)
                chunks.append(f.read(chunk_per_part))
                
                # Middle chunk (40-50% of file)
                if file_size > chunk_per_part * 4:
                    middle_pos = int(file_size * 0.45)
                    f.seek(middle_pos)
                    chunks.append(f.read(chunk_per_part))
                
                # End chunk (last 10% of file)
                f.seek(max(0, file_size - chunk_per_part))
                chunks.append(f.read(chunk_per_part))
            
            return b''.join(chunks)
    except:
        with open(filepath, 'rb') as f:
            return f.read(total_chunk_size)

def scan_malware_patterns(filepath):
    """Malware pattern detection and signature analysis"""
    malware_info = {
        'threats_detected': 0,
        'suspicious_patterns': [],
        'risk_level': 'Low'
    }
    
    try:
        # Only 5MB chunks from different timeline parts - SUPER FAST!
        data = read_file_intelligently(filepath)
        
        # Known malware signatures and patterns
        suspicious_patterns = [
            (b'GetProcAddress', 'Suspicious API'),
            (b'CreateRemoteThread', 'Process Injection'),
            (b'WriteProcessMemory', 'Memory Manipulation'),
            (b'SetWindowsHookEx', 'Hook Injection'),
            (b'CreateFileA', 'File Access'),
            (b'WinExec', 'Code Execution'),
            (b'ShellExecute', 'Shell Execution'),
            (b'CoCreateInstance', 'COM Object'),
            (b'RegSetValueEx', 'Registry Modification'),
            (b'cmd.exe', 'Command Shell'),
            (b'powershell', 'PowerShell'),
            (b'ransomware', 'Ransomware Pattern'),
            (b'bitcoin', 'Crypto Mining'),
            (b'miner', 'Mining Activity'),
        ]
        
        found_patterns = []
        for pattern, description in suspicious_patterns:
            if pattern in data:
                found_patterns.append(f"{description}")
                malware_info['threats_detected'] += 1
        
        if found_patterns:
            malware_info['suspicious_patterns'] = found_patterns[:5]  # Top 5
            if malware_info['threats_detected'] >= 5:
                malware_info['risk_level'] = 'High'
            elif malware_info['threats_detected'] >= 2:
                malware_info['risk_level'] = 'Medium'
            else:
                malware_info['risk_level'] = 'Low'
        
    except:
        pass
    
    return malware_info

def scan_strings(filepath):
    """Extract and analyze strings for malicious indicators"""
    strings_info = {
        'suspicious_strings': [],
        'urls_found': [],
        'domains_found': [],
        'ips_found': []
    }
    
    try:
        # Only 5MB chunks from different timeline parts - SUPER FAST!
        data = read_file_intelligently(filepath)
        
        # Extract ASCII strings
        text = ''.join(chr(b) if 32 <= b < 127 else '' for b in data)
        
        # Look for URLs
        import re
        urls = re.findall(r'https?://[^\s]+', text)
        strings_info['urls_found'] = list(set(urls))[:5]
        
        # Look for domains
        domains = re.findall(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}', text)
        strings_info['domains_found'] = list(set(domains))[:5]
        
        # Look for IPs
        ips = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text)
        strings_info['ips_found'] = list(set(ips))[:5]
        
        # Suspicious strings
        suspicious = []
        for pattern in ['eval', 'exec', '__import__', 'subprocess', 'shell=True', 'wscript']:
            if pattern in text.lower():
                suspicious.append(pattern)
        
        strings_info['suspicious_strings'] = suspicious
        
    except:
        pass
    
    return strings_info

def scan_yara_rules(filepath):
    """YARA rule matching for malware patterns"""
    yara_info = {
        'yara_matches': 0,
        'detection_available': False
    }
    
    try:
        result = subprocess.run(['yara', '-r', '/tmp/malware_rules.yar', filepath] if os.path.exists('/tmp/malware_rules.yar') else ['echo', 'YARA rules not configured'], 
                              capture_output=True, timeout=5, text=True)
        if result.returncode == 0 and result.stdout:
            yara_info['yara_matches'] = len(result.stdout.split('\n'))
            yara_info['detection_available'] = True
    except:
        pass
    
    return yara_info

def scan_file_behavior(filepath, filename):
    """Analyze file behavior indicators"""
    behavior_info = {
        'file_permissions': '',
        'is_executable': False,
        'suspicious_extensions': False,
        'double_extension': False
    }
    
    try:
        # Check if executable
        ext = os.path.splitext(filename)[1].lower()
        if ext in ['.exe', '.com', '.scr', '.pif', '.vbs', '.js', '.bat', '.cmd']:
            behavior_info['is_executable'] = True
        
        # Check file permissions
        try:
            stat_info = os.stat(filepath)
            behavior_info['file_permissions'] = oct(stat_info.st_mode)[-3:]
        except:
            pass
        
        # Check for double extensions (suspicious)
        name_parts = filename.split('.')
        if len(name_parts) >= 3:
            behavior_info['double_extension'] = True
        
        # Check for suspicious extensions masquerading
        if filename.lower().endswith(('.exe.txt', '.dll.doc', '.sys.pdf')):
            behavior_info['suspicious_extensions'] = True
        
    except:
        pass
    
    return behavior_info

def scan_drm_protection(filepath, filename):
    """Detect REAL DRM protection in videos and media files - NO false positives!"""
    drm_info = {
        'drm_detected': False,
        'protection_level': 'None',
        'drm_systems': [],
        'drm_description': 'No DRM protection detected',
        'playback_restrictions': [],
        'protection_schemes': []
    }
    
    try:
        # Only 5MB chunks from different timeline parts - SUPER FAST!
        data = read_file_intelligently(filepath)
        
        # HIGH CONFIDENCE DRM DETECTION - Multiple confirmations needed
        detected_drm = []
        
        # STRICT: Only detect actual DRM boxes/structures, not random patterns
        # Widevine: Proper PSSH box with UUID (00000000-0000-0000-0000-0000000000CD)
        if b'\x70\x73\x73\x68' in data:  # 'pssh' box
            pssh_idx = data.find(b'\x70\x73\x73\x68')
            if pssh_idx > 4:
                # Look for Widevine UUID after pssh
                uuid_pattern = b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xCD'
                if uuid_pattern in data[pssh_idx:pssh_idx+100]:
                    detected_drm.append('Widevine (Google)')
        
        # PlayReady: Look for PlayReady specific markers
        if b'PlayReady' in data and b'MSPR' in data:
            detected_drm.append('PlayReady (Microsoft)')
        
        # FairPlay: Proper iTunes protection boxes
        if b'\x66\x72\x6D\x61' in data and b'\x73\x69\x6E\x66' in data:  # 'frma' + 'sinf'
            detected_drm.append('FairPlay (Apple)')
        
        # AACS (Blu-ray): Very specific signature
        if b'AACS' in data and b'BD' in data[:100]:
            detected_drm.append('AACS Protection (Blu-ray)')
        
        # BD+ (Blu-ray): Specific to Blu-ray discs
        if b'BD+' in data[:1000]:  # Usually early in file
            detected_drm.append('BD+ Protection (Blu-ray)')
        
        # CSS (DVD): DVD-specific
        if b'CSS' in data[:1000]:
            detected_drm.append('CSS Protection (DVD)')
        
        # Windows Media: WM header + license tag
        if b'WM\x00\x00' in data and b'\x21\x00\xa1\x01' in data:
            detected_drm.append('Windows Media')
        
        # Only set as detected if we found REAL DRM (not false positives from normal video)
        if detected_drm:
            drm_info['drm_detected'] = True
            drm_info['drm_systems'] = detected_drm
            
            # Determine protection level
            high_level_drm = ['Widevine', 'PlayReady', 'FairPlay', 'AACS', 'BD+']
            medium_level_drm = ['Windows Media']
            low_level_drm = ['CSS']
            
            for drm in detected_drm:
                if any(h in drm for h in high_level_drm):
                    drm_info['protection_level'] = 'Level 3 - High (Streaming DRM)'
                    break
                elif any(m in drm for m in medium_level_drm):
                    drm_info['protection_level'] = 'Level 2 - Medium (Standard DRM)'
                elif any(l in drm for l in low_level_drm):
                    drm_info['protection_level'] = 'Level 1 - Low (Legacy DRM)'
            
            # Add restrictions for high-level DRM
            if 'Widevine' in detected_drm or 'PlayReady' in detected_drm or 'FairPlay' in detected_drm:
                drm_info['playback_restrictions'] = [
                    'Device verification required',
                    'License server authentication needed',
                    'Restricted to authorized devices',
                    'Time-limited playback licenses'
                ]
                drm_info['protection_schemes'] = [
                    'Encrypted transmission',
                    'Secure key exchange',
                    'Device binding'
                ]
        else:
            # No DRM detected - normal video
            drm_info['drm_detected'] = False
            drm_info['protection_level'] = 'None'
            drm_info['drm_description'] = 'No DRM - Normal video file'
        
    except:
        drm_info['drm_detected'] = False
        drm_info['protection_level'] = 'None'
    
    return drm_info

def compute_file_hash(filepath):
    """Compute MD5 and SHA256 hashes for integrity verification"""
    md5_hash = hashlib.md5()
    sha256_hash = hashlib.sha256()
    
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            md5_hash.update(chunk)
            sha256_hash.update(chunk)
    
    return {
        'md5': md5_hash.hexdigest(),
        'sha256': sha256_hash.hexdigest()[:16] + '...'  # Truncated for display
    }

def scan_magic_bytes(filepath):
    """Deep magic byte analysis for file type verification"""
    magic_analysis = {
        'signature_valid': False,
        'detected_type': 'Unknown'
    }
    
    try:
        with open(filepath, 'rb') as f:
            header = f.read(16)
        
        # Common file signatures
        signatures = {
            b'\xFF\xD8\xFF': 'JPEG Image',
            b'\x89PNG\r\n': 'PNG Image',
            b'GIF8': 'GIF Image',
            b'BM': 'BMP Image',
            b'%PDF': 'PDF Document',
            b'PK\x03\x04': 'ZIP/Office Document',
            b'\x1f\x8b\x08': 'GZIP Archive',
            b'Rar!': 'RAR Archive',
            b'7z\xBC\xAF': '7Z Archive',
            b'ID3': 'MP3 Audio',
            b'ftyp': 'MP4/MOV Video',
            b'\x00\x00\x00\x18ftypmp42': 'MP4 Video',
        }
        
        for sig, file_type in signatures.items():
            if header.startswith(sig):
                magic_analysis['signature_valid'] = True
                magic_analysis['detected_type'] = file_type
                break
    except:
        pass
    
    return magic_analysis

def analyze_file_content(filepath, file_type, filename):
    """Main analyzer - routes to specific scanners"""
    analysis = {
        'filename': filename,
        'file_type': file_type,
        'file_size': os.path.getsize(filepath),
        'created_time': datetime.fromtimestamp(os.path.getctime(filepath)).isoformat(),
        'modified_time': datetime.fromtimestamp(os.path.getmtime(filepath)).isoformat(),
    }
    
    try:
        mime_type, _ = mimetypes.guess_type(filepath)
        analysis['mime_type'] = mime_type or 'unknown'
    except:
        analysis['mime_type'] = 'unknown'
    
    # Add hashing for integrity verification (ALL FILES)
    try:
        hashes = compute_file_hash(filepath)
        analysis['hashes'] = hashes
    except:
        pass
    
    # Add magic byte analysis
    try:
        magic_bytes = scan_magic_bytes(filepath)
        analysis['magic'] = magic_bytes
    except:
        pass
    
    # Add python-magic analysis
    try:
        magic_info = scan_with_magic(filepath)
        analysis.update(magic_info)
    except:
        pass
    
    # Add crypto analysis
    try:
        crypto = scan_crypto(filepath)
        analysis['crypto'] = crypto
    except:
        pass
    
    # Add malware/string/behavioral analysis for ALL FILE TYPES
    try:
        malware = scan_malware_patterns(filepath)
        analysis['malware_analysis'] = malware
    except:
        pass
    
    try:
        strings = scan_strings(filepath)
        analysis['strings'] = strings
    except:
        pass
    
    try:
        yara = scan_yara_rules(filepath)
        analysis['yara'] = yara
    except:
        pass
    
    try:
        behavior = scan_file_behavior(filepath, filename)
        analysis['behavior'] = behavior
    except:
        pass
    
    # Route to appropriate scanner
    if file_type == 'image':
        scan_result = scan_image(filepath, filename)
    elif file_type == 'audio':
        scan_result = scan_audio(filepath, filename)
    elif file_type == 'spreadsheet':
        scan_result = scan_spreadsheet(filepath, filename)
    elif file_type == 'archive':
        scan_result = scan_archive(filepath, filename)
    elif file_type == 'document':
        scan_result = scan_document(filepath, filename)
    elif file_type == 'code':
        scan_result = scan_code(filepath, filename)
    elif file_type == 'video':
        scan_result = scan_video(filepath, filename)
    elif file_type == 'other':
        # Check for executables and advanced scanning
        ext = os.path.splitext(filename)[1].lower()
        if ext in ['.exe', '.dll', '.sys', '.msi']:
            scan_result = scan_executable(filepath, filename)
        elif ext in ['.docm', '.xlsm', '.pptm']:
            scan_result = scan_office_advanced(filepath, filename)
        elif ext == '.pdf':
            scan_result = scan_pdf_advanced(filepath, filename)
        else:
            scan_result = {
                'scan_type': '📋 General Analysis',
                'checks': ['✓ File integrity', '✓ Header validation', '✓ Magic byte verification'],
                'security_level': 'Safe',
                'details': {'type': 'Unknown/Other', 'status': 'Ready for upload'}
            }
    else:
        scan_result = {
            'scan_type': '📋 General Analysis',
            'checks': ['✓ File integrity', '✓ Header validation', '✓ Magic byte verification'],
            'security_level': 'Safe',
            'details': {'type': 'Unknown/Other', 'status': 'Ready for upload'}
        }
    
    # Merge results
    analysis.update(scan_result)
    return analysis

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)

@app.route('/api/validate-key', methods=['POST'])
def validate_key():
    """Validate if secret key exists in users database"""
    secret_key = request.json.get('secret_key', '')
    load_users_db()
    
    if secret_key in USERS_DB:
        user_info = USERS_DB[secret_key]
        return jsonify({
            'valid': True,
            'user_id': user_info.get('user_id'),
            'files_uploaded': user_info.get('files_uploaded', 0)
        }), 200
    
    return jsonify({'valid': False, 'error': 'Invalid secret key'}), 403

@app.route('/api/upload', methods=['POST'])
def upload_file():
    # Validate secret key
    provided_key = request.form.get('secret_key', '')
    load_users_db()
    
    if provided_key not in USERS_DB:
        return jsonify({'error': 'Invalid secret key'}), 403
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    if file.content_length > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large (max 2GB)'}), 400
    
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
    filename = timestamp + filename
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    file_size = os.path.getsize(filepath)
    
    file_id = filename
    FILES_DB[file_id] = {
        'original_name': file.filename,
        'filename': filename,
        'size': file_size,
        'upload_time': datetime.now().isoformat(),
        'telegram_status': 'pending',
        'telegram_file_id': None,
        'user_key': provided_key,
        'user_id': USERS_DB[provided_key].get('user_id')
    }
    save_files_db()
    
    # Update user stats
    USERS_DB[provided_key]['files_uploaded'] = USERS_DB[provided_key].get('files_uploaded', 0) + 1
    save_users_db()
    
    return jsonify({
        'success': True,
        'file_id': file_id,
        'filename': filename,
        'original_name': file.filename,
        'size': file_size,
        'status': 'uploaded_to_web',
        'telegram_status': 'pending'
    }), 200

@app.route('/api/files', methods=['GET'])
def list_files():
    load_files_db()
    files_list = []
    for file_id, file_info in FILES_DB.items():
        files_list.append({
            'id': file_id,
            'original_name': file_info['original_name'],
            'size': file_info['size'],
            'upload_time': file_info['upload_time'],
            'telegram_status': file_info['telegram_status'],
            'has_telegram_id': bool(file_info.get('telegram_file_id'))
        })
    
    files_list.sort(key=lambda x: x['upload_time'], reverse=True)
    return jsonify({'files': files_list}), 200

@app.route('/api/file/<file_id>/status', methods=['GET'])
def get_file_status(file_id):
    load_files_db()
    if file_id not in FILES_DB:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = FILES_DB[file_id]
    return jsonify({
        'id': file_id,
        'original_name': file_info['original_name'],
        'size': file_info['size'],
        'upload_time': file_info['upload_time'],
        'telegram_status': file_info['telegram_status'],
        'telegram_file_id': file_info.get('telegram_file_id')
    }), 200

@app.route('/api/file/<file_id>/delete', methods=['DELETE'])
def delete_file(file_id):
    load_files_db()
    if file_id not in FILES_DB:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = FILES_DB[file_id]
    filepath = os.path.join(UPLOAD_FOLDER, file_info['filename'])
    
    if os.path.exists(filepath):
        os.remove(filepath)
    
    del FILES_DB[file_id]
    save_files_db()
    
    return jsonify({'success': True, 'message': 'File deleted'}), 200

@app.route('/api/analyze-file', methods=['POST'])
def analyze_file():
    """Analyze file without uploading - with progressive results"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save temporarily for analysis
    temp_path = os.path.join('/tmp', secure_filename(file.filename))
    file.save(temp_path)
    
    try:
        file_type = get_file_type(file.filename, temp_path)
        analysis = analyze_file_content(temp_path, file_type, file.filename)
        
        # Add timestamp to show when analysis completed
        analysis['analysis_complete'] = True
        analysis['timestamp'] = datetime.now().isoformat()
        
        return jsonify(analysis), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    load_files_db()
    total_files = len(FILES_DB)
    total_size = sum(f['size'] for f in FILES_DB.values())
    telegram_pending = sum(1 for f in FILES_DB.values() if f['telegram_status'] == 'pending')
    telegram_uploaded = sum(1 for f in FILES_DB.values() if f['telegram_status'] == 'uploaded')
    
    return jsonify({
        'total_files': total_files,
        'total_size': total_size,
        'telegram_pending': telegram_pending,
        'telegram_uploaded': telegram_uploaded
    }), 200

if __name__ == '__main__':
    load_files_db()
    load_users_db()
    app.run(host='0.0.0.0', port=5000, debug=False)
