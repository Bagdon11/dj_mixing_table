"""
Track Library - Music File Management System

Handles loading, storing, caching, and managing audio files for the DJ mixing table.
"""

import os
import json
import threading
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import librosa
import mutagen
from mutagen import File as MutagenFile


class Track:
    """Represents a single audio track with metadata"""
    
    def __init__(self, file_path: str):
        """Initialize track with file path"""
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.title = ""
        self.artist = ""
        self.album = ""
        self.duration = 0.0
        self.bpm = 0.0
        self.file_size = 0
        self.format = ""
        self.is_analyzed = False
        self.waveform_cache_path = ""
        
        # Load basic file info
        self._load_basic_info()
    
    def _load_basic_info(self):
        """Load basic file information"""
        try:
            # Get file size and format
            self.file_size = os.path.getsize(self.file_path)
            self.format = os.path.splitext(self.file_path)[1].lower()
            
            # Try to load metadata with mutagen
            audio_file = MutagenFile(self.file_path)
            if audio_file is not None:
                self.title = str(audio_file.get('TIT2', [''])[0] if 'TIT2' in audio_file else 
                                audio_file.get('TITLE', [''])[0] if 'TITLE' in audio_file else 
                                self.filename)
                self.artist = str(audio_file.get('TPE1', [''])[0] if 'TPE1' in audio_file else 
                                 audio_file.get('ARTIST', [''])[0] if 'ARTIST' in audio_file else 
                                 'Unknown Artist')
                self.album = str(audio_file.get('TALB', [''])[0] if 'TALB' in audio_file else 
                                audio_file.get('ALBUM', [''])[0] if 'ALBUM' in audio_file else 
                                'Unknown Album')
                
                # Get duration
                if hasattr(audio_file, 'info') and hasattr(audio_file.info, 'length'):
                    self.duration = float(audio_file.info.length)
            
            # Fallback to filename if no title found
            if not self.title:
                self.title = os.path.splitext(self.filename)[0]
                
        except Exception as e:
            print(f"Error loading metadata for {self.file_path}: {e}")
            self.title = os.path.splitext(self.filename)[0]
            self.artist = "Unknown Artist"
    
    def analyze_audio(self):
        """Analyze audio for BPM and other properties (run in background)"""
        try:
            # Load audio with librosa for analysis
            y, sr = librosa.load(self.file_path, sr=None)
            
            # Get actual duration if not available
            if self.duration == 0:
                self.duration = len(y) / sr
            
            # Detect BPM
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            self.bpm = float(tempo) if tempo > 0 else 120.0
            
            self.is_analyzed = True
            print(f"Analyzed {self.title}: BPM={self.bpm:.1f}, Duration={self.duration:.1f}s")
            
        except Exception as e:
            print(f"Error analyzing {self.file_path}: {e}")
            self.bpm = 120.0  # Default BPM
            self.is_analyzed = False
    
    def get_display_name(self) -> str:
        """Get formatted display name for the track"""
        if self.artist and self.artist != "Unknown Artist":
            return f"{self.artist} - {self.title}"
        return self.title
    
    def get_duration_string(self) -> str:
        """Get formatted duration string"""
        if self.duration > 0:
            minutes = int(self.duration // 60)
            seconds = int(self.duration % 60)
            return f"{minutes}:{seconds:02d}"
        return "Unknown"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert track to dictionary for saving"""
        return {
            'file_path': self.file_path,
            'title': self.title,
            'artist': self.artist,
            'album': self.album,
            'duration': self.duration,
            'bpm': self.bpm,
            'file_size': self.file_size,
            'format': self.format,
            'is_analyzed': self.is_analyzed
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Track':
        """Create track from dictionary"""
        track = cls(data['file_path'])
        track.title = data.get('title', '')
        track.artist = data.get('artist', '')
        track.album = data.get('album', '')
        track.duration = data.get('duration', 0.0)
        track.bpm = data.get('bpm', 0.0)
        track.file_size = data.get('file_size', 0)
        track.format = data.get('format', '')
        track.is_analyzed = data.get('is_analyzed', False)
        return track


class TrackLibrary:
    """Manages the collection of audio tracks"""
    
    def __init__(self, library_file: str = "track_library.json"):
        """Initialize the track library"""
        self.library_file = library_file
        self.tracks: Dict[str, Track] = {}  # file_path -> Track
        self.supported_formats = ['.mp3', '.wav', '.flac', '.ogg', '.m4a', '.aac']
        self.scan_directories = ['assets/sounds', 'music', 'tracks']
        self.analysis_callbacks = []  # Callbacks to call when analysis completes
        
        # Create default directories
        for directory in self.scan_directories:
            os.makedirs(directory, exist_ok=True)
        
        # Load existing library
        self.load_library()
        
        # Auto-scan for new tracks
        self.scan_for_tracks()
    
    def load_library(self):
        """Load track library from file"""
        try:
            if os.path.exists(self.library_file):
                with open(self.library_file, 'r') as f:
                    data = json.load(f)
                    
                for track_data in data.get('tracks', []):
                    file_path = track_data['file_path']
                    if os.path.exists(file_path):  # Only load if file still exists
                        track = Track.from_dict(track_data)
                        self.tracks[file_path] = track
                
                print(f"Loaded {len(self.tracks)} tracks from library")
        except Exception as e:
            print(f"Error loading track library: {e}")
    
    def save_library(self):
        """Save track library to file"""
        try:
            data = {
                'tracks': [track.to_dict() for track in self.tracks.values()]
            }
            
            with open(self.library_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            print(f"Saved {len(self.tracks)} tracks to library")
        except Exception as e:
            print(f"Error saving track library: {e}")
    
    def scan_for_tracks(self):
        """Scan directories for audio files"""
        print("Scanning for audio tracks...")
        new_tracks = 0
        
        for directory in self.scan_directories:
            if os.path.exists(directory):
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        file_path = os.path.join(root, file)
                        file_ext = os.path.splitext(file)[1].lower()
                        
                        if file_ext in self.supported_formats:
                            if file_path not in self.tracks:
                                try:
                                    track = Track(file_path)
                                    self.tracks[file_path] = track
                                    new_tracks += 1
                                except Exception as e:
                                    print(f"Error adding track {file_path}: {e}")
        
        if new_tracks > 0:
            print(f"Added {new_tracks} new tracks to library")
            self.save_library()
            
            # Start background analysis for new tracks
            self.analyze_tracks_background()
    
    def analyze_tracks_background(self):
        """Analyze tracks in background thread"""
        def analyze_worker():
            unanalyzed = [track for track in self.tracks.values() if not track.is_analyzed]
            print(f"Analyzing {len(unanalyzed)} tracks in background...")
            
            analysis_completed = False
            for track in unanalyzed:
                track.analyze_audio()
                analysis_completed = True
                
            if unanalyzed:
                self.save_library()
                print("Track analysis complete")
                
                # Notify all callbacks that analysis is complete
                if analysis_completed:
                    self._notify_analysis_complete()
        
        thread = threading.Thread(target=analyze_worker, daemon=True)
        thread.start()
    
    def add_analysis_callback(self, callback):
        """Add a callback to be called when track analysis completes"""
        self.analysis_callbacks.append(callback)
    
    def remove_analysis_callback(self, callback):
        """Remove an analysis callback"""
        if callback in self.analysis_callbacks:
            self.analysis_callbacks.remove(callback)
    
    def _notify_analysis_complete(self):
        """Notify all registered callbacks that analysis is complete"""
        for callback in self.analysis_callbacks:
            try:
                callback()
            except Exception as e:
                print(f"Error calling analysis callback: {e}")
    
    def add_track(self, file_path: str) -> Optional[Track]:
        """Add a single track to the library"""
        if not os.path.exists(file_path):
            return None
        
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.supported_formats:
            return None
        
        if file_path in self.tracks:
            return self.tracks[file_path]
        
        try:
            track = Track(file_path)
            self.tracks[file_path] = track
            self.save_library()
            
            # Analyze in background with callback notification
            def analyze_and_notify():
                track.analyze_audio()
                self.save_library()
                self._notify_analysis_complete()
            
            threading.Thread(target=analyze_and_notify, daemon=True).start()
            
            return track
        except Exception as e:
            print(f"Error adding track {file_path}: {e}")
            return None
    
    def get_tracks(self) -> List[Track]:
        """Get all tracks in the library"""
        return list(self.tracks.values())
    
    def get_tracks_by_bpm(self, target_bpm: float, tolerance: float = 5.0) -> List[Track]:
        """Get tracks within BPM range"""
        return [track for track in self.tracks.values() 
                if track.is_analyzed and abs(track.bpm - target_bpm) <= tolerance]
    
    def search_tracks(self, query: str) -> List[Track]:
        """Search tracks by title, artist, or filename"""
        query = query.lower()
        results = []
        
        for track in self.tracks.values():
            if (query in track.title.lower() or 
                query in track.artist.lower() or 
                query in track.filename.lower()):
                results.append(track)
        
        return results
    
    def get_track_by_path(self, file_path: str) -> Optional[Track]:
        """Get track by file path"""
        return self.tracks.get(file_path)
    
    def remove_track(self, file_path: str):
        """Remove track from library"""
        if file_path in self.tracks:
            del self.tracks[file_path]
            self.save_library()
    
    def refresh_library(self):
        """Refresh the entire library"""
        # Remove tracks for files that no longer exist
        missing_files = [path for path in self.tracks.keys() if not os.path.exists(path)]
        for path in missing_files:
            del self.tracks[path]
        
        # Scan for new tracks
        self.scan_for_tracks()
        
        print(f"Library refreshed: {len(self.tracks)} tracks")