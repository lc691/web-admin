
"""Curated genre-aware title and artist vocabulary for the local hybrid engine."""

# Genre-specific pairs are deliberately curated rather than freely cross-combined.
# Each title is exactly two words. The generator still applies normalization,
# duplicate checks and a lightweight linguistic/genre quality score.
GENRE_PAIRS = {
    "POP": [
        ("Neon", "Hearts"), ("Golden", "Memories"), ("Summer", "Dreams"),
        ("Velvet", "Lights"), ("Midnight", "Echo"), ("Electric", "Feelings"),
        ("Endless", "Tonight"), ("Crystal", "Skies"), ("Dancing", "Shadows"),
        ("Starlit", "Wishes"), ("Silver", "Lining"), ("Wild", "Hearts"),
        ("Radiant", "Days"), ("Hidden", "Paradise"), ("Beautiful", "Chaos"),
    ],
    "ROMANTIC": [
        ("Tender", "Promises"), ("Velvet", "Kisses"), ("Endless", "Devotion"),
        ("Golden", "Love"), ("Silent", "Embrace"), ("Midnight", "Romance"),
        ("Eternal", "Hearts"), ("Gentle", "Whispers"), ("Heavenly", "Touch"),
        ("Precious", "Moments"), ("Crimson", "Desire"), ("Forever", "Yours"),
    ],
    "HEARTBREAK": [
        ("Broken", "Promises"), ("Fading", "Memories"), ("Lonely", "Hearts"),
        ("Silent", "Goodbye"), ("Distant", "Lovers"), ("Empty", "Rooms"),
        ("Fallen", "Tears"), ("Midnight", "Regrets"), ("Shattered", "Dreams"),
        ("Last", "Goodbye"), ("Wasted", "Love"), ("Hollow", "Feelings"),
    ],
    "EMOTIONAL": [
        ("Fragile", "Hearts"), ("Fading", "Light"), ("Silent", "Tears"),
        ("Hidden", "Pain"), ("Endless", "Longing"), ("Gentle", "Healing"),
        ("Distant", "Memories"), ("Fallen", "Angels"), ("Tender", "Scars"),
        ("Quiet", "Storms"), ("Heavy", "Silence"), ("Wounded", "Souls"),
    ],
    "MELANCHOLIC": [
        ("Winter", "Rain"), ("Distant", "Shadows"), ("Fading", "Sunlight"),
        ("Silent", "Streets"), ("Lonely", "Moonlight"), ("Grey", "Skies"),
        ("Midnight", "Solitude"), ("Empty", "Hallways"), ("Velvet", "Sorrow"),
        ("Autumn", "Memories"), ("Cold", "Echoes"), ("Quiet", "Goodbye"),
    ],
    "INSPIRATIONAL": [
        ("Rising", "Higher"), ("Brave", "Tomorrow"), ("Golden", "Pathway"),
        ("Infinite", "Courage"), ("New", "Beginnings"), ("Shining", "Victory"),
        ("Fearless", "Dreams"), ("Stronger", "Together"), ("Radiant", "Hope"),
        ("Limitless", "Hearts"), ("Beyond", "Today"), ("Unbroken", "Spirit"),
    ],
    "EDM": [
        ("Electric", "Pulse"), ("Neon", "Lights"), ("Rapid", "Fire"),
        ("Cosmic", "Drop"), ("Midnight", "Rave"), ("Digital", "Dreams"),
        ("Endless", "Energy"), ("Bass", "Fever"), ("Future", "Motion"),
        ("Laser", "Hearts"), ("Voltage", "Rush"), ("Strobe", "Paradise"),
    ],
    "DANCE": [
        ("Golden", "Rhythm"), ("Body", "Language"), ("Electric", "Motion"),
        ("Summer", "Groove"), ("Midnight", "Dancing"), ("Fever", "Tonight"),
        ("Velvet", "Rhythm"), ("Disco", "Dreams"), ("Neon", "Fever"),
        ("Endless", "Movement"), ("Wild", "Celebration"), ("Feel", "Alive"),
    ],
    "REGGAE": [
        ("Island", "Sunrise"), ("Golden", "Freedom"), ("Easy", "Living"),
        ("Rasta", "Vibration"), ("Ocean", "Breeze"), ("Positive", "Energy"),
        ("Jah", "Guidance"), ("Summer", "Roots"), ("Natural", "Mystic"),
        ("One", "Love"), ("Peaceful", "Journey"), ("Sunshine", "Melody"),
    ],
    "CINEMATIC": [
        ("Silent", "Kingdom"), ("Eternal", "Empire"), ("Crimson", "Horizon"),
        ("Fallen", "Kingdom"), ("Hidden", "Universe"), ("Ancient", "Echoes"),
        ("Final", "Awakening"), ("Golden", "Odyssey"), ("Frozen", "Throne"),
        ("Infinite", "Beyond"), ("Distant", "Galaxy"), ("Mystic", "Legacy"),
    ],
    "DARK": [
        ("Crimson", "Shadows"), ("Silent", "Abyss"), ("Hollow", "Night"),
        ("Black", "Paradise"), ("Fallen", "Empire"), ("Midnight", "Phantom"),
        ("Broken", "Halo"), ("Eternal", "Darkness"), ("Haunted", "Dreams"),
        ("Wicked", "Whispers"), ("Hidden", "Secrets"), ("Cold", "Revenge"),
    ],
    "NATURE": [
        ("Ocean", "Whispers"), ("Silver", "River"), ("Wild", "Flowers"),
        ("Autumn", "Leaves"), ("Golden", "Sunrise"), ("Winter", "Wilderness"),
        ("Crystal", "Water"), ("Mountain", "Breeze"), ("Silent", "Forest"),
        ("Starlit", "Ocean"), ("Dancing", "Rain"), ("Summer", "Fields"),
    ],
}
GENRE_LABELS = {
    "ALL": "Semua Genre", "POP": "Pop", "ROMANTIC": "Romantic",
    "HEARTBREAK": "Heartbreak", "EMOTIONAL": "Emotional",
    "MELANCHOLIC": "Melancholic", "INSPIRATIONAL": "Inspirational",
    "EDM": "EDM", "DANCE": "Dance", "REGGAE": "Reggae",
    "CINEMATIC": "Cinematic", "DARK": "Dark", "NATURE": "Nature",
}

