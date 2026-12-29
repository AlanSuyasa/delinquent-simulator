"""The story's telling (the user, 2026-12-29: "we need a lot of exposition... It's very rough right now").

PROLOGUE is read on the very first day, before anything, when Story scrolls is off; with it on, the
crawl CRAWLS["first_day"] is shown instead. INTRO sets the scene when a mission starts,
before its first goal. AFTER is told when one is done, on top of its own done line: the story so far,
which the Missions app reads back. NO_VAPES is what you hear reaching for a vape you haven't got.

Second person and plain. Few commas: the voices stop at every one.
"""

from .story_scenes import SCENES

PROLOGUE = [
    "Your name is Jayden. You're sixteen and you're blind. You have been since you were born, so it's just how things are.",
    "This is your first day at a new school. The district sends its blind students here, because this is where the vision program is. There are two of you. The other is Alena. She's seventeen and the only other blind kid in the district, so your mom got you two in touch just for the hell of it. Now she's your friend. The program is one office and one teacher of the visually impaired. Your TVI. Everybody calls her Mama Johnson.",
    "Your twin sister goes to Catholic school across town. Your mom drove you this morning in her nice car and told you to have fun. She means it. She's very chill. She doesn't have to work. Your dad sends a lot of money from Hammer, the medical company he runs, and that's about all he sends.",
    "You have a plan for this school. Do your work. Go home. Don't get in trouble. You're the blind kid with the cane. Nobody's going to look at you twice.",
    "You don't vape. You've never touched one. You've heard plenty about it though.",
    "Left and Right walk. F1 says the keys. The cane finds edges and ladders for you, and the stairs ding when it touches them. You're at the front doors. First period starts in two minutes.",
]

# The crawls (crawl.py): a line at a time up the screen, the world stopped. "" is a beat.
# Keyed by the mission they open, and "the_end". (title, [lines])
CRAWLS = {
    "first_day": ("Act 1. The blind kid", [
        "Your name is Jayden.",
        "You're sixteen. You're blind. You have been since the day you were born.",
        "That's all anyone ever knows about you.",
        "That's all they will ever know.",
        "",
        "People see the cane before they see you. Then they stop looking.",
        "They talk slower. They talk louder. They say excuse me when you're not even in the way.",
        "Teachers give you extra time. Kids give you the whole hallway.",
        "Nobody asks what you're thinking. Nobody has ever asked.",
        "",
        "Today you start at a new school.",
        "The district sends its blind students here. There are two of you in the whole district. You and Alena.",
        "Alena is seventeen and takes college classes and is the only other blind kid anybody around here knows.",
        "Your mom found that out and got her number and put you two in a group chat. Just for the hell of it.",
        "It worked. She's your friend now. Your mom will never let you forget it.",
        "They call it the vision program. It's one office and one teacher of the visually impaired.",
        "Your TVI. Everybody calls her Mama Johnson.",
        "",
        "Your mom drove you in this morning. She told you to have fun. She meant it.",
        "She doesn't work. She doesn't have to. Your dad runs Hammer, the medical company, and he sends money every month instead of himself.",
        "Your twin sister goes to Catholic school across town. She's the one who gets in trouble. That's how it's always been.",
        "",
        "You have a plan for this place.",
        "Do your work. Go home. Don't get in trouble.",
        "You don't vape. You've never touched one.",
        "You're the blind kid with the cane.",
        "What are you going to do? You're blind.",
        "",
        "You're standing at the front doors. Behind them it's loud.",
    ]),
    "tactile": ("Act 2. On the payroll", [
        "Mama Johnson didn't call the principal.",
        "She didn't call your mom.",
        "She said good. You're not a narc.",
        "Then she put your hand on volume 23 of a braille encyclopedia and told you to open it.",
        "",
        "Every vape in this school comes out of that book.",
        "The embosser in her office is the loudest machine in the building. Nobody hears anything over it. That's why it's always running.",
        "She's been a TVI twenty six years. Nobody has ever suspected her.",
        "Nobody suspects you either.",
        "",
        "A blind kid carrying a braille book down a hallway is the most normal thing in the world.",
        "Nobody stops him. Nobody looks in the bag. Nobody even sees him.",
        "That's not a problem any more.",
        "That's the job.",
    ]),
    "middleman": ("Act 3. No blind ban", [
        "The ring is running and you're part of it.",
        "Deliveries in the morning. Big Mark's box when it comes. Tyler chasing geese all over the school.",
        "",
        "And then there's Henley.",
        "Henley asks a lot of questions. Henley hits whatever you're holding. Henley tells everybody he's your friend.",
        "Henley also says the plugs around here won't sell to blind kids.",
        "He says there's a rule. A blind ban. They don't endorse that.",
        "But he'll buy for you. All you have to do is pay him first.",
        "",
        "You've been blind your whole life.",
        "You have never once heard of a blind ban.",
        "Mama Johnson hasn't either.",
    ]),
    "notebook": ("Act 4. Hostile environment", [
        "Henley is finished. The whole school heard him say it in his own voice.",
        "He doesn't go in the bathroom any more.",
        "",
        "But somebody told Jackson about you before Henley went.",
        "Jackson is a freshman. Jackson is the hall monitor. Jackson has a lanyard and he loves it more than anything.",
        "He wants to catch a dealer so bad you can hear it when he breathes.",
        "He writes everything down in a notebook. He never puts it down.",
        "",
        "Nobody listens to Jackson. Not yet.",
        "But Jackson is very patient. And he has somebody behind him. Somebody he talks about on every page.",
    ]),
    "second_ring": ("Act 5. Go-between", [
        "Jackson plays the triangle now. Third triangle. The flutes walk him to every rehearsal.",
        "His brother Colton isn't in band.",
        "Colton is out on the strip selling fake wristbands with your name in his mouth.",
        "",
        "Big Mark has been watching all of it.",
        "He runs the De Facto. The club at the end of the strip where nobody is twenty one and nobody drinks.",
        "He sells Mama Johnson her boxes. He's never needed anything from her but money.",
        "",
        "Now he wants something from you.",
        "Not a box.",
        "You.",
    ]),
    "the_end": ("The one who owns the school", [
        "Henley is banned from the strip. Gary knows his face. Big Mark knows his face. The arcade knows his face.",
        "Jackson is in band. He's getting pretty good at the triangle.",
        "Colton is gone.",
        "",
        "Mama Johnson and Big Mark run it together now. The school by day. The De Facto by night.",
        "And there's a box going each way. Every day. In a braille book.",
        "Carried by the one kid nobody looks at.",
        "",
        "Your name is Jayden. You're blind.",
        "That's all anyone ever knows about you.",
        "That's all they will ever know.",
    ]),
}

