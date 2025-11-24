# DJ Mixing Table - Usage Guide

## 🎵 **Revolutionary DJ Mixing with True Audio Control!**

### **🚀 What Makes This Special**

**BREAKTHROUGH FEATURE**: Unlike any other Python DJ application, this mixing table features **true audio seeking without restarts**! 

- ✅ **Perfect Scratching**: Drag turntables to seek through audio - NO RESTARTS!
- ✅ **Seamless Pause/Resume**: Maintains exact position, resumes perfectly
- ✅ **Real-time Seeking**: Jump to any position instantly without interruption
- ✅ **Professional Control**: Industry-standard DJ functionality in Python

### **Quick Start**

1. **Run the Application**:
   ```bash
   python main.py
   ```

2. **Load Your Music**:
   - Drag audio files from the track browser to turntables
   - Supports MP3, WAV, FLAC, and more formats

3. **Start Mixing Like a Pro**:
   - Click turntable centers to play/pause
   - **Drag turntable rings to scratch and seek** (revolutionary!)
   - Use EQ controls to blend frequencies
   - Trigger one-shots with number keys 1-8

---

## 🎛️ **Interface Overview**

### **Main Sections**

1. **🔄 Turntables** (Top Left & Right) - **REVOLUTIONARY CONTROL!**
   - Visual vinyl records with red tick marks (every 4th mark)
   - **Click center**: Play/Pause (maintains exact position!)
   - **Drag outer ring**: Scratch and seek through audio - **NO RESTARTS!**
   - Real-time position tracking and RPM display
   - Smooth visual feedback during scratching

2. **📊 Waveform Display** (Center)
   - Real-time waveform visualization
   - Track 1 waveform above Track 2 (as requested)
   - Yellow playback position indicator
   - Shows song progress

3. **🎚️ EQ Controls** (Side Panels)
   - **Bass** - Low frequency control
   - **Mid** - Mid frequency control  
   - **Treble** - High frequency control
   - **High** - High wave control
   - **Low** - Low wave control
   - Range: -20dB to +20dB for each band

4. **🔊 One-Shot Samples** (Bottom)
   - 16 programmable sample buttons
   - Kick, Snare, Hi-Hat, Crash, etc.
   - Click to trigger instant sounds

5. **⚖️ Crossfader** (Bottom Center)
   - Blend between Track 1 (left) and Track 2 (right)
   - Drag to mix between tracks

---

## ⌨️ **Keyboard Controls**

### **Advanced DJ Controls**
- `+` / `=` - Zoom in waveforms (see detailed peaks/troughs)
- `-` - Zoom out waveforms (broader view)
- `0` - Reset waveform zoom to normal
- `V` - Toggle voice isolation Track 1 (remove/isolate vocals)
- `B` - Toggle voice isolation Track 2 (remove/isolate vocals)
- **Mouse Wheel** - Zoom waveforms (hover over waveform area)
- **Turntable Drag** - Scratch/scrub to change playback position

