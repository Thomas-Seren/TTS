import requests
import os
from misc import mkdir
import pandas
import librosa
import soundfile as sf
import shutil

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


def get_wav(Text, filename=None, directory='.', country=voice_setup[0], voice=voice_setup[1], replace=True, voice_format='32khz_16bit_mono'):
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
                sr = int(voice_format.split('khz')[0])*1000
                remove_empty_bits(filename, sr)
            pass
        else:
            raise Exception('\tRequests above limit!\nSolution:\tContinue Tomorrow!')
    return filename


def remove_empty_bits(filename, sr):
    audio, sr = librosa.load(filename, sr=sr)
    clip = librosa.effects.trim(audio)
    sf.write(filename, clip[0], sr)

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
    filename = FM.lower()
    if 'fly by wire ' in filename:
        filename = 'FBW%s' % filename.replace('fly by wire ', '').capitalize()
    if 'return to ' in filename:
        filename = 'RT%s' % filename.replace('return to ', '')[0].capitalize()
    filename = '0FM_%s' % filename

    filename_JETI = get_wav(Text, filename, directory='audio_JETI')
    filename_OpenTX = os.path.join('audio_OpenTX', 'fm' + filename_JETI.split(os.sep)[1][4:8]+'.wav')
    shutil.copyfile(filename_JETI, filename_OpenTX)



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
            directory = 'audio_JETI'
            replace = True
            filename = '2%s' % filename
        get_wav(Text, filename, directory=directory, replace=replace)
    return ii_API


get_wav('Terminate Terminate Terminate', 'terminate', 'FLEXOP')
get_wav('Autopilot One', 'AP1', 'FLEXOP')
get_wav('Autopilot Two', 'AP2', 'FLEXOP')

for num, numi in zip(('One', 'Two', 'Three', 'Four'), range(1, 5)):
    get_wav('Flaps %s' % num, 'Flap%i' % numi, 'FLEXOP')
for Text in (
        'Warning', 'too', 'low', 'high', 'Altitude', 'AirSpeed', 'Distance', 'Alarm', 'bad', 'Elevation', 'Receiver',
        'Reception', 'critical', 'RX1', 'RX2', 'RXNG', 'Fuel', 'Battery1', 'Battery2', "O",
):
    get_wav(Text, Text, 'FLEXOP')
for hilo in ('high', 'low'):
    for Attr in ('Altitude', 'AirSpeed', 'Distance', 'Fuel', 'Battery1', 'Battery2', 'Elevation',):
        get_wav("%s %s" % (hilo, Attr), "%s%s" % (hilo, Attr), "FLEXOP")
for crit in ('bad', 'critical'):
    for num in ('1', '2', '3', 'all'):
        if num == '1':
            rxn = ''
        else:
            rxn = 's'
        get_wav('%s Reception %s Receiver%s' % (crit, num, rxn), "RX%s%s" % (crit[:4], num[0]), "FLEXOP")
        get_wav('%s Reception' % crit, "RX%s" % crit[:4], "FLEXOP")


voice_commands('command_list', voices=False)
voice_commands('JETI')

def multi(source, multis):
    for line in textlines(source):
        filename, textbase = line.split(';')
        for mult in multis:
            fn = '1%s%s' % (filename, mult)
            get_wav('%s %s' % (textbase, multis[mult]), fn, directory='audio_JETI')
            shutil.copyfile(os.path.join('audio_JETI', fn + '.wav'), os.path.join('audio_OpenTX', fn[1:7] + '.wav'))
    return ii_API


multi('up_down', {'dn': 'down', 'up': 'up'})
multi('up_down', {'rt': 'retracted', 'ex': 'extracted'})
multi('on_off', {'on': 'on', 'off': 'off', 'idl': 'idle'})
# multi('high_low', {'hi': 'high', 'lo': 'low'})

for line in textlines('Hi_Lo_Warning.txt'):
    filename, textbase = line.split(';')
    for hilo in ('high', 'low'):
        filename_JETI = get_wav('Warning!%s %s' % (hilo, textbase), '0W%s_%s' % (hilo[:2], filename,), directory='audio_JETI')
        filename_OpenTX = os.path.join('audio_OpenTX', filename_JETI.split(os.sep)[1].split('.wa')[0].replace('_','')[1:7]+'.wav')
        shutil.copyfile(filename_JETI, filename_OpenTX)
for line in textlines('Warning'):
    filename_JETI = get_wav('Warning!%s' % line, '0W_%s' % line, directory='audio_JETI')
    filename_OpenTX = os.path.join('audio_OpenTX', filename_JETI.split(os.sep)[1].split('.wa')[0].replace('_', '')[1:7] + '.wav')
    shutil.copyfile(filename_JETI, filename_OpenTX)
for line in textlines('DR'):
    for dr in ('full', 'reduced'):
        filename_JETI = get_wav('%s: %s travel' % (line, dr), '1DR%s_%s' % (dr[:3], line[:3]), directory='audio_JETI')
        filename_OpenTX = os.path.join('audio_OpenTX', 'R' + filename_JETI.split(os.sep)[1].split('.wa')[0].replace('_','')[3:8]+'.wav')
        shutil.copyfile(filename_JETI, filename_OpenTX)
for arm in ('armed', 'disarmed', 'prearmed'):
    filename = 'arm_' + arm
    filename_JETI = get_wav(arm, filename=filename, directory='audio_JETI')
    filename_OpenTX = os.path.join('audio_OpenTX', filename.replace('_','')[:6] + '.wav')
    shutil.copyfile(filename_JETI, filename_OpenTX)

for ii in range(0, 11):
    if ii == 1:
        m = ''
    else:
        m = 's'
    get_wav('%i Minute%s' % (ii, m), '%imin' % ii, 'audio_JETI')
    get_wav('%i' % ii, '%i' % ii, 'audio_JETI')
for ii in range(1, 6):
    get_wav('%i Seconds' % (ii*10), '%isec' % (ii*10), 'audio_JETI')

specials = {
    'de': (
        'de-de', 'Lina',
        (
            'Throttel Warnung!',
            'Aufwachen!',
            'Mann Mann Mann Mann Mann!',
        )
    ),
    'en': (
        'en-ca', 'Clara',
        (
            'Pull UP',
            'Terrain',
            'Welcome Thomas, have a good flight!',
        )
    )
}
ii = 1
for lang in specials:
    for special in specials[lang][2]:
        filename = 'xSP_%02i' % ii
        get_wav(special, filename, directory='audio_JETI', country=specials[lang][0], voice=specials[lang][0])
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
