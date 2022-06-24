import requests
import os
from misc import mkdir
import pandas
import librosa
import soundfile as sf


redo_all = False

voices = {
    'en-us': ('Linda', 'Amy', 'Mary'),
    'en-gb': ('Alice', 'Nancy', 'Lily'),
    'en-au': ('Zoe', 'Isla', 'Evie'),
    'en-ca': ('Rose', 'Clara', 'Emma'),
    'fr-ca': ('Emile', 'Olivia', 'Logan'),
    'fr-fr': ('Bette', 'Iva', 'Zola'),
    'de-de': ('Hanna', 'Lina'),
    'it-it': ('Bria', 'Mia')
}

voice_setup = ['en-ca', 'Clara']
if voice_setup[1] not in voices[voice_setup[0]]:
    voice_setup[1] = voices[voice_setup[0]][0]
new_config = ','.join(voice_setup)
config_file = 'TTS.config'
if not os.path.isfile(config_file):
    redo_all = True
else:
    with open(config_file, 'r') as fid:
        old_config = fid.read()
        if old_config != new_config:
            redo_all = True
if redo_all:
    with open(config_file, 'w') as fid:
        fid.write(new_config)

def get_wav(Text, filename=None, directory='.', country=voice_setup[0], voice=voice_setup[1], replace=True):
    mkdir(directory)
    Text = Text.replace('\n', '')
    if filename is None:
        filename = Text
    if replace:
        for rep in (',', '.', '!', '?'):
            filename = filename.replace(rep, '')
        for rep in ('-', ' '):
            filename = filename.replace(rep, '_')
        reps = {
            'ö': 'oe',
            'ä': 'ae',
            'ü': 'ue',
            'ß': 'ss',
        }
        for rep in reps:
            filename = filename.replace(rep, reps[rep])
    filename += '.wav'
    filename = os.path.join(directory, filename)
    if not os.path.isfile(filename) or redo_all:
        sound = requests.get('http://api.voicerss.org/?key=7a9a8f7272ad48f6ae866fd39dc826d0&hl=%s&c=WAV&v=%s&f=44khz_16bit_mono&src=%s' % (country, voice, Text))
        if 'The subscription is expired or requests count limitation is exceeded!' not in sound.text:
            with open(filename, 'wb') as f:
                f.write(sound.content)
            audio, sr = librosa.load(filename, sr=44000)
            clip = librosa.effects.trim(audio)
            sf.write(filename, clip[0], sr)
        else:
            raise Exception('\tRequests above limit!\nSolution:\tContinue Tomorrow!')

def textlines(filename):
    if '.txt' not in filename:
        filename += '.txt'
    with open(filename, 'r') as fid:
        lines = fid.readlines()
    for ii in range(len(lines)):
        lines[ii] = lines[ii].replace('\n', '')
    return lines

flight_modes = textlines('flight_phases')

for FM in flight_modes:
    Text = FM
    FM = FM.replace('Fly by Wire ','')
    FM = FM.replace('Fly by Wire ','')
    filename = '0FM_%s' % FM.lower()
    if 'fly by wire' in filename:
        filename = '0FM_FBW%s' % filename[-1].capitalize()
    filename = filename.replace('return to home', 'RTH')
    get_wav(Text, filename, directory='audio')

def voice_commands(TX):
    voice = textlines(TX)
    for Text in voice:
        if ';' in Text:
            filename, Text = Text.split(';')
        else:
            filename = Text
        get_wav(Text, filename, directory='voices_%s' % TX, replace=False)
voice_commands('JETI')
voice_commands('OpenTX')


def multi(source, multis={'dn': 'down', 'up': 'up'}):
    lines = textlines('up_down')
    for line in lines:
        filename, textbase = line.split(';')
        for mult in multis:
            get_wav('%s %s' % (textbase, multis[mult]), '%s%s' % (filename, mult))

specials = {
    'de': (
        'de-de', 'Lina',
        (
            'Trottel Warnung',
            'Aufwachen!',
            'Mann Mann Mann Mann Mann!'
        )
    ),
    'en': (
        'en-ca', 'Clara',
        (
            'Pull UP',
            'Terrain',
        )
    )
}
for lang in specials:

    for ii, special in enumerate(specials):
        filename = 'SP_%i' % ii
        get_wav(special, filename, directory='specials', country='de-de', voice='Lina')





for country in voices:
    lang = country[:2]
    if lang == 'en':
        Text0 = 'Hello, my name is'
    elif lang == 'de':
        Text0 = 'Hallo, mein Name ist'
    elif lang == 'fr':
        Text0 = 'Bonjour, je m\'apelle'
    elif lang == 'it':
        Text0 = 'Buongiorno, soi'
    else:
        Text0 = ''
    for voice in voices[country]:
        filename = '%s_%s' % (country, voice)
        Text = '%s %s!' % (Text0, voice)
        get_wav(Text, filename, directory='voice_tests', country=country, voice=voice)


