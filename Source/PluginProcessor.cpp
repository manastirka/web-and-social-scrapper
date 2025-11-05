#include "PluginProcessor.h"
#include "PluginEditor.h"

//==============================================================================
ConvolutionReverbAudioProcessor::ConvolutionReverbAudioProcessor()
#ifndef JucePlugin_PreferredChannelConfigurations
     : AudioProcessor (BusesProperties()
                     #if ! JucePlugin_IsMidiEffect
                      #if ! JucePlugin_IsSynth
                       .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
                      #endif
                       .withOutput ("Output", juce::AudioChannelSet::stereo(), true)
                     #endif
                       ),
#else
    :
#endif
      parameters(*this, nullptr, "PARAMETERS",
      {
          std::make_unique<juce::AudioParameterFloat>("mix", "Mix",
              juce::NormalisableRange<float>(0.0f, 100.0f, 1.0f), 50.0f,
              juce::String(),
              juce::AudioProcessorParameter::genericParameter,
              [](float value, int) { return juce::String(value, 1) + "%"; }),
          std::make_unique<juce::AudioParameterFloat>("gain", "Gain",
              juce::NormalisableRange<float>(-24.0f, 12.0f, 0.1f), 0.0f,
              juce::String(),
              juce::AudioProcessorParameter::genericParameter,
              [](float value, int) { return juce::String(value, 1) + " dB"; })
      })
{
    mixParam = parameters.getRawParameterValue("mix");
    gainParam = parameters.getRawParameterValue("gain");
}

ConvolutionReverbAudioProcessor::~ConvolutionReverbAudioProcessor()
{
}

//==============================================================================
const juce::String ConvolutionReverbAudioProcessor::getName() const
{
    return JucePlugin_Name;
}

bool ConvolutionReverbAudioProcessor::acceptsMidi() const
{
   #if JucePlugin_WantsMidiInput
    return true;
   #else
    return false;
   #endif
}

bool ConvolutionReverbAudioProcessor::producesMidi() const
{
   #if JucePlugin_ProducesMidiOutput
    return true;
   #else
    return false;
   #endif
}

bool ConvolutionReverbAudioProcessor::isMidiEffect() const
{
   #if JucePlugin_IsMidiEffect
    return true;
   #else
    return false;
   #endif
}

double ConvolutionReverbAudioProcessor::getTailLengthSeconds() const
{
    return 0.0;
}

int ConvolutionReverbAudioProcessor::getNumPrograms()
{
    return 1;
}

int ConvolutionReverbAudioProcessor::getCurrentProgram()
{
    return 0;
}

void ConvolutionReverbAudioProcessor::setCurrentProgram (int index)
{
}

const juce::String ConvolutionReverbAudioProcessor::getProgramName (int index)
{
    return {};
}

void ConvolutionReverbAudioProcessor::changeProgramName (int index, const juce::String& newName)
{
}

//==============================================================================
void ConvolutionReverbAudioProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    juce::dsp::ProcessSpec spec;
    spec.sampleRate = sampleRate;
    spec.maximumBlockSize = static_cast<juce::uint32>(samplesPerBlock);
    spec.numChannels = 1;

    convolutionLeft.prepare(spec);
    convolutionRight.prepare(spec);
}

void ConvolutionReverbAudioProcessor::releaseResources()
{
}

#ifndef JucePlugin_PreferredChannelConfigurations
bool ConvolutionReverbAudioProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
  #if JucePlugin_IsMidiEffect
    juce::ignoreUnused (layouts);
    return true;
  #else
    if (layouts.getMainOutputChannelSet() != juce::AudioChannelSet::mono()
     && layouts.getMainOutputChannelSet() != juce::AudioChannelSet::stereo())
        return false;

    #if ! JucePlugin_IsSynth
    if (layouts.getMainOutputChannelSet() != layouts.getMainInputChannelSet())
        return false;
    #endif

    return true;
  #endif
}
#endif

void ConvolutionReverbAudioProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    juce::ScopedNoDenormals noDenormals;
    auto totalNumInputChannels  = getTotalNumInputChannels();
    auto totalNumOutputChannels = getTotalNumOutputChannels();

    for (auto i = totalNumInputChannels; i < totalNumOutputChannels; ++i)
        buffer.clear (i, 0, buffer.getNumSamples());

    if (!irLoaded)
        return;

    // Get parameter values
    float mix = mixParam->load() / 100.0f;
    float gainDB = gainParam->load();
    float gain = juce::Decibels::decibelsToGain(gainDB);

    // Create a copy for wet signal
    juce::AudioBuffer<float> wetBuffer(buffer.getNumChannels(), buffer.getNumSamples());

    for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        wetBuffer.copyFrom(channel, 0, buffer, channel, 0, buffer.getNumSamples());

    // Process convolution
    juce::dsp::AudioBlock<float> block(wetBuffer);

    if (totalNumInputChannels == 1)
    {
        auto context = juce::dsp::ProcessContextReplacing<float>(block);
        convolutionLeft.process(context);
    }
    else if (totalNumInputChannels >= 2)
    {
        auto leftBlock = block.getSingleChannelBlock(0);
        auto rightBlock = block.getSingleChannelBlock(1);

        auto leftContext = juce::dsp::ProcessContextReplacing<float>(leftBlock);
        auto rightContext = juce::dsp::ProcessContextReplacing<float>(rightBlock);

        convolutionLeft.process(leftContext);
        convolutionRight.process(rightContext);
    }

    // Mix dry and wet signals with gain
    for (int channel = 0; channel < totalNumInputChannels; ++channel)
    {
        auto* dryData = buffer.getWritePointer(channel);
        auto* wetData = wetBuffer.getReadPointer(channel);

        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float dry = dryData[sample];
            float wet = wetData[sample] * gain;
            dryData[sample] = dry * (1.0f - mix) + wet * mix;
        }
    }
}

