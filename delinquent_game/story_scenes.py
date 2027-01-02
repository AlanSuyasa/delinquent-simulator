"""Every mission's own crawl (the user, 2026-12-29: "they are needed pretty much everywhere for
progression"). A line at a time up the screen as the mission starts (crawl.py); "" is a beat.
An act's opening crawl (story_lines.CRAWLS) comes before its first mission's.

Narration is second person and plain. What people say in it is how they talk: AAVE, as in the
anime. Few commas: the voices stop at every one.
"""

SCENES = {
    # Act 1: just trying not to get in trouble
    "first_day": [
        "The hallway is loud and everybody's in a hurry.",
        "Lockers slam. Somebody's speaker is playing something with too much bass. A teacher is yelling about hats.",
        "Nobody is looking at you. That's the plan.",
        "Keep your cane out. Keep your head down. Find your class.",
    ],
    "second_period": [
        "Your phone buzzes. It's a text from a number you don't have saved.",
        "\"This Mama Johnson baby. Your TVI. Second period you mine. Come see me.\"",
        "Second period isn't a class for you. It's her office.",
        "Cane training. Braille. Whatever else she decides.",
        "Alena will be there too. She always is second period.",
    ],
    "lunch": [
        "Lunch is the hardest class there is.",
        "A new kid alone at a table is a story by sixth period.",
        "The cafeteria sounds like a stadium with trays.",
        "Get food. Sit down. Talk to somebody. Anybody.",
    ],
    "jackson": [
        "Somebody in the hallway keeps yelling for the kid with the stick.",
        "\"Aye! Stick kid! Hall pass!\"",
        "You only know one kid with a stick.",
        "It's you. Somebody's about to make it your problem.",
    ],
    "first_hit": [
        "You've been holding it since second period.",
        "You have to piss so bad your teeth hurt.",
        "The boys' bathroom is down the hallway. It's full of kids with Geek Bars. You know because you can hear them. Everybody can hear them.",
        "You just need to pee. That's all.",
        "That's all it's supposed to be.",
    ],
    "reveal": [
        "You hit a Geek Bar in the bathroom and the world got very interesting for about a minute.",
        "Now you have one of your own. Mango. It's in your pocket and it feels like it weighs a hundred pounds.",
        "Mama Johnson's office is the only quiet place in this school.",
        "You wonder what she'd do if you hit it in there.",
        "You wonder what she'd do if you just asked.",
    ],
    # Act 2: on the payroll
    "tactile": [
        "Mama Johnson has a delivery for you.",
        "It goes out in a braille book. It goes to a kid who paid her. It goes past every teacher in the building.",
        "\"Ain't nobody finna stop you baby. You blind. You carrying braille. That's the most normal shit in this school.\"",
    ],
    "braille_club": [
        "There's a sign-up sheet on Mama Johnson's door. In braille. And in print, under it, in marker.",
        "BRAILLE CLUB. LAST PERIOD. ALL WELCOME.",
        "You didn't know this school had a braille club.",
        "You didn't know any school had a braille club. You've been blind your whole life and you've never once been in one.",
        "The sheet has twenty nine names on it.",
        "There are two blind kids in this district.",
        "Somebody needs to explain this.",
    ],
    "old_business": [
        "Braille club meets every day. Nobody has learned braille. Nobody is going to.",
        "It has an agenda. It has a felt map. It has a treasurer named Devin who counts out loud.",
        "Last time you watched. This time you're at the table.",
        "\"You on the agenda now baby. Settle something.\"",
    ],
    "out_window": [
        "The bathroom window doesn't lock. It hasn't locked since before you were born.",
        "Under it is the strip.",
        "The smoke shop. The arcade. Chick-fil-A. A car wash. A club called the De Facto.",
        "And nobody from school watching you.",
    ],
    "henley": [
        "A kid named Henley got your number from somebody. He won't say who.",
        "He wants to meet you in the bathroom.",
        "He has a lot of questions. He always has a lot of questions.",
        "\"Bro you the blind kid right? Bro. Bro I got questions.\"",
    ],
    "restock": [
        "Volume 23 is getting light.",
        "Mama Johnson is running low and she doesn't run low.",
        "Her supplier is Big Mark. He runs the De Facto, the club at the end of the strip where nobody is twenty one and nobody drinks.",
        "He has a box for her. Somebody has to go get it.",
        "\"And who gonna stop the blind kid baby? Nobody. That's who.\"",
    ],
    "clean_money": [
        "Mama Johnson makes a lot of cash. None of it can look like vape money.",
        "The car wash on the strip fixes that.",
        "The manager owes her. Nobody knows what for. Nobody asks.",
        "Every car through the tunnel is a receipt.",
    ],
    "goose": [
        "Tyler got a tip.",
        "Tyler is the principal. Tyler wants to be a teen so bad it hurts to listen to.",
        "He's texting you because he thinks you might know where the vapes are.",
        "You do. That's the funny part.",
        "That's the part where you send him somewhere else.",
    ],
    # Act 3: Henley
    "middleman": [
        "Henley's back.",
        "\"Bro the plugs round here won't sell to blind kids. Deadass. They don't endorse that.\"",
        "He says he'll buy for you.",
        "All you have to do is pay him first.",
    ],
    "supply_chain": [
        "Henley never came through with the last thing.",
        "Now he has a bigger thing. Real STIIIZY. Bro.",
        "He just needs more points. For the boat.",
        "He didn't say what boat. Henley doesn't have a boat. Nobody you know has a boat.",
    ],
    "blind_ban": [
        "Nobody has ever told you no at a counter because you're blind.",
        "They've told you no for being sixteen. They've told you no for not having an ID.",
        "Never for the cane.",
        "Henley says it happens all the time. There's one way to find out.",
    ],
    "trust_fall": [
        "Mama Johnson heard the whole thing.",
        "She isn't mad. She's interested. That's worse.",
        "\"You don't fight a boy like Henley baby. You let him love you.\"",
        "\"Then you take every damn thing he got.\"",
    ],
    "follow_money": [
        "Six hundred of your points are in Henley's pocket.",
        "Every one has your name on it in braille. Mama Johnson made sure.",
        "He's going to spend them today. He can't help it.",
        "Your ears are better than his eyes.",
    ],
    "his_phone": [
        "Henley's plug is real. He's just not who Henley says he is.",
        "It's all in Henley's phone. Every text. Every lie.",
        "Henley never puts his phone down.",
        "Almost never.",
    ],
    "word": [
        "Henley's still telling everybody he's the only one who can get stuff for the blind kid.",
        "He says it like he's doing charity.",
        "Time everybody knew what he really does.",
    ],
    "tip_line": [
        "Jackson the hall monitor wants to catch a dealer more than he wants anything.",
        "More than food. More than sleep. More than friends. He has no friends.",
        "Henley sits at the same lunch table every day.",
        "His backpack stays under it while he's in line.",
    ],
    "wired": [
        "Henley's texts changed.",
        "Long questions. Full sentences. Punctuation.",
        "Henley has never used a full sentence in his life.",
        "Jackson has him wearing a recorder.",
        "That cuts both ways.",
    ],
    "on_air": [
        "You have Henley on tape saying everything.",
        "The blind ban. The boat. Your points. All of it in his own voice.",
        "The PA in Tyler's office goes to every speaker in the school.",
        "Tyler doesn't stay away long. Roll his vending machine against the door first.",
    ],
    # Act 4: Jackson
    "notebook": [
        "Jackson writes everything in a notebook.",
        "Times. Names. Smells. He has a page just for mango.",
        "The notebook never leaves him.",
        "He does get thirsty though.",
    ],
    "forgery": [
        "You have Jackson's notebook.",
        "Jackson will read it out loud to anybody who stands still.",
        "So the notebook should say something worth reading.",
    ],
    "chain_of_command": [
        "Jackson reports to Tyler at the bell. Every bell.",
        "He reads the whole notebook out loud in the hallway first. To practice.",
        "He doesn't know what's in it now.",
    ],
    "big_brother": [
        "Every page of that notebook says Colton.",
        "Colton thinks. Colton says. Colton wants.",
        "Jackson goes to the strip after school.",
        "Maybe he's going to see Colton.",
    ],
    "bad_signal": [
        "Colton knows your name now. Jackson told him everything.",
        "Jackson is going to tell the school next.",
        "So you get there first.",
    ],
    "swap": [
        "Alena is texting in all caps.",
        "\"JACKSON TOLD TYLER ABOUT VOLUME 23. THEY WALKING TO HER OFFICE RIGHT NOW.\"",
        "There's a real volume 23 on the shelf.",
        "It's about the letter V. It's very thorough.",
    ],
    "colton": [
        "Somebody big is at the De Facto's door asking for the blind kid by name.",
        "Nobody asks for you by name.",
        "Nobody even knows your name. That's the whole point of you.",
    ],
    "triangle": [
        "Dr. McMillan, the band director, has wanted Jackson in the band since the first day.",
        "Jackson said no.",
        "The flutes don't take no.",
    ],
    # Act 5: the De Facto
    "second_ring": [
        "Big Mark wants to talk.",
        "Not about a box. About you.",
        "\"Little man. Come see me. Inside.\"",
    ],
    "counterfeit": [
        "Colton's on the De Facto's dance floor selling fake VIP wristbands.",
        "They're stickers on rubber bands. People are paying for them.",
        "Big Mark wants it to stop.",
        "He wants it to stop where everybody can see.",
    ],
    "behind_bar": [
        "Gary runs the vape bar at night. Gary is off tonight.",
        "The bar is not.",
        "\"You on the bar little man. Don't card nobody. Ain't nobody in here twenty one.\"",
    ],
    "the_door": [
        "Colton keeps sending people in.",
        "They say his name at the door like it opens it.",
        "You've been listening to people lie your whole life. You can hear it.",
    ],
    "full_service": [
        "Colton has a white car he talks about like a person.",
        "He leaves it at the car wash with the windows down so the inside stays fresh.",
        "He's going to love how fresh it gets.",
    ],
    "headliner": [
        "Everybody Colton ever lied to is on the De Facto's floor tonight.",
        "So is Colton.",
        "Big Mark wants you on stage.",
        "\"Play something little man. Then say something.\"",
    ],
    "two_rings": [
        "Mama Johnson and Big Mark have only ever traded one box at a time.",
        "Now they want to run it together.",
        "Somebody has to carry the boxes both ways.",
        "Somebody nobody looks at.",
    ],
    # Off to the side
    "sister": [
        "Your sister texted. She never texts first.",
        "Something about Sister Agnes at her school.",
        "It's probably nothing. It's never nothing.",
    ],
    "dre_machine": [
        "Dre talks in business words. Passive income. Brand. Scale.",
        "He's been looking at Tyler's vending machine for a week.",
        "\"Bro that machine got a lock a baby could pick. And you got hands. You see where I'm going?\"",
        "You don't. You can't. He tells you anyway.",
    ],
    "dre_delivery": [
        "Dre wants in on deliveries.",
        "He says he's the brand and you're the logistics.",
        "He made that word up this morning. Not the word. The way he says it.",
    ],
    "dre_flavor": [
        "Dre mixed his own flavor. He calls it Dre Berry.",
        "It smells like a candle at a gas station.",
        "He wants a crowd to smell it. A big one.",
    ],
    "mike_banned": [
        "Lil Mike is six foot four. Nobody remembers why they call him Lil Mike.",
        "He got banned from Chick-fil-A for saying my pleasure back.",
        "\"I was being polite bruh! They said it first!\"",
        "He wants to go back in. With you.",
    ],
    "mike_food_fight": [
        "Lil Mike has had a plan since the second day.",
        "It involves the cafeteria. It involves trays.",
        "He won't say more. He just keeps saying trust me.",
    ],
    "mike_munchies": [
        "Everybody on the bench on the strip is geeked and nobody brought food.",
        "Lil Mike can't stand it. He's suffering for them.",
        "\"Bro they starving. Look at them. Well. Don't. But they starving.\"",
    ],
    "quan_subs": [
        "Quan's uncle has a car on the strip with subwoofers so big the windows hum.",
        "Quan wants you to feel it in your chest.",
        "\"You can't see it but you finna feel it bro. That's better.\"",
    ],
    "quan_keys": [
        "Quan has noticed something about the car wash manager's jacket.",
        "He keeps saying I'm just saying.",
        "He's not just saying.",
    ],
    "quan_drive": [
        "Quan has his uncle's car.",
        "Quan does not know how to drive. You can't see.",
        "He has decided this is a team.",
    ],
    "kiara_mango": [
        "Kiara says she has a connect. Real mango. From up north.",
        "Mama Johnson has never had a mango flavor in volume 23.",
        "Kiara thinks it's time.",
    ],
    "kiara_line": [
        "Mama Johnson said yes to Kiara's mango.",
        "Kiara wants a sale on the books so it's official.",
        "Kiara likes things official.",
    ],
    "kiara_border": [
        "Kiara's cousin Celeste is coming down from Canada on the bus.",
        "She has a suitcase. It's heavy. It smells like mango.",
        "Kiara needs somebody nobody looks at twice to carry it.",
    ],
    "dre_ambassador": [
        "Dre wants the whole school to see the brand.",
        "Three crowds. Three hits.",
        "He made a slide about it. He can't show you the slide. He describes the slide.",
    ],
    "dre_board": [
        "Dre found out braille club has an agenda.",
        "Now he wants to be on the board.",
        "He wants things settled. He doesn't know what things.",
    ],
    "dre_franchise": [
        "The arcade hustler wants in on Dre's business.",
        "Dre doesn't take a partner he can't beat.",
        "Dre can't beat him. You can.",
    ],
    "mike_doors": [
        "Every doorframe in this school is too short for Lil Mike.",
        "He's hit his head on all of them.",
        "He wants to watch somebody else go through them for once.",
    ],
    "mike_corner": [
        "Lil Mike found fight club.",
        "He wants to be in your corner.",
        "\"I'm big. That's the whole job bruh.\"",
    ],
    "mike_sparklers": [
        "Lil Mike heard about bottle service in the De Facto's VIP.",
        "Mocktails. With sparklers.",
        "He has not stopped talking about the sparklers.",
    ],
    "quan_uncle": [
        "Quan's uncle knows somebody drove his car.",
        "He's at the lot asking everybody.",
        "Quan is hiding behind a dumpster and texting you about it.",
    ],
    "quan_ride": [
        "Quan's uncle is giving rides from the lot now.",
        "He doesn't know who you are.",
        "Quan wants it to stay that way.",
    ],
    "quan_alarms": [
        "Quan says car alarms are music if you have enough of them.",
        "He wants a symphony.",
        "He wants you to conduct.",
    ],
    "kiara_customs": [
        "Celeste's suitcase is still on the bench on the strip.",
        "Mama Johnson wants it in her office.",
        "Jackson patrols the hallway in between.",
    ],
    "kiara_maple": [
        "Celeste brought maple mango from Canada.",
        "Kiara wants the De Facto talking about it.",
    ],
    "kiara_celeste": [
        "Celeste wants to see a real American high school lunch.",
        "She says sorry a lot. She's very nice.",
        "She's going to be so disappointed by the pizza.",
    ],
    "tyler_board": [
        "The school board is coming to walk the hallway.",
        "Tyler has been wearing the same suit all week. He irons it at lunch.",
        "If they find problems he's done. He says so to anybody who stands still.",
        "And out of the whole building he picked the one kid nobody would ever suspect of anything. You.",
    ],
}
