"""
Local File Handler for Smart Civic Issue Reporting System
Handles file uploads, storage, and retrieval without AWS dependencies
"""
import os
import uuid
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
import aiofiles
from fastapi import UploadFile, HTTPException
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalFileHandler:
    """Local file storage handler (AWS-free)"""
    
    def __init__(self, base_upload_dir: str = "uploads"):
        """
        Initialize the local file handler
        
        Args:
            base_upload_dir: Base directory for file uploads
        """
        self.base_upload_dir = Path(base_upload_dir)
        self.base_upload_dir.mkdir(exist_ok=True)
        
        # Create subdirectories for different file types
        self.subdirs = {
            'images': self.base_upload_dir / 'images',
            'audio': self.base_upload_dir / 'audio', 
            'videos': self.base_upload_dir / 'videos',
            'documents': self.base_upload_dir / 'documents'
        }
        
        for subdir in self.subdirs.values():
            subdir.mkdir(exist_ok=True)
    
    def _get_file_type(self, filename: str) -> str:
        """Determine file type based on extension"""
        extension = Path(filename).suffix.lower()
        
        image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        audio_exts = {'.mp3', '.wav', '.ogg', '.m4a', '.flac'}
        video_exts = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
        
        if extension in image_exts:
            return 'images'
        elif extension in audio_exts:
            return 'audio'
        elif extension in video_exts:
            return 'videos'
        else:
            return 'documents'
    
    def _generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename to prevent conflicts"""
        file_ext = Path(original_filename).suffix
        unique_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{timestamp}_{unique_id}{file_ext}"
    
    async def upload_file(self, file: UploadFile, user_id: int = None) -> Dict[str, str]:
        """
        Upload file to local storage
        
        Args:
            file: FastAPI UploadFile object
            user_id: Optional user ID for organization
            
        Returns:
            Dictionary with file information
        """
        try:
            # Validate file
            if not file.filename:
                raise HTTPException(status_code=400, detail="No filename provided")
            
            # Determine file type and target directory
            file_type = self._get_file_type(file.filename)
            target_dir = self.subdirs[file_type]
            
            # Add user subdirectory if user_id provided
            if user_id:
                target_dir = target_dir / str(user_id)
                target_dir.mkdir(exist_ok=True)
            
            # Generate unique filename
            unique_filename = self._generate_unique_filename(file.filename)
            file_path = target_dir / unique_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            # Prepare response
            file_info = {
                'filename': unique_filename,
                'original_filename': file.filename,
                'file_path': str(file_path),
                'file_type': file_type,
                'file_size': len(content),
                'upload_time': datetime.now().isoformat(),
                'user_id': user_id
            }
            
            logger.info(f"File uploaded successfully: {unique_filename}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    async def get_file(self, file_path: str) -> bytes:
        """
        Retrieve file content
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as bytes
        """
        try:
            full_path = Path(file_path)
            
            if not full_path.exists():
                raise HTTPException(status_code=404, detail="File not found")
            
            async with aiofiles.open(full_path, 'rb') as f:
                content = await f.read()
            
            return content
            
        except Exception as e:
            logger.error(f"Error retrieving file: {e}")
            raise HTTPException(status_code=500, detail=f"File retrieval failed: {str(e)}")
    
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete file from storage
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if successful
        """
        try:
            full_path = Path(file_path)
            
            if full_path.exists():
                full_path.unlink()
                logger.info(f"File deleted: {file_path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {file_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            raise HTTPException(status_code=500, detail=f"File deletion failed: {str(e)}")
    
    def list_files(self, file_type: str = None, user_id: int = None) -> List[Dict[str, str]]:
        """
        List files in storage
        
        Args:
            file_type: Optional filter by file type
            user_id: Optional filter by user
            
        Returns:
            List of file information
        """
        try:
            files = []
            
            # Determine search directories
            if file_type and file_type in self.subdirs:
                search_dirs = [self.subdirs[file_type]]
            else:
                search_dirs = list(self.subdirs.values())
            
            # Search for files
            for search_dir in search_dirs:
                if user_id:
                    user_dir = search_dir / str(user_id)
                    if user_dir.exists():
                        search_paths = [user_dir]
                    else:
                        search_paths = []
                else:
                    search_paths = [search_dir]
                
                for search_path in search_paths:
                    for file_path in search_path.rglob('*'):
                        if file_path.is_file():
                            stat = file_path.stat()
                            files.append({
                                'filename': file_path.name,
                                'file_path': str(file_path),
                                'file_type': self._get_file_type(file_path.name),
                                'file_size': stat.st_size,
                                'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat()
                            })
            
            return files
            
        except Exception as e:
            logger.error(f"Error listing files: {e}")
            return []
    
    def get_storage_stats(self) -> Dict[str, any]:
        """Get storage usage statistics"""
        try:
            stats = {
                'total_files': 0,
                'total_size': 0,
                'by_type': {}
            }
            
            for file_type, subdir in self.subdirs.items():
                type_stats = {
                    'count': 0,
                    'size': 0
                }
                
                for file_path in subdir.rglob('*'):
                    if file_path.is_file():
                        file_size = file_path.stat().st_size
                        type_stats['count'] += 1
                        type_stats['size'] += file_size
                        stats['total_files'] += 1
                        stats['total_size'] += file_size
                
                stats['by_type'][file_type] = type_stats
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting storage stats: {e}")
            return {}


# Global file handler instance
file_handler = LocalFileHandler()

def get_file_handler() -> LocalFileHandler:
    """Get the global file handler instance"""
    return file_handler


# Helper functions for backwards compatibility
async def upload_images(files: List[UploadFile], user_id: int = None) -> List[Dict[str, str]]:
    """Upload multiple images"""
    handler = get_file_handler()
    results = []
    for file in files:
        result = await handler.upload_file(file, user_id)
        results.append(result)
    return results


async def upload_single_file(file: UploadFile, user_id: int = None) -> Dict[str, str]:
    """Upload a single file"""
    handler = get_file_handler()
    return await handler.upload_file(file, user_id)