FIRST_NAMES_P = ["Amelia","Olivia","Sophia","Isabella","Ava","Mia","Ella","Luna","Aria","Chloe","Grace","Lily","Nora","Aurora","Layla","Stella","Hazel","Ivy","Ruby","Elena","Maya","Clara","Naomi","Zara","Elise","Freya","Alice","Violet","Sienna","Leah","Iris","Celine","Elora","Serena","Mila","Alina","Rosalie","Talia","Daphne","Noelle"]
FIRST_NAMES_L = ["Adrian","Ethan","Noah","Liam","Lucas","Oliver","Mason","Elijah","James","Henry","Leo","Julian","Caleb","Isaac","Nathan","Gabriel","Daniel","Aaron","Ryan","Miles","Theodore","Felix","Oscar","Dylan","Evan","Arthur","Sebastian","Logan","Roman","Kai","Jasper","Silas","Elliot","Nathaniel","Rowan","Declan","Leon","Asher","Damian","Ezra"]
MIDDLE_NAMES_P = ["Rose","Marie","Grace","Jane","Skye","Belle","Hope","Faith","Rae","June","Mae","Claire","Elise","Pearl","Faye","Joy","Dawn","Iris","Louise","Anne"]
MIDDLE_NAMES_L = ["James","Alexander","Thomas","Michael","David","Joseph","William","George","Edward","Lee","Reed","Blake","Jude","Cole","Ray","Dean","Miles","Quinn","Sage","River"]
LAST_NAMES = ["Carter","Sullivan","Bennett","Parker","Morgan","Hayes","Brooks","Reynolds","Foster","Mitchell","Collins","Cooper","Murphy","Bishop","Turner","Warren","Harrison","Ellis","Bailey","Anderson","Walker","Perry","Morrison","Dawson","Crawford","Fletcher","West","Harper","Sinclair","Prescott","Sterling","Monroe","Everett","Callahan","Whitmore","Kingsley","Avery","Donovan","Maddox","Briar"]


