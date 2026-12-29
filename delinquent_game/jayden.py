"""You're Jayden (the user, 2026-12-26), as in the anime: his voice is kid 2, with breath in it.
He says what you pick in a conversation out loud before they answer, and, on "a lot" (the main
menu's Jayden talks), he reacts to what happens and talks to himself as he goes, the way the lead
in a crime game does.
"""

VOICE = 2  # ReLoq C's kid 2, as JAYDEN in the anime
BREATH = 55  # as in the anime
QUIET = 7.0  # seconds at least between one remark of his and the next
MUTTER = (35.0, 70.0)  # seconds between talking to himself, when nothing's going on
NEVER, CONVERSATIONS, A_LOT = 0, 1, 2

# What happened -> what he says about it.
SAYS = {
    "wall": [
        "Who put a wall there.", "Wall. Cool. Love that.", "That wall's new. That wall's been there forever.", "Fuck you wall.",
        "Okay. That's a wall. I knew that.",
    ],
    "barricade": ["That machine is mine now. That door is mine now.", "Try it. Try and get in.", "I just moved a vending machine. Blind. Put that on my transcript."],
    "on_air": ["Is this thing on.", "Oh he is so mad.", "Good morning school."],
    "caught": [
        "Bro that was my good one.", "He's got a whole drawer. He's building a collection.", "That's theft. I'm calling my lawyer. I don't have a lawyer.",
        "Fuck. Okay. My TVI has more.", "Every time. Every damn time.",
    ],
    "flutes_after": [
        "Oh shit. Not the flutes.", "Not today flutes. Not today.", "Why is it always flutes. Why is it never the tubas.", "Run Jayden. Run.",
        "Ladies please. I'm a busy man.",
    ],
    "flutes_escaped": [
        "Flute section zero. Jayden one.", "Get some cardio ladies.", "Too fast. Too blind. Too beautiful.", "Bye flutes. Practice your scales.",
        "That's right. Nobody catches Jayden.",
    ],
    "flutes_caught": [
        "This is assault with a Sharpie.", "Not the cane. Anything but the cane.", "Okay this is happening. This is my life now.",
        "Is it at least in tune.",
    ],
    "flutes_lie": ["I have a girlfriend. She's in Canada. She's very real.", "My girlfriend. Yeah. She's. Yeah.", "I have a girlfriend and she's a black belt."],
    "flutes_true": ["I have a girlfriend. Her name's Paige. She plays flute. Better than you.", "Paige is my girl. Back up.", "Taken ladies. By a flute. One of your own."],
    "big_hit": [
        "Oh. That's a cloud. That's weather.", "Holy shit I can taste colors.", "That's the one. That's the one right there.", "My lungs said thank you.",
        "Mango. Sweet sweet mango.",
    ],
    "fight_won": [
        "Stay down. I can hear you getting up.", "That's what the cane's for bitch.", "Didn't even have to see that.", "Who's next. Nobody. Cool.",
    ],
    "fight_lost": ["Okay. Ow. Okay.", "I meant to do that. I'm resting.", "Fuck. Everybody heard that.", "That's fine. My face was ugly anyway."],
    "fire_alarm": [
        "Oh hell yeah. Fire drill.", "My ears. My fucking ears.", "Is it real. It smells like mango. It's not real.", "Somebody pulled it. Legend.",
    ],
    "late": ["Late again. Love that for me.", "Halls are empty. Perfect.", "The bell can wait. The bell's not my boss."],
    "principal": ["Those shoes. Hide everything.", "Hard shoes. Act normal. What's normal.", "Click click click. That's the principal. Be cool.", "Shit shit shit. Shoes."],
    "paige": ["Shit. That's Paige. Be cool. Be so cool.", "Paige is right there. Don't say anything stupid.", "That's Paige. Okay. Breathe. Through the nose."],
    "paige_mine": ["That's my girl.", "Paige. Hey you.", "There she is."],
    "number": ["Got her number. Got her number!", "I'm in. I'm in her phone.", "Okay. Okay okay okay."],
    "dating": ["Jayden has a girlfriend. Jayden has a girlfriend!", "She said yes. She said yes! Somebody hold me.", "I'm somebody's boyfriend. Holy shit."],
    "turned_down": ["Okay. Ouch. Okay.", "That's fine. It's a process.", "Not yet. Not yet means later. Right."],
}

