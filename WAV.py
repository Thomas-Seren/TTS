import requests
import os
from misc import mkdir
import pandas
import librosa
import soundfile as sf

API_keys = (
    '7a9a8f7272ad48f6ae866fd39dc826d0',
    'a6da649ac4c04fcdb36187f91395103a',
)
ii_API = 0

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


def get_wav(Text, filename=None, directory='.', country=voice_setup[0], voice=voice_setup[1], replace=True, voice_format='44khz_16bit_mono'):
    global ii_API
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
        call_API = True
        success = False
        while call_API:
            sound = requests.get('http://api.voicerss.org/?key=%s&hl=%s&c=WAV&v=%s&f=%s&src=%s' % (
            API_keys[ii_API], country, voice, voice_format, Text))
            if 'The subscription is expired or requests count limitation is exceeded!' not in sound.text:
                success = True
                call_API = False
            else:
                ii_API += 1
                if ii_API == len(API_keys):
                    call_API = False

        if success:
            with open(filename, 'wb') as f:
                f.write(sound.content)
            # audio, sr = librosa.load(filename, sr=44000)
            # clip = librosa.effects.trim(audio)
            # sf.write(filename, clip[0], sr)
            pass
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
    FM = FM.replace('Fly by Wire ', '')
    FM = FM.replace('Fly by Wire ', '')
    filename = '0FM_%s' % FM.lower()
    if 'fly by wire' in filename:
        filename = '0FM_FBW%s' % filename[-1].capitalize()
    filename = filename.replace('return to home', 'RTH')
    get_wav(Text, filename, directory='audio')


def voice_commands(TX, voices=True):
    for Text in textlines(TX):
        if ';' in Text:
            filename, Text = Text.split(';')
        else:
            filename = Text
        if voices:
            directory = 'voices_%s' % TX
            replace = False
        else:
            directory = 'audio'
            replace = True
            filename = '2%s' % filename
        get_wav(Text, filename, directory=directory, replace=replace)
    return ii_API


voice_commands('JETI')
voice_commands('command_list', voices=False)


def multi(source, multis):
    for line in textlines(source):
        filename, textbase = line.split(';')
        for mult in multis:
            get_wav('%s %s' % (textbase, multis[mult]), '1%s%s' % (filename, mult), directory='audio')
    return ii_API


multi('up_down', {'dn': 'down', 'up': 'up'})
multi('up_down', {'rt': 'retracted', 'ex': 'extracted'})
multi('on_off', {'on': 'on', 'off': 'off', 'idl': 'idle'})
# multi('high_low', {'hi': 'high', 'lo': 'low'})

for line in textlines('Hi_Lo_Warning.txt'):
    filename, textbase = line.split(';')
    for hilo in ('high', 'low'):
        get_wav('Warning!%s %s' % (hilo, textbase), '0W%s_%s' % (hilo[:2], filename,), directory='audio')
for line in textlines('Warning'):
    get_wav('Warning!%s' % line, '0W_%s' % line, directory='audio')
for line in textlines('DR'):
    for dr in ('full', 'reduced'):
        get_wav('%s: %s travel' % (line, dr), '1DR%s_%s' % (dr[:3], line[:3]), directory='audio')

for ii in range(0, 11):
    if ii == 1:
        m = ''
    else:
        m = 's'
    get_wav('%i Minute%s' % (ii, m), '%imin' % ii, 'audio')
    get_wav('%i' % ii, '%i' % ii, 'audio')
for ii in range(1, 6):
    get_wav('%i Seconds' % (ii*10), '%isec' % (ii*10), 'audio')

specials = {
    'de': (
        'de-de', 'Lina',
        (
            'Trottell Warnung',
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
ii = 0
for lang in specials:
    for special in specials[lang][2]:
        filename = 'xSP_%i' % ii
        get_wav(special, filename, directory='audio', country=specials[lang][0], voice=specials[lang][0])
        ii += 1
voice_commands('OpenTX')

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

# for audio_freq in (22,24,32,44,48):
#     for rate in (8, 16):
#         for duo in ('mono', 'stereo'):
#             get_wav('Test', '0000_%i_%02i_%s' % (audio_freq, rate, duo), directory='Format_Tests', voice_format='%ikHz_%ibit_%s' % (audio_freq, rate, duo))