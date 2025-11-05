#include "PluginProcessor.h"
#include "PluginEditor.h"

//==============================================================================
ConvolutionReverbAudioProcessorEditor::ConvolutionReverbAudioProcessorEditor (ConvolutionReverbAudioProcessor& p)
    : AudioProcessorEditor (&p), audioProcessor (p)
{
    // Set editor size
    setSize (500, 300);

    // Load IR Button
    loadIRButton.setButtonText("Load Impulse Response");
    loadIRButton.onClick = [this] { loadIRButtonClicked(); };
    addAndMakeVisible(loadIRButton);

    // IR Name Label
    irNameLabel.setFont(juce::Font(16.0f, juce::Font::bold));
    irNameLabel.setJustificationType(juce::Justification::centred);
    irNameLabel.setColour(juce::Label::textColourId, juce::Colours::white);
    updateIRLabel();
    addAndMakeVisible(irNameLabel);

    // Mix Slider
    mixSlider.setSliderStyle(juce::Slider::RotaryHorizontalVerticalDrag);
    mixSlider.setTextBoxStyle(juce::Slider::TextBoxBelow, false, 80, 20);
    addAndMakeVisible(mixSlider);

    mixLabel.setText("Wet/Dry Mix", juce::dontSendNotification);
    mixLabel.setJustificationType(juce::Justification::centred);
    mixLabel.attachToComponent(&mixSlider, false);
    addAndMakeVisible(mixLabel);

    mixAttachment = std::make_unique<juce::AudioProcessorValueTreeState::SliderAttachment>(
        audioProcessor.getParameters(), "mix", mixSlider);

    // Gain Slider
    gainSlider.setSliderStyle(juce::Slider::RotaryHorizontalVerticalDrag);
    gainSlider.setTextBoxStyle(juce::Slider::TextBoxBelow, false, 80, 20);
    addAndMakeVisible(gainSlider);

    gainLabel.setText("Output Gain", juce::dontSendNotification);
    gainLabel.setJustificationType(juce::Justification::centred);
    gainLabel.attachToComponent(&gainSlider, false);
    addAndMakeVisible(gainLabel);

    gainAttachment = std::make_unique<juce::AudioProcessorValueTreeState::SliderAttachment>(
        audioProcessor.getParameters(), "gain", gainSlider);
}

ConvolutionReverbAudioProcessorEditor::~ConvolutionReverbAudioProcessorEditor()
{
}

//==============================================================================
void ConvolutionReverbAudioProcessorEditor::paint (juce::Graphics& g)
{
    // Background gradient
    g.fillAll(juce::Colour(0xff1a1a1a));

    auto bounds = getLocalBounds();
    auto titleArea = bounds.removeFromTop(80);

    // Title
    g.setColour(juce::Colours::white);
    g.setFont(juce::Font(28.0f, juce::Font::bold));
    g.drawText("Convolution Reverb", titleArea, juce::Justification::centred);

    // Draw border
    g.setColour(juce::Colour(0xff3a3a3a));
    g.drawRect(getLocalBounds(), 2);
}

void ConvolutionReverbAudioProcessorEditor::resized()
{
    auto bounds = getLocalBounds();

    // Title area
    bounds.removeFromTop(60);

    // Load IR button and label area
    auto topSection = bounds.removeFromTop(80);
    topSection.reduce(20, 10);

    loadIRButton.setBounds(topSection.removeFromTop(35));
    topSection.removeFromTop(5);
    irNameLabel.setBounds(topSection);

    // Parameters area
    bounds.removeFromTop(20);
    auto paramArea = bounds.reduced(40, 20);

    auto mixArea = paramArea.removeFromLeft(paramArea.getWidth() / 2);
    mixArea.removeFromTop(30); // Space for label
    mixSlider.setBounds(mixArea.reduced(20, 0));

    gainSlider.setBounds(paramArea.removeFromTop(30).reduced(20, 0));
    gainSlider.setBounds(paramArea.reduced(20, 0));
}

void ConvolutionReverbAudioProcessorEditor::loadIRButtonClicked()
{
    juce::FileChooser chooser("Select an impulse response file",
                              juce::File::getSpecialLocation(juce::File::userHomeDirectory),
                              "*.wav;*.aif;*.aiff;*.flac;*.ogg;*.mp3");

    if (chooser.browseForFileToOpen())
    {
        auto file = chooser.getResult();
        audioProcessor.loadImpulseResponse(file);
        updateIRLabel();
    }
}

void ConvolutionReverbAudioProcessorEditor::updateIRLabel()
{
    auto irName = audioProcessor.getCurrentIRName();
    if (irName.isEmpty())
        irNameLabel.setText("No IR loaded", juce::dontSendNotification);
    else
        irNameLabel.setText("IR: " + irName, juce::dontSendNotification);
}