//==============================================================================
bool ConvolutionReverbAudioProcessor::hasEditor() const
{
    return true;
}

juce::AudioProcessorEditor* ConvolutionReverbAudioProcessor::createEditor()
{
    return new ConvolutionReverbAudioProcessorEditor (*this);
}

//==============================================================================
void ConvolutionReverbAudioProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    auto state = parameters.copyState();
    std::unique_ptr<juce::XmlElement> xml(state.createXml());

    if (!currentIRName.isEmpty())
        xml->setAttribute("irName", currentIRName);

    copyXmlToBinary(*xml, destData);
}

void ConvolutionReverbAudioProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    std::unique_ptr<juce::XmlElement> xmlState(getXmlFromBinary(data, sizeInBytes));

    if (xmlState.get() != nullptr)
    {
        if (xmlState->hasTagName(parameters.state.getType()))
        {
            parameters.replaceState(juce::ValueTree::fromXml(*xmlState));

            if (xmlState->hasAttribute("irName"))
                currentIRName = xmlState->getStringAttribute("irName");
        }
    }
}

//==============================================================================
void ConvolutionReverbAudioProcessor::loadImpulseResponse(const juce::File& irFile)
{
    if (!irFile.existsAsFile())
    {
        juce::AlertWindow::showMessageBoxAsync(
            juce::AlertWindow::WarningIcon,
            "Error",
            "Could not find impulse response file!",
            "OK");
        return;
    }

    try
    {
        // Load the audio file
        juce::AudioFormatManager formatManager;
        formatManager.registerBasicFormats();

        std::unique_ptr<juce::AudioFormatReader> reader(
            formatManager.createReaderFor(irFile));

        if (reader != nullptr)
        {
            juce::AudioBuffer<float> irBuffer(
                static_cast<int>(reader->numChannels),
                static_cast<int>(reader->lengthInSamples));

            reader->read(&irBuffer, 0, static_cast<int>(reader->lengthInSamples), 0, true, true);

            // Load into convolution engines
            if (irBuffer.getNumChannels() == 1)
            {
                // Mono IR - use for both channels
                convolutionLeft.loadImpulseResponse(
                    std::move(irBuffer),
                    reader->sampleRate,
                    juce::dsp::Convolution::Stereo::no,
                    juce::dsp::Convolution::Trim::yes,
                    juce::dsp::Convolution::Normalise::yes);

                convolutionRight.copyStateFrom(convolutionLeft);
            }
            else
            {
                // Stereo IR
                juce::AudioBuffer<float> leftBuffer(1, irBuffer.getNumSamples());
                juce::AudioBuffer<float> rightBuffer(1, irBuffer.getNumSamples());

                leftBuffer.copyFrom(0, 0, irBuffer, 0, 0, irBuffer.getNumSamples());
                rightBuffer.copyFrom(0, 0, irBuffer, 1, 0, irBuffer.getNumSamples());

                convolutionLeft.loadImpulseResponse(
                    std::move(leftBuffer),
                    reader->sampleRate,
                    juce::dsp::Convolution::Stereo::no,
                    juce::dsp::Convolution::Trim::yes,
                    juce::dsp::Convolution::Normalise::yes);

                convolutionRight.loadImpulseResponse(
                    std::move(rightBuffer),
                    reader->sampleRate,
                    juce::dsp::Convolution::Stereo::no,
                    juce::dsp::Convolution::Trim::yes,
                    juce::dsp::Convolution::Normalise::yes);
            }

            currentIRName = irFile.getFileName();
            irLoaded = true;

            juce::AlertWindow::showMessageBoxAsync(
                juce::AlertWindow::InfoIcon,
                "Success",
                "Loaded impulse response: " + currentIRName,
                "OK");
        }
        else
        {
            juce::AlertWindow::showMessageBoxAsync(
                juce::AlertWindow::WarningIcon,
                "Error",
                "Could not read the audio file!",
                "OK");
        }
    }
    catch (const std::exception& e)
    {
        juce::AlertWindow::showMessageBoxAsync(
            juce::AlertWindow::WarningIcon,
            "Error",
            "Failed to load IR: " + juce::String(e.what()),
            "OK");
    }
}

//==============================================================================
// This creates new instances of the plugin..
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new ConvolutionReverbAudioProcessor();
}
