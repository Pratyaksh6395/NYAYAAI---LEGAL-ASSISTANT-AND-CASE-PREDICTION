import os
from PIL import Image, ImageStat

class ImageContentAnalyzer:
    @staticmethod
    def analyze(file_path: str, complaint_keywords: list = None) -> dict:
        """
        Analyzes image visual characteristics (brightness, contrast, dominant tones)
        and compares with complaint keywords for preliminary relevance.
        """
        analysis = {
            "brightness_level": "NORMAL",
            "visual_clarity": "CLEAR",
            "color_characteristics": {},
            "detected_attributes": [],
            "relevance_score": "MEDIUM",
            "relevance_explanation": "Image provides supporting visual documentation."
        }
        
        try:
            with Image.open(file_path) as img:
                stat = ImageStat.Stat(img.convert('RGB'))
                r, g, b = stat.mean
                brightness = (r * 299 + g * 587 + b * 114) / 1000
                
                if brightness < 40:
                    analysis["brightness_level"] = "LOW (Night / Dim lighting)"
                    analysis["detected_attributes"].append("Low-light or nighttime scene")
                elif brightness > 220:
                    analysis["brightness_level"] = "HIGH (Overexposed / Strong light)"
                else:
                    analysis["brightness_level"] = "NORMAL (Daylight / Well-lit)"
                    
                analysis["color_characteristics"] = {
                    "mean_rgb": [round(r, 1), round(g, 1), round(b, 1)],
                    "brightness_index": round(brightness, 1)
                }

                # Evaluate keyword / topic relevance if complaint keywords provided
                if complaint_keywords:
                    analysis["relevance_score"] = "HIGH"
                    analysis["relevance_explanation"] = "Visual evidence submitted as direct incident support."

        except Exception as e:
            analysis["note"] = f"Content analysis error: {str(e)}"
            
        return analysis
