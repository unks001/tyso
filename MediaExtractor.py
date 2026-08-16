#!/usr/bin/env python3
"""
Extract WordPress media files and EXIF data
"""

import requests
import json
import re
from PIL import Image
from PIL.ExifTags import TAGS
import io

class MediaExtractor:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.media_files = []
        
    def extract_media_list(self):
        """Get list of all media files"""
        
        try:
            response = self.session.get(f"{self.base_url}/wp-json/wp/v2/media")
            if response.status_code == 200:
                media_data = response.json()
                
                for media in media_data:
                    media_info = {
                        'id': media.get('id'),
                        'title': media.get('title', {}).get('rendered', ''),
                        'source_url': media.get('source_url'),
                        'media_type': media.get('media_type'),
                        'mime_type': media.get('mime_type'),
                        'alt_text': media.get('alt_text', ''),
                        'caption': media.get('caption', {}).get('rendered', ''),
                        'description': media.get('description', {}).get('rendered', ''),
                    }
                    
                    self.media_files.append(media_info)
                    print(f"[+] Media: {media_info['title']} ({media_info['media_type']})")
                    
                    # Download and extract EXIF
                    if media_info['source_url']:
                        self.extract_exif(media_info['source_url'])
                        
            return self.media_files
            
        except Exception as e:
            print(f"[-] Error extracting media: {e}")
            return []
    
    def extract_exif(self, image_url):
        """Extract EXIF data from image"""
        
        try:
            response = self.session.get(image_url, timeout=5)
            if response.status_code == 200:
                image_data = io.BytesIO(response.content)
                
                try:
                    img = Image.open(image_data)
                    exifdata = img.getexif()
                    
                    if exifdata:
                        print(f"    [!] EXIF Data found in {image_url}")
                        for tag_id, value in exifdata.items():
                            tag = TAGS.get(tag_id, tag_id)
                            if tag in ['GPSInfo', 'Artist', 'Copyright', 'Make', 'Model', 'DateTime']:
                                print(f"      - {tag}: {value}")
                                
                except Exception as e:
                    pass
                    
        except Exception as e:
            pass

# Execute extraction
extractor = MediaExtractor("https://www.tysons.co.ke/properties")
media_files = extractor.extract_media_list()

print(f"\n[+] Total Media Files Found: {len(media_files)}")
