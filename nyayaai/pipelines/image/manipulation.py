import os
import io
from PIL import Image, ImageChops, ImageEnhance, ImageStat

class ImageManipulationDetector:
    KNOWN_EDITORS = [
        'photoshop', 'gimp', 'canva', 'picsart', 'snapseed', 
        'lightroom', 'pixlr', 'corel', 'affinity', 'facetune'
    ]

    @staticmethod
    def calculate_ela_metric(file_path: str, quality: int = 90) -> dict:
        """
        Performs Error Level Analysis (ELA) by re-saving at 90% quality
        and measuring brightness deviation. High localized variance can indicate splicing.
        """
        try:
            with Image.open(file_path) as original:
                rgb_original = original.convert('RGB')
                
                # Re-save to in-memory JPEG
                buffer = io.BytesIO()
                rgb_original.save(buffer, 'JPEG', quality=quality)
                buffer.seek(0)
                
                resaved = Image.open(buffer)
                
                # Difference between original and resaved
                ela_diff = ImageChops.difference(rgb_original, resaved)
                
                # Calculate statistical properties of the difference
                extrema = ela_diff.getextrema()
                max_diff = max([ex[1] for ex in extrema])
                stat = ImageStat.Stat(ela_diff)
                mean_diff = sum(stat.mean) / len(stat.mean)
                std_diff = sum(stat.stddev) / len(stat.stddev)
                
                return {
                    "ela_max_diff": max_diff,
                    "ela_mean_diff": round(mean_diff, 2),
                    "ela_std_diff": round(std_diff, 2),
                    "ela_metric_available": True
                }
        except Exception as e:
            return {
                "ela_metric_available": False,
                "note": f"ELA calculation skipped: {str(e)}"
            }

    @staticmethod
    def evaluate(file_path: str, metadata: dict) -> dict:
        """
        Synthesizes metadata markers, software fingerprints, and ELA metrics.
        Returns explainable indicators. Never claims forensic certainty.
        """
        indicators = []
        risk_level = "LOW"
        
        # 1. Check software editor in metadata
        software = metadata.get("software_editor") or ""
        if software:
            for ed in ImageManipulationDetector.KNOWN_EDITORS:
                if ed in software.lower():
                    indicators.append(f"Image contains metadata tag for editing software: '{software}'.")
                    risk_level = "MEDIUM"
                    break

        # 2. Check ELA metrics
        ela_res = ImageManipulationDetector.calculate_ela_metric(file_path)
        if ela_res.get("ela_metric_available"):
            # If standard deviation is unusually high compared to mean, flag potential localized splicing
            if ela_res.get("ela_std_diff", 0) > 28.0 and ela_res.get("ela_max_diff", 0) > 85:
                indicators.append("Potential compression artifact inconsistency detected in local regions.")
                if risk_level == "LOW":
                    risk_level = "MEDIUM"

        if not indicators:
            indicators.append("No obvious metadata tampering or anomalous compression artifacts detected.")

        return {
            "manipulation_risk": risk_level,
            "indicators": indicators,
            "ela_analysis": ela_res,
            "requires_human_verification": True,
            "disclaimer": "AI preliminary indicator. Not a conclusive forensic or legal determination."
        }
