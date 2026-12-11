# conlanger

> **Rule index pipeline:** see [SYSTEM.md](./SYSTEM.md) and [GLOSSARY.md](../GLOSSARY.md). This page is the notebook narrative and generative-pipeline background.

An experiment in automatic [conlang](https://en.wikipedia.org/wiki/Constructed_language) creation. 

I am a novice conlanger, currently enjoying the view from the peak of Mount Stupid, so this may go nowhere useful. I'm mostly hoping it goes somewhere dumb and ridiculous.

![Peak of Mount Stupid](./assets/dunning-kruger.png)

## Why automatic conlang creation?

A few years ago, I experimented building a [GAN](https://en.wikipedia.org/wiki/Generative_adversarial_network) (generative adversarial network) to generate fake Joan Miró paintings. The result, [MiroBot](https://github.com/Pappa/MiroBot), wasn't very good at creating a convincing Miró, but it did pretty well when I fed it Mark Rothko paintings instead.

| Fake Mirós | Fake Rothkos |
|------|---------------|
| ![Fake Mirós](./assets/MiroBot/fake_miros.png) | ![Fake Rothkos](./assets/MiroBot/fake_rothkos.png) |

Given a 2d image of random noise as input, the trained model spits out a Rothko.

In principle GANs are quite a simple idea. Two models compete against each other. 

- A `discriminator` (or critic) is trained to predict if something is legit (like a real Mark Rothko painting).
- A `generator` takes random noise as input and applies transformations to the data, using feedback from the GAN as guidance.
- The GAN uses the prediction from the discriminator as a score to train the generator.
- During training, the generator iteratively improves until eventually it can trick the discriminator most of the time.

In practice, GANs are often very unstable and can be tricky to tune.

### Sorry, but what's this got to do with conlanging?

I started reading about conlanging and a couple of things stood out.

1. The full inventory of IPA phonemes can be represented using a few tables (_which are 2d matrices, right?_).

| IPA Vowels | IPA Plumonic Consonants |
|------|---------------|
| ![IPA Vowel Chart](./assets/ipa/ipa_vowel_chart.png) | ![IPA Plumonic Consonants](./assets/ipa/pulmonic_consonants_wikipedia.png) |

2. There's a ton of [cldf](https://cldf.clld.org/) data available on the properties and characteristics of the world's languages, and it can all be presented in tabular form. 

| Phoible Data | WALS Data |
|------|---------------|
| ![Phoible Data](./assets/cross_linguistic_datasets/phoible_features.png) | ![WALS Data](./assets/cross_linguistic_datasets/wals_features.png) |

So, I can represent the phoneme inventory of any language as a very simple 2d image:

**Phoible data**

![Phoible data](./assets/2d_data/phoible_data.png)

| English | Korean | Spanish | Welsh | Xhosa |
|---------|--------|---------|-------|-------|
|  ![English](./assets/2d_data/english_phoible.png) | ![Korean](./assets/2d_data/korean_phoible.png) | ![Spanish](./assets/2d_data/spanish_phoible.png) | ![Welsh](./assets/2d_data/welsh_phoible.png) | ![Xhosa](./assets/2d_data/xhosa_phoible.png) | 

| Median Language | Mean Language |
|-----------------|---------------|
|  ![Median Language](./assets/2d_data/median_language_phoible.png) | ![Mean Language](./assets/2d_data/mean_language_phoible.png) |


And represent other features of any language as 2d images.

**WALS data**

![WALS data](./assets/2d_data/wals_data.png)

The upshot of all this is that I realised I can use this data to train a GAN (or use some other method like SMOTE) to generate random, 
but plausible languages, including a phoneme inventory and any other features of the language.

<p align="center">
  <img src="./assets/Awesome_Face.svg" width="250"/>
</p>

### Synthetic Languages

Here are some examples of synthetic phoneme inventories, generated using a GAN, and for comparison, the languages that are a _closest match_ to the synthetic examples.

While they look very similar, none of the synthetic examples are an exact match of the real ones.

| Real | Synthetic (WGANGP) |
|------|---------------|
| ![Real](./assets/2d_data/synthetic_phoneme_inventory_closest_real.png) | ![Synthetic](./assets/2d_data/synthetic_phoneme_inventory.png) | 


I tried the same approach to generate synthetic language features using WALS data, but couldn't get the GAN to stabilise. So, I tried SMOTE instead:

| Real | Synthetic (SMOTE) |
|------|---------------|
 | ![Real](./assets/2d_data/synthetic_wals_features_closest_real.png) | ![Synthetic](./assets/2d_data/synthetic_wals_features.png) | 

### Language Evolution

It's all well and good generating a fake but plausible language based on the properties of existing languages, but a good 
conlang should have a history. It should evolve from a proto-language.

In the distant past of the internet, some mad bastard compiled the [Index Diachronica](https://chridd.nfshost.com/diachronica/), a set of sound change rules for ~6000 languages, gathered from the published literature. Thanks [chridd](https://chridd.nfshost.com/)! The rules encode how the sounds in a language change over time (typically as an ancestor language evolves into a descendent).


Sound change rules have widely used syntax conventions, like these from the evolution of _Proto-Indo-European to Latin_:

```
e o → i u / _ŋ
e → o / _ɫ
o → u / _{mb,mk,ɫ}
o → e / w_{r,s,t}
oː → uː / _r
```

I discovered that there are some sound change appliers, like [ASCA](https://github.com/Girv98/asca-rust) and [Brassica](https://github.com/bradrn/brassica) to apply sound changes programmatically, so I thought, _"cool I'll just parse the Index Diachronica html file and convert it to a format that can be read by ASCA or Brassica"_. The end goal would be to create a set of random but plausible sound change rules to apply to the newly generated language, to mimic the evolution of real languages from their proto-languages.


Unfortunately, linguists aren't particularly consistent in their use of sound change rule conventions and often fall back to text descriptions to handle edge cases. As a result, Index Diachronica has a lot of rules like:

```
C[+labial/+velar] → ʷ / adjacent to short u
j → s (possibly only initially?)
t → {t,r,kʷ} / #_ (I’m not kidding. That’s what’s listed as the reflexes.)
q (→ kw ?) → v (rare)
e → ə / _N, when unstressed (?)
```

So, I've spent the past 2 years (on and off) trying to parse Index Diachronica programatically. I'm trying to create an _applier neutral_, and _machine readible_ source of truth to work with.


My first attempt got me to about a 60% success rate (meaning 60% of rules being run using ASCA without throwing an error).


After a hiatus of a few months, I decided to let AI take a stab at it. I vibe-coded a solution with Cursor. The result was about 60% success, and the resulting code was unreadable with lots of incorrect transformations. I ditched the AI version and took another break.


I've taken a more systematic approach, using AI to help me research the domain, define the requirements and implement and test the system incrementally.


This has been far more successful so far, with > 95% of rules validated. Though, I think this may contain a lot of false positives, becuase some ASCA errors aren't thrown unless a rule matches and applies a transformation. I've forked ASCA to create a rule validation command, but I'm not convinced it's doing what I expect. There are definitely a lot of bugs and incorrect assumptions baked into the current implementation, and the code is AI generated garbage in places, but it's probably getting close to _"good enough"_ for what I need.

## The end goal for this project

I want to fully automate the process of creating a naturalistic conlang using an ML pipeline, complete with a written grammar, translations and sample audio of the language being spoken. I'm not doing this because I think it will be useful to conlangers. Conlangers create conlang becuase they like conlanging. Producing one fully formed, on demand, probably isn't going to appeal to the community. I'm just doing it for fun. I dislike AI-generated art produced for commercial gain, but I love seeing what ML models do when used for more creative endevours. 

The full pipeline will consist of:

### 1. Data Preparation

- Ingest data
   - Language phoneme inventories - ([Phoible](https://phoible.org/))
   - CLDF data - ([WALS](https://wals.info/))
   - Sound change data - ([Index Diachronica](https://chridd.nfshost.com/diachronica/))
- Parse/process data
- Feature engineering

### 2. Model Training

- Train GANs
- Use SMOTE or other approaches
- Decode the model output back to human readable features
- Validate outputs
   - Confirm they are novel, different from all training samples
   - Confirm they are plausible and naturalistic (no idea how yet)

### 3. Generate a conlang on demand

- Create the proto-language from the pre-trained models
  - Generate a phoneme inventory
  - Determine phonotactics
  - Generate root words
  - Determine basic grammar characteristics
     - There's a lot going on under the hood here. I've been trying not to think about it too much as it may cause me to abandon the project, but I guess I'll have to implement some kind of Generative Grammar system programatically. Hopefully Mark Rosenfelder's stuff is open source. 😂
  - Create proto-language lexicon
- Evolve the language
  - Generate plausible sound-change sequences
     - I'll probably try using LSTM, but I don't have a clue yet really.
  - Apply generated sound change rules to the proto-language (using ASCA, maybe Brassica)
  - Evolve/update the grammar
- Publish conlang artefacts
  - Generate sample translations/glosses
  - Generate HTML/PDF language grammar document
  - Generate sample audio files

## Implemented so far

Most of the early work was done in Jupyter notebooks. This will be ported over to a repeatable data processing pipeline once I'm finished with the Index Diachronica work.

### Data Preperation

Language [phoneme data](https://raw.githubusercontent.com/phoible/dev/v2.0/data/phoible.csv) from [phoible.org](https://phoible.org/) was used to create a dataset suitable for ML. One dialect phoneme inventory from each language was selected and prepared as a 4d Numpy array.


Data on morphology and grammar from [WALS](https://wals.info/) was prepared in a similar way.

- Phoible data preperation notebook: [01_01_prepare_phoible_data.ipynb](../notebooks/01_01_prepare_phoible_data.ipynb)
- WALS data preperation notebook: [01_02_prepare_wals_data.ipynb](../notebooks/01_02_prepare_wals_data.ipynb)
- Language phoneme data npz file: [language_phonemes.npz](../notebooks/data/language_phonemes.npz)
- WALS data npz file: [language_parameters.npz](../notebooks/data/language_parameters.npz)


### Language prediction

Before using a [GAN](https://en.wikipedia.org/wiki/Generative_adversarial_network) (generative adversarial network) to generate new language phoneme inventories, I wanted to check that it was possible to predict languages by their phonemes.

- Language prediction notebook: [01_03_predict_languages.ipynb](../notebooks/01_03_predict_languages.ipynb)

Overall the accuracy is very poor, but the number of classes is very high relative to the number of training samples (approx 80%). The model tends to just pick languages with the most samples in the training data. However, it does perform better than random chance and better than just picking one of the 5 most common languages in the training set.

### Language phoneme inventory generation

For phoneme inventory generation, I barely bothered tuning the GAN architecture that I used for Rothko paintings. It needed a few tweaks to prevent it overfitting and memorising samples. I removed some layers from the generator, reduced the number of epochs and increased the learning rate. Essentially, I just needed to make it a bit worse at generating fakes. This makes a lot of sense considering the difference in complexity between these simple pixilated phoneme inventory images and the far more complex Miro and Rothko paintings.

- Phoneme inventory generation notebook: [02_01_phoneme_gan.ipynb](../notebooks/02_01_phoneme_gan.ipynb)

### Morphology and grammar rule generation

Morphology and grammar rules were generated in a similar way, though it took a lot more experimentation to produce realistic rulesets. 
This is probably because of the way the each value is represented in the data, as an ordinal number rather than binary. The results aren't 
ideal as some important values can be missing from the generated data. I might need to try a different approach.

- Morphology and grammar rule generation notebook: [02_02_wals_parameters_gan.ipynb](../notebooks/02_02_wals_parameters_gan.ipynb)

### Lexicon generation

Data from the Universal Language Dictionary (obtained from [web.archive.org](https://web.archive.org/web/20120505130853/http://ogden.basic-english.org/belist1.html)) was used to create a basic wordlist for translation. I got a few thousand sets of phonotactic rules
from ChatGPT and used their relative frequency to rate each by "weirdness". I've written a _very naive_ lexicon generation tool that accepts
a basic syllable structure and phoneme inventory, and generates a lexicon. The idea is that the phoneme inventory can be generated by the 
GAN and supplied to the lexicon builder. The lexicon builder produces a lot of unrealistic words, but my plan is to apply a series of sound 
change rules to the lexicon. I'm hoping this will result in a set of proto-language root words that seem naturalistic.

- Word list creation notebook: [03_01_word_list.ipynb](../notebooks/03_01_word_list.ipynb)
- Lexicon generation notebook: [03_02_generate_lexicon.ipynb](../notebooks/03_02_generate_lexicon.ipynb)

### Sound Change Rule generation

- Create a training datset using sliding windows of Index Diachronica Data and generate synthetic samples using SMOTEN: [07_01_explore_sound_change_rule_data.ipynb](../notebooks/07_01_explore_sound_change_rule_data.ipynb)
- Generate synthetic sound change rules using LightGBM: [07_02_next_in_sequency_with_lightgbm.ipynb](../notebooks/07_02_next_in_sequency_with_lightgbm.ipynb)