# Each mission's scene, said as one line when the crawls are off, and in the Missions app.
INTRO = {k: " ".join(x for x in v if x) for k, v in SCENES.items()}

AFTER = {
    "first_day": "Nobody stopped you. Nobody even looked. The plan's working.",
    "second_period": "Mama Johnson is warm and loud and calls you baby. Alena was there doing college statistics on an abacus. That's the vision program. All of it.",
    "lunch": "You ate. You sat. A girl from band talked to you and you didn't say anything stupid. Probably.",
    "jackson": "Jackson is a freshman with a vest and a whistle and a notebook. He's written you up for walking.",
    "first_hit": "The bathroom said NO HE'S BLIND. You said yes. Now you have a Geek Bar and everybody in that bathroom knows your name.",
    "reveal": "Mama Johnson found out you vape. She said good. You're not a narc. Then she had you open volume 23, and it was full of vapes, and a yart in there was yours. Your TVI runs this school.",
    "tactile": "Your first delivery. Nobody looked at the blind kid with a braille book. Nobody ever will.",
    "braille_club": "Braille club has thirty kids in it and two of them are blind. It's the front for the whole operation. Devin counts the money. Mama Johnson runs the table.",
    "old_business": "You settled your first thing at braille club. You're on the agenda now.",
    "out_window": "You went out the bathroom window and came back with Chick-fil-A. The strip is yours too now.",
    "henley": "Henley hit your Geek Bar and asked eleven questions. He wants to be your friend. He really wants to be your friend.",
    "restock": "Big Mark gave you the box like he'd been expecting you. Maybe he had been.",
    "clean_money": "The tunnel ran and Mama Johnson's money came out the other side looking like car washes.",
    "goose": "Tyler went where you told him. You hit it in the middle of the hallway. Tyler texted you a thank you.",
    "middleman": "You paid Henley. Henley paid you back with a dead Geek Bar from two summers ago.",
    "supply_chain": "There's no boat. There never was. Henley is spending your points on himself.",
    "blind_ban": "You bought it yourself. Nobody blinked. There's no blind ban. Henley made it up to get your points.",
    "trust_fall": "Henley trusts you now. He thinks you're his best customer. Every point you gave him has your name on it in braille.",
    "follow_money": "Your points are in the smoke shop register. Gary felt the bumps. Now you know exactly where Henley spends.",
    "his_phone": "You texted his plug from his own phone. His plug is done with him. Henley thinks it's bad signal.",
    "word": "Everybody knows Henley lied to the blind kid. Henley doesn't know you know.",
    "tip_line": "Jackson found what you put in Henley's backpack. Henley spent an hour in Tyler's office. Jackson thinks he's a hero.",
    "wired": "Jackson's tape has Henley on it. Explaining the whole blind ban. In his own voice.",
    "on_air": "The whole school heard Henley. Then he paid you back. Twice. He doesn't go in the bathroom anymore.",
    "notebook": "You have Jackson's notebook. It's very neat. It says your name a lot.",
    "forgery": "Jackson's notebook says some things now. In his own handwriting. Sort of.",
    "chain_of_command": "Jackson read your pages to Tyler. Out loud. Tyler is reading the rest now. Jackson has detention.",
    "big_brother": "Colton is Jackson's big brother. He wants the school, and the strip after that.",
    "bad_signal": "The school heard about Jackson first. From you. On the PA.",
    "swap": "Tyler opened volume 23. He learned a lot about the letter V. Mama Johnson made him tea.",
    "colton": "Colton wants a meeting. Saturday. He doesn't know Big Mark already knows.",
    "triangle": "Jackson is in the band now. Third triangle. The flutes walk him to every rehearsal.",
    "second_ring": "There are two rings. The school by day and the De Facto by night. You work for both now.",
    "counterfeit": "Colton's thrown out of the De Facto. The whole dance floor watched.",
    "behind_bar": "Five kids served. Big Mark says you've got a future in hospitality.",
    "the_door": "Colton's people are out on the strip. Telling each other Colton sent them.",
    "full_service": "Colton's white car went through the tunnel with the windows down. There's a brush in it.",
    "headliner": "You played. Big Mark handed you the mic. You told the floor about Colton. Colton left the strip.",
    "two_rings": "Two boxes. One each way. Mama Johnson and Big Mark are partners now. You're the one in the middle. The blind kid who just does his work and goes home.",
    "sister": "Your sister has her own problems. They involve a nun. They're not your problems.",
}

# What you hear reaching for a vape you haven't got (the user, 2026-12-29: just that, everywhere).
NO_VAPES = "You don't have any vapes."


def empty(life=None, rng=None):
    return NO_VAPES
