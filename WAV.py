import requests
import os
from misc import mkdir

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

def get_wav(Text, filename=None, directory='.', country=voice_setup[0], voice=voice_setup[1]):
    mkdir(directory)
    if filename is None:
        filename = Text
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
        with open(filename, 'wb') as f:
            f.write(sound.content)



flight_modes = (
    'Speed', 'Thermal', 'Default', 'Acro', 'Climb', 'Launch', 'Take-Off', 'Cruise', 'Landing',
    'Horizon Mode', 'Normal', 'Hover', 'Distance', 'Aerobatic', 'Acrobatic', 'Turtle Mode', 'Angle Mode'
)
for FM in flight_modes:
    Text = FM
    filename = 'FM_%s' % FM.lower()
    get_wav(Text, filename, directory='FM')

for ii in range(4):
    for n in range(10):
        n = '%i' % (10**ii * n)
        get_wav(n, directory='num')

APs = {
    'manual': 'manual',
    'FBWA': 'Fly by wire A',
    'FBWB': 'Fly by wire B',
    'autotune': 'Auto Tune',
    'RTH': 'Return to Home',
}
for AP in APs:
    filename = 'AP_%s' % AP.replace(' ', '')
    get_wav(APs[AP], filename, directory='AP')

units = {
    'mAh': 'milli Amp hours',
    'V': 'Volts',
    'A': 'Ampere',
}
for unit in units:
    get_wav(units[unit], filename=unit, directory='units')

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