# Larger controlled vocabulary: 10 descriptors x 15 compatible concepts per genre.
# This provides sufficient variety for larger batches while retaining genre relevance.
GENRE_ADJECTIVES = {
 "POP": ["Golden","Neon","Summer","Velvet","Electric","Crystal","Wild","Radiant","Endless","Starlit"],
 "ROMANTIC": ["Tender","Eternal","Golden","Velvet","Gentle","Heavenly","Precious","Crimson","Silent","Endless"],
 "HEARTBREAK": ["Broken","Fading","Lonely","Silent","Distant","Empty","Fallen","Shattered","Wasted","Hollow"],
 "EMOTIONAL": ["Fragile","Fading","Silent","Hidden","Endless","Gentle","Distant","Tender","Quiet","Wounded"],
 "MELANCHOLIC": ["Winter","Distant","Fading","Silent","Lonely","Grey","Midnight","Velvet","Autumn","Cold"],
 "INSPIRATIONAL": ["Rising","Brave","Golden","Infinite","Shining","Fearless","Stronger","Radiant","Limitless","Unbroken"],
 "EDM": ["Electric","Neon","Rapid","Cosmic","Midnight","Digital","Endless","Future","Laser","Voltage"],
 "DANCE": ["Golden","Electric","Summer","Midnight","Velvet","Disco","Neon","Endless","Wild","Rhythm"],
 "REGGAE": ["Island","Golden","Easy","Rasta","Ocean","Positive","Natural","Summer","Peaceful","Sunshine"],
 "CINEMATIC": ["Silent","Eternal","Crimson","Fallen","Hidden","Ancient","Final","Golden","Frozen","Mystic"],
 "DARK": ["Crimson","Silent","Hollow","Black","Fallen","Midnight","Broken","Eternal","Haunted","Wicked"],
 "NATURE": ["Ocean","Silver","Wild","Autumn","Golden","Winter","Crystal","Mountain","Silent","Starlit"],
}
GENRE_NOUNS = {
 "POP": ["Hearts","Memories","Dreams","Lights","Stories","Feelings","Wishes","Skies","Rhythm","Paradise","Moments","Secrets","Miracles","Melody","Tonight"],
 "ROMANTIC": ["Promises","Kisses","Devotion","Love","Embrace","Romance","Hearts","Whispers","Touch","Moments","Desire","Forever","Affection","Destiny","Beloved"],
 "HEARTBREAK": ["Promises","Memories","Hearts","Goodbye","Lovers","Rooms","Tears","Regrets","Dreams","Love","Feelings","Silence","Letters","Shadows","Rain"],
 "EMOTIONAL": ["Hearts","Light","Tears","Pain","Longing","Healing","Memories","Angels","Scars","Storms","Silence","Souls","Hope","Echoes","Dreams"],
 "MELANCHOLIC": ["Rain","Shadows","Sunlight","Streets","Moonlight","Skies","Solitude","Sorrow","Memories","Echoes","Goodbye","Silence","Autumn","Night","Dreams"],
 "INSPIRATIONAL": ["Higher","Tomorrow","Pathway","Courage","Beginnings","Victory","Dreams","Together","Hope","Hearts","Today","Spirit","Freedom","Strength","Wings"],
 "EDM": ["Pulse","Lights","Fire","Drop","Rave","Dreams","Energy","Fever","Motion","Hearts","Rush","Paradise","Frequency","Beats","Euphoria"],
 "DANCE": ["Rhythm","Language","Motion","Groove","Dancing","Tonight","Disco","Dreams","Fever","Movement","Celebration","Alive","Beats","Bodies","Energy"],
 "REGGAE": ["Sunrise","Freedom","Living","Vibration","Breeze","Energy","Guidance","Roots","Mystic","Love","Journey","Melody","Sunshine","Unity","Rivers"],
 "CINEMATIC": ["Kingdom","Empire","Horizon","Shadows","Universe","Echoes","Awakening","Odyssey","Throne","Legacy","Galaxy","Destiny","Prophecy","Reign","Eternity"],
 "DARK": ["Shadows","Abyss","Night","Paradise","Empire","Phantom","Halo","Darkness","Dreams","Whispers","Secrets","Revenge","Silence","Eclipse","Sorrow"],
 "NATURE": ["Whispers","River","Flowers","Leaves","Sunrise","Wilderness","Water","Breeze","Forest","Ocean","Rain","Fields","Mountains","Meadow","Skies"],
}

