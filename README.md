# Convolution Reverb - VST3 Plugin & Standalone

A professional-quality convolution reverb audio plugin built with JUCE framework. This plugin can load impulse response files to recreate the acoustic characteristics of real spaces or hardware reverb units.

## Features

- **VST3 Plugin**: Use in any VST3-compatible DAW (Digital Audio Workstation)
- **Standalone Application**: Run independently without a DAW
- **Impulse Response Import**: Load IR files in multiple formats (WAV, AIFF, FLAC, OGG, MP3)
- **Stereo Processing**: Supports both mono and stereo impulse responses
- **Real-time Controls**:
  - **Wet/Dry Mix**: Blend between dry and processed signal (0-100%)
  - **Output Gain**: Adjust reverb level (-24 to +12 dB)
- **Automatic Normalization**: IRs are automatically normalized for consistent levels
- **State Saving**: Plugin settings and loaded IR are saved with your project

## Technical Specifications

- **Audio I/O**: Stereo input/output
- **Sample Rates**: All standard rates supported
- **Latency**: Zero-latency processing
- **Format**: VST3 and Standalone
- **Platforms**: Windows, macOS, Linux

## Requirements

### Build Requirements:
- CMake 3.15 or higher
- C++17 compatible compiler:
  - **Windows**: Visual Studio 2019 or later
  - **macOS**: Xcode 12 or later
  - **Linux**: GCC 9+ or Clang 10+
- Git (for fetching JUCE)
- Internet connection (first build only, to download JUCE)

### Runtime Requirements:
- **Windows**: Windows 10 or later
- **macOS**: macOS 10.13 or later
- **Linux**: Modern Linux distribution with X11 or Wayland

## Building from Source

### Quick Start (All Platforms)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd web-and-social-scrapper
   ```

2. **Create build directory:**
   ```bash
   mkdir build
   cd build
   ```

3. **Configure with CMake:**
   ```bash
   cmake ..
   ```

4. **Build:**
   ```bash
   cmake --build . --config Release
   ```

### Platform-Specific Instructions

#### Windows (Visual Studio)

```bash
# Generate Visual Studio project
cmake -B build -G "Visual Studio 17 2022"

# Build from command line
cmake --build build --config Release

# Or open build/ConvolutionReverb.sln in Visual Studio and build there
```

The VST3 plugin will be in: `build/ConvolutionReverb_artefacts/Release/VST3/`
The standalone will be in: `build/ConvolutionReverb_artefacts/Release/Standalone/`

#### macOS (Xcode)

```bash
# Generate Xcode project
cmake -B build -G Xcode

# Build from command line
cmake --build build --config Release

# Or open build/ConvolutionReverb.xcodeproj in Xcode and build there
```

The VST3 plugin will be in: `build/ConvolutionReverb_artefacts/Release/VST3/`
The standalone will be in: `build/ConvolutionReverb_artefacts/Release/Standalone/`

#### Linux (Make)

```bash
# Install dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y build-essential cmake git \
    libasound2-dev libjack-jackd2-dev \
    libfreetype6-dev libx11-dev libxext-dev libxrandr-dev \
    libxinerama-dev libxcursor-dev

# For Fedora/RHEL
# sudo dnf install cmake gcc-c++ git alsa-lib-devel jack-audio-connection-kit-devel \
#     freetype-devel libX11-devel libXext-devel libXrandr-devel \
#     libXinerama-devel libXcursor-devel

# Generate Makefiles
cmake -B build -DCMAKE_BUILD_TYPE=Release

# Build
cmake --build build -j$(nproc)
```

The VST3 plugin will be in: `build/ConvolutionReverb_artefacts/Release/VST3/`
The standalone will be in: `build/ConvolutionReverb_artefacts/Release/Standalone/`

## Installation

### VST3 Plugin

After building, copy the VST3 plugin to your system's VST3 folder:

- **Windows**: `C:\Program Files\Common Files\VST3\`
- **macOS**: `~/Library/Audio/Plug-Ins/VST3/` or `/Library/Audio/Plug-Ins/VST3/`
- **Linux**: `~/.vst3/` or `/usr/lib/vst3/`

### Standalone Application

The standalone application can be run directly from the build directory or moved to your applications folder.

## Usage

### Loading Impulse Responses

1. Launch the plugin or standalone application
2. Click the **"Load Impulse Response"** button
3. Navigate to your IR file (see `ImpulseResponses/README.md` for free IR sources)
4. Select the file and click Open
5. The IR name will be displayed in the plugin interface

### Controls

- **Wet/Dry Mix**:
  - Range: 0-100%
  - Controls the balance between dry (original) and wet (reverb) signal
  - 0% = completely dry, 100% = completely wet

- **Output Gain**:
  - Range: -24 to +12 dB
  - Adjusts the level of the reverb signal
  - Use to compensate for IR files with different levels

### Tips

- Start with a 50% mix and adjust to taste
- Use shorter IRs for subtle room ambience
- Use longer IRs for dramatic hall or cathedral effects
- Experiment with different IR types (rooms, hardware, creative)
- The plugin saves your settings with your DAW project

## Project Structure

```
.
├── CMakeLists.txt          # Build configuration
├── Source/                 # Plugin source code
│   ├── PluginProcessor.h   # Audio processing header
│   ├── PluginProcessor.cpp # Audio processing implementation
│   ├── PluginEditor.h      # UI header
│   └── PluginEditor.cpp    # UI implementation
├── ImpulseResponses/       # Directory for IR files
│   └── README.md           # IR documentation and sources
└── README.md               # This file
```

## Troubleshooting

### Build Issues

**CMake can't find JUCE:**
- Ensure you have an internet connection on first build
- JUCE is automatically downloaded via CMake's FetchContent

**Linker errors on Linux:**
- Install all required development libraries (see Linux build instructions)
- Make sure you have both ALSA and JACK development headers

**Visual Studio build fails:**
- Use "x64" architecture, not "Win32"
- Build in "Release" configuration for better performance

### Runtime Issues

**Plugin doesn't appear in DAW:**
- Ensure you copied the VST3 to the correct folder
- Restart your DAW after installation
- Check DAW preferences for VST3 scan paths

**No audio output:**
- Make sure you've loaded an impulse response file
- Check that the mix parameter isn't at 0%
- Verify audio is being sent to the plugin

**Standalone won't launch:**
- Check audio settings (sampling rate, buffer size)
- Try different audio device/driver
- On Linux, ensure JACK or ALSA is properly configured

## Development

This plugin is built using:
- **JUCE Framework** 7.0.9 - https://juce.com/
- **C++17 Standard**
- **CMake** build system

### Code Overview

- `PluginProcessor.cpp`: Handles audio processing, convolution, and IR loading
- `PluginEditor.cpp`: Implements the user interface
- The convolution engine uses JUCE's DSP module with FFT-based processing

## License

[Specify your license here]

## Contributing

[Specify contribution guidelines here]

## Credits

Built with JUCE framework by Anthropic's Claude Code.

## Support & Resources

- **JUCE Documentation**: https://docs.juce.com/
- **Free Impulse Responses**: See `ImpulseResponses/README.md`
- **Bug Reports**: [Your issue tracker URL]

---

**Note**: The first build will take longer as CMake downloads and builds the JUCE framework. Subsequent builds will be much faster.
