#pragma once

#include <JuceHeader.h>
#include "PluginProcessor.h"

//==============================================================================
/**
 * Convolution Reverb Editor UI
 * Provides controls for loading IR files and adjusting reverb parameters
 */
class ConvolutionReverbAudioProcessorEditor  : public juce::AudioProcessorEditor
{
public:
    ConvolutionReverbAudioProcessorEditor (ConvolutionReverbAudioProcessor&);
    ~ConvolutionReverbAudioProcessorEditor() override;

    //==============================================================================
    void paint (juce::Graphics&) override;
    void resized() override;

private:
    ConvolutionReverbAudioProcessor& audioProcessor;

    // UI Components
    juce::TextButton loadIRButton;
    juce::Label irNameLabel;

    juce::Slider mixSlider;
    juce::Label mixLabel;

    juce::Slider gainSlider;
    juce::Label gainLabel;

    // Parameter attachments
    std::unique_ptr<juce::AudioProcessorValueTreeState::SliderAttachment> mixAttachment;
    std::unique_ptr<juce::AudioProcessorValueTreeState::SliderAttachment> gainAttachment;

    void loadIRButtonClicked();
    void updateIRLabel();

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ConvolutionReverbAudioProcessorEditor)
};
