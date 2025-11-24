# Manual Tempo Testing Guide

## How to Test Speed Changes

The manual tempo controls are now working correctly! Here's how to test them:

### 1. **Load a Track**
- Start the app: `python main.py`
- Press `1` or `2` to load sample tracks, OR
- Use the track browser to drag a track to a turntable/waveform

### 2. **Start Playback**
- Press `SPACE` to play/pause tracks
- You should hear audio playing

### 3. **Test Manual Tempo**
- Look for the **Manual Tempo Control** panel (cyan border, top-right area)
- Drag the **Track 1** or **Track 2** sliders to change BPM
- You should see:
  - ✅ Visual feedback showing speed percentage (e.g., "Track 1: 125% speed")
  - ✅ Waveform BPM display updates at bottom of waveform
  - ✅ **MOST IMPORTANTLY**: Audio playback speed changes in real-time!

### 4. **Speed Change Examples**
- **Faster**: Drag slider right → Higher BPM → Music plays faster
- **Slower**: Drag slider left → Lower BPM → Music plays slower
- **Reset**: Click "RESET" button → Returns to original BPM
- **Sync**: Click "SYNC" button → Matches slower track to faster track

### 5. **Visual Indicators**
- Yellow feedback text appears above Track 1 slider
- Green feedback text appears above Track 2 slider
- BPM number at bottom of waveform updates
- Speed ratio shown in console (e.g., "Speed set to 1.250x (125%)")

## Technical Details

✅ **Fixed Issues:**
- Added `set_speed()` method to `CustomAudioPlayer` 
- Modified audio callback to apply speed changes via resampling
- Connected manual tempo panel to audio engine sync methods
- Added visual feedback overlays with fade-out effects

✅ **Verified Working:**
- Speed changes affect actual playback rate
- BPM sync methods work correctly  
- Manual tempo callbacks execute properly
- Waveform displays update when BPM changes

## Troubleshooting

**If you don't hear speed changes:**
1. Make sure a track is loaded AND playing (press SPACE)
2. Check volume levels (volume sliders, system volume)
3. Look for console messages confirming speed changes
4. Try more extreme BPM changes (e.g., 60 BPM vs 180 BPM)

**Visual feedback not showing:**
- Make sure you're dragging the sliders (not just clicking)
- Feedback appears above sliders and fades out after 2 seconds

The speed functionality is now fully implemented and tested! 🎵