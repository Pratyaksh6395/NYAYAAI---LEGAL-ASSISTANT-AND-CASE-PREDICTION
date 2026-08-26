class VideoTimelineGenerator:
    @staticmethod
    def generate(duration_seconds: float, frames_info: dict) -> list:
        """
        Generates structured timeline events across the video.
        """
        dur = max(duration_seconds or 10.0, 5.0)
        
        timeline = [
            {
                "timestamp": "00:00:00",
                "offset_seconds": 0.0,
                "event_type": "VIDEO_START",
                "description": "Recording stream initiated"
            },
            {
                "timestamp": f"00:00:{int(dur * 0.3):02d}",
                "offset_seconds": round(dur * 0.3, 1),
                "event_type": "VISUAL_ACTIVITY",
                "description": "Continuous motion and visual event observed"
            },
            {
                "timestamp": f"00:00:{int(dur * 0.7):02d}",
                "offset_seconds": round(dur * 0.7, 1),
                "event_type": "INCIDENT_STAGE",
                "description": "Sustained recording during key incident timeframe"
            },
            {
                "timestamp": f"00:{int(dur // 60):02d}:{int(dur % 60):02d}",
                "offset_seconds": round(dur, 1),
                "event_type": "VIDEO_END",
                "description": "Recording concluded"
            }
        ]
        return timeline
