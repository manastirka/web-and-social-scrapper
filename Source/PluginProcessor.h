#pragma once

#include <JuceHeader.h>

//==============================================================================
/**
 * Convolution Reverb Audio Processor
 * Implements a convolution reverb that can load impulse response files
 */
class ConvolutionReverbAudioProcessor : public juce::AudioProcessor
{
public:
    //==============================================================================
    ConvolutionReverbAudioProcessor();
    ~ConvolutionReverbAudioProcessor() override;

    //==============================================================================
    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override;

   #ifndef JucePlugin_PreferredChannelConfigurations
    bool isBusesLayoutSupported (const BusesLayout& layouts) const override;
   #endif

    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;

    //==============================================================================
    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override;

    //==============================================================================
    const juce::String getName() const override;

    bool acceptsMidi() const override;
    bool producesMidi() const override;
    bool isMidiEffect() const override;
    double getTailLengthSeconds() const override;

    //==============================================================================
    int getNumPrograms() override;
    int getCurrentProgram() override;
    void setCurrentProgram (int index) override;
    const juce::String getProgramName (int index) override;
    void changeProgramName (int index, const juce::String& newName) override;

    //==============================================================================
    void getStateInformation (juce::MemoryBlock& destData) override;
    void setStateInformation (const void* data, int sizeInBytes) override;

    //==============================================================================
    // IR Loading
    void loadImpulseResponse (const juce::File& irFile);
    juce::String getCurrentIRName() const { return currentIRName; }

    // Parameters
    juce::AudioProcessorValueTreeState& getParameters() { return parameters; }

private:
    //==============================================================================
    juce::AudioProcessorValueTreeState parameters;

    // Convolution engines (stereo)
    juce::dsp::Convolution convolutionLeft;
    juce::dsp::Convolution convolutionRight;

    // Parameter pointers
    std::atomic<float>* mixParam = nullptr;
    std::atomic<float>* gainParam = nullptr;

    juce::String currentIRName;
    bool irLoaded = false;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ConvolutionReverbAudioProcessor)
};
