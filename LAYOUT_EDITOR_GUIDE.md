#!/usr/bin/env python3
"""
Layout Editor Usage Guide
How to use the new drag and resize functionality in the DJ Mixing Table
"""

def show_layout_editor_guide():
    print("🎛️  DJ MIXING TABLE - LAYOUT EDITOR GUIDE")
    print("=" * 50)
    print()
    
    print("📋 GETTING STARTED:")
    print("-" * 18)
    print("1. Launch DJ Mixing Table normally")
    print("2. Press 'L' key to enter Layout Editor Mode")
    print("3. You'll see component outlines and grid overlay")
    print("4. Start customizing your layout!")
    print()
    
    print("🖱️  MOUSE CONTROLS:")
    print("-" * 17)
    print("• Left Click: Select component")
    print("• Click + Drag: Move selected component")
    print("• Drag Handles: Resize selected component")
    print("  - Corner handles: Resize width & height")
    print("  - Edge handles: Resize one dimension")
    print()
    
    print("⌨️  KEYBOARD SHORTCUTS:")
    print("-" * 21)
    print("• L: Toggle Layout Editor Mode")
    print("• G: Toggle grid snapping for selected component")
    print("• Ctrl+S: Save current layout")
    print("• Ctrl+L: Load saved layout")
    print("• Delete: Reset selected component (future feature)")
    print()
    
    print("🎯 COMPONENT FEATURES:")
    print("-" * 20)
    print("• ALL components are draggable and resizable")
    print("• Smart size limits prevent unusable layouts")
    print("• Grid snapping for precise positioning")
    print("• Visual feedback with selection highlights")
    print("• Real-time layout updates")
    print()
    
    print("📐 SIZE LIMITS (per component):")
    print("-" * 29)
    components = {
        "Track Browser": "200-400px wide, 300-800px tall",
        "Turntables": "120-250px square",
        "EQ Panels": "120-200px wide, 200-400px tall",
        "Waveforms": "400-1200px wide, 80-200px tall",
        "Hot Cue Panels": "160-220px wide, 140-200px tall",
        "Volume Sliders": "20-60px wide, 100-300px tall",
        "One-Shot Panel": "300-1000px wide, 40-120px tall",
        "Crossfader": "60-120px wide, 80-160px tall"
    }
    
    for name, limits in components.items():
        print(f"• {name}: {limits}")
    print()
    
    print("💾 SAVE & LOAD:")
    print("-" * 14)
    print("• Layouts saved to: custom_layout.json")
    print("• Automatically loads saved layout on startup")
    print("• Manual save: Ctrl+S anytime in edit mode")
    print("• Manual load: Ctrl+L to restore saved layout")
    print()
    
    print("🎨 VISUAL INDICATORS:")
    print("-" * 19)
    print("• Grid Overlay: Shows positioning grid")
    print("• Cyan Outline: Selected component")
    print("• Gray Outline: Unselected components")
    print("• Yellow Squares: Resize handles")
    print("• Info Panel: Shows controls and selected info")
    print()
    
    print("💡 TIPS & TRICKS:")
    print("-" * 16)
    print("• Start with large components (waveforms, browser)")
    print("• Use grid snapping for aligned layouts")
    print("• Save multiple layouts with different names")
    print("• Hot cue panels work great stacked vertically")
    print("• Volume sliders can be positioned anywhere")
    print("• One-shot panel flexible for horizontal layouts")
    print()
    
    print("🚀 WORKFLOW EXAMPLE:")
    print("-" * 18)
    print("1. Press 'L' to enter edit mode")
    print("2. Click and drag Track Browser to left side")
    print("3. Resize waveforms to your preferred width")
    print("4. Position hot cue panels near turntables")
    print("5. Adjust volume sliders next to waveforms")
    print("6. Press 'Ctrl+S' to save your layout")
    print("7. Press 'L' again to exit edit mode")
    print("8. Enjoy your custom DJ interface!")
    print()
    
    print("✨ FEATURES SUMMARY:")
    print("-" * 18)
    print("✅ Drag any component anywhere")
    print("✅ Resize with visual handles")
    print("✅ Grid snapping for precision")
    print("✅ Save/load custom layouts")
    print("✅ Real-time visual feedback")
    print("✅ Smart size constraints")
    print("✅ Works with all DJ components")
    print()
    
    print("🎵 READY TO CUSTOMIZE!")
    print("Launch the DJ mixer and press 'L' to start editing!")

if __name__ == "__main__":
    show_layout_editor_guide()