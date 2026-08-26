from PIL import Image, ExifTags

class ImageMetadataExtractor:
    @staticmethod
    def _convert_to_degrees(value):
        """Helper function to convert the GPS coordinates stored in EXIF to degrees in float format"""
        try:
            d = float(value[0])
            m = float(value[1])
            s = float(value[2])
            return d + (m / 60.0) + (s / 3600.0)
        except Exception:
            return None

    @staticmethod
    def extract(file_path: str) -> dict:
        """
        Extracts EXIF, Camera hardware info, Creation timestamps, GPS, Software tags.
        Note: Missing EXIF does NOT automatically imply tampering (often stripped by messaging apps).
        """
        metadata = {
            "has_exif": False,
            "camera_make": None,
            "camera_model": None,
            "datetime_original": None,
            "software_editor": None,
            "gps_coordinates": None,
            "color_space": None,
            "orientation": None,
            "raw_tags": {}
        }
        
        try:
            with Image.open(file_path) as img:
                exif_data = img.getexif()
                if not exif_data:
                    return metadata
                    
                metadata["has_exif"] = True
                
                # Extract main EXIF tags
                for tag_id, value in exif_data.items():
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    if tag_name == "Make":
                        metadata["camera_make"] = str(value).strip()
                    elif tag_name == "Model":
                        metadata["camera_model"] = str(value).strip()
                    elif tag_name == "DateTime" or tag_name == "DateTimeOriginal":
                        metadata["datetime_original"] = str(value).strip()
                    elif tag_name == "Software":
                        metadata["software_editor"] = str(value).strip()
                    elif tag_name == "Orientation":
                        metadata["orientation"] = int(value) if isinstance(value, (int, float)) else str(value)

                # Extract GPS if present in EXIF IFD
                try:
                    for ifd_id in ExifTags.IFD:
                        try:
                            ifd_data = exif_data.get_ifd(ifd_id)
                            if ifd_id.name == 'GPSInfo' and ifd_data:
                                gps_info = {}
                                for t_id, val in ifd_data.items():
                                    t_name = ExifTags.GPSTAGS.get(t_id, str(t_id))
                                    gps_info[t_name] = val
                                    
                                if 'GPSLatitude' in gps_info and 'GPSLatitudeRef' in gps_info:
                                    lat = ImageMetadataExtractor._convert_to_degrees(gps_info['GPSLatitude'])
                                    if gps_info['GPSLatitudeRef'] == 'S' and lat:
                                        lat = -lat
                                    lon = ImageMetadataExtractor._convert_to_degrees(gps_info['GPSLongitude'])
                                    if gps_info.get('GPSLongitudeRef') == 'W' and lon:
                                        lon = -lon
                                    if lat is not None and lon is not None:
                                        metadata["gps_coordinates"] = {"latitude": lat, "longitude": lon}
                            elif ifd_id.name == 'Exif' and ifd_data:
                                for t_id, val in ifd_data.items():
                                    t_name = ExifTags.TAGS.get(t_id, str(t_id))
                                    if t_name == "DateTimeOriginal" and not metadata["datetime_original"]:
                                        metadata["datetime_original"] = str(val).strip()
                        except Exception:
                            continue
                except Exception:
                    pass

        except Exception as e:
            metadata["extraction_note"] = f"Partial metadata extraction: {str(e)}"
            
        return metadata
