# DJ Mixing Table 🎧

A professional Python-based DJ mixing table with **revolutionary audio control** - featuring true seeking, seamless scratching, and perfect pause/resume without any audio restarts!

## ✨ Breakthrough Features

### 🎵 Revolutionary Audio Engine
- **True Audio Seeking**: Custom sounddevice engine allows real-time position changes WITHOUT restarting playback
- **Perfect Scratching**: Smooth turntable control with instant position updates
- **Seamless Pause/Resume**: Maintains exact playback position with zero audio gaps
- **Zero Restarts**: Unlike traditional audio players, our engine never restarts the audio stream

### 🎛️ Professional DJ Controls
- **Dual Track System**: Load and mix two tracks simultaneously  
- **Auto BPM Matching**: Automatic tempo synchronization between tracks
- **Interactive Turntables**: Visual turntables with red tick marks and smooth position control
- **Live Waveform Display**: Real-time audio visualization with beat markers and loop cycles
- **3-Band EQ Controls**: High, Mid, Low frequency control per track
- **Audio Effects Panel**: 6 real-time effects per track (Flanger, Phaser, Reverb, Delay, Bitcrush, Distortion) with intensity sliders
- **One-Shot Triggers**: 8 instant sound effects and samples
- **Smart Track Browser**: Drag-and-drop track loading with library management

### 🔬 Advanced Audio Processing
- **Multi-level Zoom**: Precise waveform inspection (0.1x to 10x zoom)
- **Automatic BPM Detection**: Intelligent beat detection using librosa
- **Loop Cycle Markers**: Visual beat counting with customizable loop lengths
- **Real-time Audio Effects**: Professional effects processing with adjustable intensity
  - **Flanger**: Sweeping phase effect with LFO modulation
  - **Phaser**: Classic phase-shifting sound
  - **Reverb**: Spatial depth and ambience
  - **Delay**: Echo effect with feedback control
  - **Bitcrush**: Lo-fi digital distortion
  - **Distortion**: Aggressive overdrive and saturation
- **Keyboard Shortcuts**: Full keyboard control for live performance

## 🚀 Quick Start

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### First Mix
1. **Launch**: Run `python main.py`
2. **Load Tracks**: Drag audio files from the browser to turntables
3. **Play**: Click turntable centers to play/pause
4. **Scratch**: Drag turntable rings to seek through audio (NO RESTARTS!)
5. **Mix**: Use EQ controls to blend, trigger one-shots with keys 1-8

## 🎛️ Controls

### Turntables (Revolutionary!)
- **Click Center**: Play/Pause track
- **Drag Outer Ring**: Scratch and seek through audio - **NO AUDIO RESTARTS!**
- **Mouse Wheel**: Zoom waveform display
- **Visual Feedback**: Real-time position tracking, red tick marks, loop markers

### Audio Controls
- **Perfect Pause**: Maintains exact position, resumes seamlessly
- **True Seeking**: Jump to any position instantly without interruption
- **Real-time Updates**: Live waveform and position visualization

## 🔧 Technical Innovation

### Custom Audio Streaming Engine
This DJ table features a **groundbreaking custom audio engine** that solves the fundamental limitation of traditional audio libraries:

**Problem Solved**: Traditional pygame audio can only restart from the beginning - no true seeking
**Our Solution**: Custom sounddevice-based streaming with real-time position control

**Technical Advantages**:
- Real-time audio callbacks for instant position changes
- Seamless scratching without audio interruption  
- Perfect pause/resume maintaining exact playback position
- Professional-grade DJ functionality previously impossible in Python

## 📁 Key Files

- `src/custom_audio.py` - Revolutionary custom audio streaming engine
- `src/audio_engine.py` - Integration layer with custom audio player
- `src/gui/components/turntable.py` - Turntable interface with scratch control
- `main.py` - Application entry point

## 🎯 Dependencies

- **sounddevice**: Custom audio streaming (the breakthrough!)
- **pygame**: GUI framework and audio fallback
- **librosa**: Professional audio analysis and BPM detection
- **numpy**: Efficient audio data processing

## License

MIT License