# The room he's just come into -> what he thinks of it.
ROOMS = {
    "school": ["Hallway. Smells like body spray and fear.", "Back in the hallway.", "Hallway. Somebody's eating Hot Cheetos. I can hear it."],
    "cafeteria": ["Cafeteria. Something in here is fried and it isn't food.", "Lunch. The best class.", "Cafeteria. Loud as shit."],
    "bathroom": ["Bathroom. Office hours.", "The bathroom. My second home.", "Smells like somebody lost a fight in here."],
    "office": ["TVI office. Home sweet home.", "My TVI's office. Nobody looks in here.", "The office. Safe."],
    "club": ["Braille club. Most dangerous club in this school.", "Braille club. Everybody act literate."],
    "gym": ["Gym. Squeaky shoes everywhere.", "The gym. Don't let Coach see you."],
    "bleachers": ["Behind the bleachers. Nobody knows what goes on back here. I know.", "Bleachers. Private."],
    "principal": ["His office. Smells like coffee and power.", "The principal's office. And he's not in it.", "Oh this is his chair. This is a good chair."],
    "music": ["Music room. Hi Dr. McMillan. Don't vape. Don't vape.", "The piano's in here. Don't play it. The flutes."],
    "locker": ["Locker room. Smells like feet and bad decisions.", "Fight club. I'm not supposed to talk about it. I'm gonna talk about it.", "The locker room. Somebody's crying in the showers. It's fine."],
    "band": ["Band hall. Spit valves. Gross.", "Band hall. Somebody's tuba is breathing."],
    "street": ["Outside. Listen twice.", "Street. Cars. Don't die."],
    "house": ["Home.", "Home. Something smells like chili."],
}

# Talking to himself, when nothing's going on: some of it anywhere, the rest only where it makes
# sense (the user, 2026-12-29: at lunch and at home he said he should be in class).
MUTTERING = [
    "Who got a charger. Somebody got a charger.", "I'm hungry. I'm always hungry.", "I'm a menace. A polite menace.",
    "Mango. I need mango.", "What's the move. It's always a move.",
]
MUTTERING_AT = {
    "skipping": [  # school, in the period of a class he's not in
        "I should be in class. I ain't gon be.", "What period is it. Fuck it. It's my period.",
        "I could go to class. I could. I ain't. But I could.", "Halls this empty mean I'm late. Love that for me.",
    ],
    "school": [  # school, between classes, before and after
        "Ninety nine problems and all of them wear hard shoes.", "If I fall down them stairs I'm suing.",
        "My cane got more phone numbers than me.", "Tap tap tap. Ain't nobody here. Cool.",
    ],
    "lunch": [
        "Lunch. The only class I never miss.", "Somebody finna leave a tray. I can feel it.",
        "What they serving. Don't tell me. I can smell it.", "Twenty minutes of freedom. Use it wisely Jayden.",
    ],
    "home": [
        "Home. No bells. No hard shoes.", "Mom on the couch again. Living her best life.",
        "Is it chili again. It's chili again.", "My bed's right there. My bed's calling me.",
    ],
    "out": [
        "Outside. Listen twice. Cross once.", "Ain't no bells out here.", "Cars everywhere. Don't die Jayden.",
        "Fresh air. Kinda. It smells like a bus.",
    ],
}
MUTTERING_HIGH = ["Wait. Do fish know they wet.", "The floor talking to me. Shut up floor.", "What if the floor is the ceiling.", "My hands are so far away."]
MUTTERING_PAIGE = ["Paige plays flute. Flute's cool. Flute is so cool.", "Should I text Paige. Don't text Paige. Text Paige.", "What does Paige like. Mango. She thinks nobody knows."]
MUTTERING_MINE = ["I've got a girlfriend. Me. Jayden.", "Paige thinks I'm funny. Paige has taste.", "I should get Paige something. Something mango."]


def mode(app):
    return max(NEVER, min(A_LOT, int(app.setting("jayden"))))