GENRE_EXTRA_ADJECTIVES = {
 'POP': ['Fresh', 'Bright', 'Shining', 'Dreamy', 'Sweet', 'Catchy', 'Modern', 'Lovely', 'Radiant', 'Playful', 'Timeless', 'Happy', 'Lively', 'Breezy'],
 'ROMANTIC': ['Adoring', 'Passionate', 'Devoted', 'Loving', 'Endless', 'Sincere', 'Intimate', 'Warm', 'Beautiful', 'Dreamy', 'Faithful', 'Blissful', 'Sweetlasting'],
 'HEARTBREAK': ['Torn', 'Lost', 'Bitter', 'Bleeding', 'Wasted', 'Brokenhearted', 'Forsaken', 'Unsaid', 'Forgotten', 'Fading', 'Ruined', 'Unspoken', 'Regretful'],
 'EMOTIONAL': ['Deep', 'Raw', 'Unspoken', 'Restless', 'Aching', 'Healing', 'Fragile', 'Vulnerable', 'Burning', 'Uncertain', 'Hopeful', 'Heavy', 'Unheard'],
 'MELANCHOLIC': ['Blue', 'Hazy', 'Faint', 'Dusky', 'Faded', 'Rainy', 'Quiet', 'Lonesome', 'Misty', 'Pale', 'Frozen', 'Dim', 'Forgotten', 'Somber'],
 'INSPIRATIONAL': ['Fearless', 'Bold', 'Unstoppable', 'Victorious', 'Unafraid', 'Mighty', 'Rising', 'Brighter', 'Stronger', 'Boundless', 'Hopeful', 'Limitless'],
 'EDM': ['Hyper', 'Turbo', 'Atomic', 'Sonic', 'Hypnotic', 'Dynamic', 'Explosive', 'Digital', 'Electric', 'Futuristic', 'Euphoric', 'Massive', 'Kinetic'],
 'DANCE': ['Funky', 'Groovy', 'Hypnotic', 'Rhythmic', 'Shimmering', 'Vibrant', 'Happy', 'Lively', 'Tropical', 'Dynamic', 'Euphoric', 'Magnetic'],
 'REGGAE': ['Jamaican', 'Irie', 'Blessed', 'Mellow', 'Rooted', 'Sunny', 'Peaceful', 'Tropical', 'Natural', 'Positive', 'Uplifting', 'Spiritual'],
 'CINEMATIC': ['Epic', 'Majestic', 'Mythic', 'Sacred', 'Ancient', 'Distant', 'Celestial', 'Forgotten', 'Legendary', 'Fateful', 'Timeless', 'Grand'],
 'DARK': ['Sinister', 'Wicked', 'Haunted', 'Cursed', 'Bleak', 'Twisted', 'Shadowed', 'Nameless', 'Ruthless', 'Grim', 'Forbidden', 'Doomed', 'Eerie'],
 'NATURE': ['Misty', 'Floral', 'Verdant', 'Blooming', 'Breezy', 'Rustic', 'Earthly', 'Leafy', 'Rainwashed', 'Sunlit', 'Coastal', 'Lunar', 'Wild'],
}
GENRE_EXTRA_NOUNS = {
 'POP': ['Anthem', 'Colors', 'Summerlights', 'Daydreams', 'Fireworks', 'Starlight', 'Sunshine', 'Paradise', 'Butterflies', 'Newday', 'Fever', 'Magic'],
 'ROMANTIC': ['Soulmates', 'Sweetheart', 'Affection', 'Yearning', 'Promise', 'Darling', 'Beloved', 'Caress', 'Eternity', 'Valentine', 'Serenade'],
 'HEARTBREAK': ['Heartache', 'Farewell', 'Absence', 'Distance', 'Regrets', 'Ruins', 'Fragments', 'Goodbyes', 'Ache', 'Letters', 'Memories'],
 'EMOTIONAL': ['Truth', 'Scars', 'Feelings', 'Healing', 'Confessions', 'Fragility', 'Mercy', 'Surrender', 'Loneliness', 'Courage', 'Tears'],
 'MELANCHOLIC': ['Twilight', 'Drizzle', 'Raindrops', 'Stillness', 'Bluehour', 'Dusk', 'Shadows', 'Loneliness', 'Reverie', 'Remembrance'],
 'INSPIRATIONAL': ['Triumph', 'Courage', 'Horizons', 'Breakthrough', 'Resilience', 'Purpose', 'Journey', 'Tomorrow', 'Greatness', 'Wings'],
 'EDM': ['Frequency', 'Synthwave', 'Bassline', 'Overdrive', 'Aftershock', 'Euphoria', 'Firestorm', 'Stimulation', 'Momentum', 'Rapture'],
 'DANCE': ['Dancefloor', 'Celebration', 'Footsteps', 'Motion', 'Fever', 'Groove', 'Party', 'Rhythm', 'Spotlight', 'Movement'],
 'REGGAE': ['OneLove', 'Harmony', 'Zion', 'Babylon', 'Sunshine', 'Blessing', 'Freedom', 'Roots', 'Togetherness', 'Goodvibes'],
 'CINEMATIC': ['Chronicles', 'Kingdoms', 'Legends', 'Prophecy', 'Odyssey', 'Eternity', 'Awakening', 'Ascension', 'Dominion', 'Destiny'],
 'DARK': ['Nightfall', 'Nightmare', 'Oblivion', 'Vengeance', 'Madness', 'Chaos', 'Abyss', 'Dread', 'Secrets', 'Ruins', 'Eclipse'],
 'NATURE': ['Wildflowers', 'Waterfalls', 'Rainforest', 'Starlight', 'Moonrise', 'Sunbeams', 'Evergreen', 'Seabreeze', 'Wildwood', 'Meadow'],
}

# Supplemental vocabulary expands each category for large batches.
for _genre in GENRE_PAIRS:
    GENRE_EXTRA_ADJECTIVES[_genre].extend(['Bright', 'Fierce', 'Soft', 'Restless', 'Daring', 'Luminous', 'Hidden', 'Gentle', 'Infinite', 'Radiant'])
    GENRE_EXTRA_NOUNS[_genre].extend(['Echoes', 'Wonders', 'Destiny', 'Whispers', 'Reflections', 'Horizons', 'Moments', 'Secrets', 'Melodies', 'Dreamscape'])