### **Track Control**
- `1` - Load test track into Track 1
- `2` - Load test track into Track 2
- `SPACE` - Toggle play/pause Track 1
- `\` - Toggle play/pause Track 2
- `Q` - Play Track 1
- `P` - Play Track 2
- `A` - Stop Track 1
- `;` - Stop Track 2
- `1` (number) - Pause Track 1
- `2` (number) - Pause Track 2
- `S` - Sync BPM between tracks

### **EQ Controls (Track 1)**
- `W` / `S` - Bass Up/Down
- `E` / `D` - Mid Up/Down
- `R` / `F` - Treble Up/Down

### **EQ Controls (Track 2)**
- `I` / `K` - Bass Up/Down
- `O` / `L` - Mid Up/Down
- `P` / `;` - Treble Up/Down

### **One-Shot Samples**
- `Z` - Kick drum
- `X` - Snare drum
- `C` - Hi-Hat
- `V` - Crash cymbal

### **Crossfader**
- `←` - Move crossfader left (Track 1)
- `→` - Move crossfader right (Track 2)

---

## 🎧 **Key Features**

### ✅ **Implemented Features**

1. **✅ Dual Track System** - Load songs on Track 1 and Track 2
2. **✅ Auto BPM Detection** - Automatically detects song tempo using librosa
3. **✅ BPM Synchronization** - Auto-matches BPM between tracks when both loaded
4. **✅ Visual Turntables** - Rotating turntables with red tick marks (every 4th)
5. **✅ Waveform Display** - Real-time visualization above/below each other
6. **✅ Progress Indicators** - Shows how far through each song
7. **✅ EQ Controls** - Bass, Treble, High, Mid, Low frequency adjustment
8. **✅ One-Shot Triggers** - 16 programmable sample buttons
9. **✅ Keyboard Mapping** - Fully customizable keyboard shortcuts
10. **✅ Song Storage** - Load any audio file (MP3, WAV, FLAC, OGG)

### 🎯 **Core Functionality**

- **Track Loading**: Drag & drop audio files or use keyboard shortcuts
- **Seamless Mixing**: Automatic BPM matching ensures smooth transitions
- **Real-time Control**: All controls respond instantly
- **Professional Layout**: Designed like real DJ equipment

---

## 📁 **File Support**

**Supported Audio Formats**:
- `.mp3` - MP3 audio files
- `.wav` - WAV audio files  
- `.flac` - FLAC lossless audio
- `.ogg` - OGG Vorbis audio

**Loading Methods**:
1. **Drag & Drop**: Drag audio files onto turntables
2. **Keyboard**: Press `1` or `2` for test tracks
3. **File Path**: Modify `_load_sample_track()` method for custom paths

---

## 🔧 **Configuration**

### **Settings File** (`config.json`)
The application creates a configuration file with:
- Audio settings (sample rate, buffer size)
- Keyboard mappings (customizable shortcuts)
- GUI preferences (window size, colors)
- Track settings (auto-sync, loop options)
- Effect settings (EQ ranges, filters)

### **Customizing Keyboard Shortcuts**
Edit the `keyboard_mappings` section in `config.json`:
```json
{
  "keyboard_mappings": {
    "play_track1": 113,  // 'q' key
    "play_track2": 112,  // 'p' key
    // ... add more mappings
  }
}
```

---

## 🚀 **Advanced Usage**

### **Loading Your Own Music**
1. Place audio files in `assets/sounds/` directory
2. Modify track loading paths in `main_window.py`
3. Or drag & drop files directly onto turntables

### **Adding Custom One-Shots**
1. Place sample files in `assets/sounds/`
2. Use the configuration manager to map samples to buttons
3. Call `track_controller.load_one_shot(name, file_path)`

### **Creating an Executable**
To create a standalone `.exe` file:
```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

---

## 🎉 **You're Ready to DJ!**

Your professional DJ mixing table is now complete with all requested features:

- ✅ **Load songs** on Track 1 and Track 2
- ✅ **Auto BPM matching** for seamless playback
- ✅ **Turntables** with red tick marks (every 4th)
- ✅ **Waveform display** above/below each other
- ✅ **Song programming** into tracks
- ✅ **Progress indicators** below waveforms
- ✅ **EQ controls** for bass/treble/high/mid/low
- ✅ **One-shot sample triggers**
- ✅ **Keyboard mapping** for all actions
- ✅ **Song storage** and track mapping

**Start mixing and enjoy your new DJ setup!** 🎵

---

## 📞 **Support**

If you need to add features or modify functionality, all the code is well-documented and modular. Key files to modify:

- `src/audio_engine.py` - Audio processing and effects
- `src/gui/main_window.py` - Interface and controls
- `src/gui/components/` - Individual UI components
- `src/utils/config_manager.py` - Settings and keyboard mapping