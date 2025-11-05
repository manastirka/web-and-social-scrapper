# Impulse Response Files

This directory is for storing impulse response (IR) files to use with the Convolution Reverb plugin.

## Supported Formats

The plugin supports the following audio file formats:
- WAV (.wav)
- AIFF (.aif, .aiff)
- FLAC (.flac)
- OGG (.ogg)
- MP3 (.mp3)

## IR Requirements

- **Sample Rate**: Any sample rate (will be resampled automatically)
- **Bit Depth**: 16-bit, 24-bit, or 32-bit float
- **Channels**: Mono or Stereo
  - Mono IRs will be used for both left and right channels
  - Stereo IRs will preserve the stereo field

## Where to Find Impulse Responses

### Free Sources:
1. **OpenAIR** - http://www.openairlib.net/
   - High-quality IRs of real acoustic spaces
   - Concert halls, churches, studios, and more

2. **EchoThief** - http://www.echothief.com/
   - Professional quality IRs of famous reverb hardware
   - Free for personal and commercial use

3. **Voxengo Impulses** - https://www.voxengo.com/impulses/
   - Various room and reverb IRs

4. **Fokke van Saane** - http://www.bandshed.net/sounds/
   - Collection of creative and experimental IRs

### Creating Your Own:

You can create your own impulse responses by:
1. Recording a sharp impulse (balloon pop, handclap) in a space
2. Recording the exponential sine sweep method (recommended)
3. Using specialized IR capture software

## Usage

To use an IR file:
1. Place your IR file in this directory (optional - you can load from anywhere)
2. Open the Convolution Reverb plugin
3. Click "Load Impulse Response" button
4. Navigate to and select your IR file
5. Adjust the Mix and Gain parameters to taste

## Tips

- Shorter IRs (< 1 second) will use less CPU
- Longer IRs (> 2 seconds) provide more realistic large space reverb
- Normalize your IR files for consistent levels
- Experiment with unconventional sources (guitar cabinet IRs, recorded noise, etc.)
