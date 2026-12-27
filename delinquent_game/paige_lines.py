"""Everything Paige can say back (the user, 2026-12-26: "thicker than a Florentine steak", "like
three weeks worth of material").

Each topic is (what you say, replies, how much she likes it). Replies are a list, or a dict by how
far you've got: "cold" (she barely knows you), "warm" (she has your number, or near enough) and
"mine" (you're together). A missing one falls back to the nearest. She never says the same line
twice until she's said every one for that topic, and that's kept in your save (paige.say).

Few commas: the synth pauses at every one. Lots of swearing, comedy first. She's a kid: sweet,
never more than that.
"""

# ----------------------------------------------------------------- getting to know her

KNOW = [
    ("Where are you from?", {
        "cold": [
            "Here. Born here. I'm gonna die here too if I don't get into UW.",
            "Tacoma for like a year. Then here. Tacoma smelled like a paper mill. Here smells like vape. Upgrade I guess.",
            "Why. Are you writing a book. Here. I'm from here Jayden.",
            "The hospital on the other side of town. Then a crib. Then here.",
        ],
        "warm": [
            "Here. But my grandma's from the Philippines and she'll tell you I'm from there. Don't argue with her. Nobody wins.",
            "Here. My mom moved us when I was four. I cried the whole drive. Apparently I cried in tune.",
            "Same as you. This shithole. We probably went to the same daycare. Did you bite people. Somebody bit me.",
        ],
        "mine": [
            "Here. And now I'm never leaving because you're here. Unless UW. Then you're coming.",
            "From your heart Jayden. That's so corny. Forget I said it. Tell everybody I said it.",
        ],
    }, 0),
    ("What music do you like?", {
        "cold": [
            "Film scores. Don't laugh. Okay you can laugh a little.",
            "Everything except marching band music. I play marching band music. I know too much.",
            "Whatever's in my headphones. Right now it's the same song for three days. I'm not telling you which.",
            "Jazz flute. No. I'm kidding. Nobody likes jazz flute. Except me. Shut up.",
        ],
        "warm": [
            "Honestly sad girl music. With a flute in it if possible. Which is never.",
            "You know that piano thing you play in the music room. That. I listen through the door. That's not creepy.",
            "I made a playlist called songs to cry to in the band hall. It's forty hours long.",
            "Video game music. Don't tell the section. They think I'm sophisticated.",
        ],
        "mine": [
            "Your piano. Obviously. And like four other things. Mostly your piano.",
            "I made you a playlist. It's all flute. I'm kidding. It's half flute.",
        ],
    }, 0),
    ("Do you have brothers or sisters?", {
        "cold": [
            "A little brother. He's twelve and he's a menace. He licked my flute once. I had to boil it.",
            "One brother. Little. Annoying. He plays drums. On everything. On me.",
            "Just my brother. He thinks he's funny. He's not. You'd like him.",
        ],
        "warm": [
            "My brother asked if you're my boyfriend. I said no. He said good because you're too cool for me. Traitor.",
            "My brother wants to meet you. He heard there's a blind kid who vapes in science and he thinks you're a legend.",
            "You've got a sister right. Is she as chaotic as you. She has to be. It's genetic.",
        ],
        "mine": [
            "My brother calls you the boyfriend. Not Jayden. The boyfriend. Like a title.",
            "Your sister texted me. I don't know how she got my number. She said hi and then sent like nine emojis. I love her.",
        ],
    }, 0),
    ("What's your favorite class?", {
        "cold": [
            "Band. Duh. Second is lunch.",
            "Not math. Literally anything but math.",
            "English. I like when we read stuff and everybody's wrong about it but me.",
            "Science is funny because of you guys. Is that a favorite. It's a favorite.",
        ],
        "warm": [
            "Band. But science got better since I started counting how many hits you take. Eleven yesterday. Eleven Jayden.",
            "Band. Then whatever class I can hear you getting yelled at in.",
            "Lunch. Because I sit near you. Don't make it a thing.",
        ],
        "mine": [
            "Whatever one you're in. That's gross. I'm gross now. You did this.",
            "Lunch. You know why.",
        ],
    }, 0),
    ("What do you do after school?", {
        "cold": [
            "Practice. Homework. Practice. Cry. Practice.",
            "Sectionals Tuesday and Thursday. Other days I sit in my car and eat snacks. I don't have a car. My mom's car.",
            "Walk my dog. Practice. Avoid my brother.",
            "Sleep. Honestly I just go home and sleep. Then I practice in my dreams.",
        ],
        "warm": [
            "Practice. Then I text people. Some people. One people.",
            "I go to the park by the library and play with nobody around. The ducks like me. The ducks are my section.",
            "Tutoring my brother in math which is funny because I'm bad at math. We're both just guessing.",
        ],
        "mine": [
            "Text you. Practice. Text you about practice.",
            "Wait for you to walk past my house so I can pretend I wasn't waiting.",
        ],
    }, 0),
    ("What are you doing after high school?", {
        "cold": [
            "UW. Seattle. It rains all the time and nobody can tell you're crying. I'm kidding. I'm not.",
            "College. Far. Somewhere with good coffee and no section.",
            "Music ed maybe. So I can torture kids the way I've been tortured.",
            "Getting out of here. That's the whole plan. Step one leave. Step two figure it out.",
        ],
        "warm": [
            "UW. For real. I already have the hoodie. You can't get the hoodie and not go. That's the rule.",
            "I wanna play in an orchestra. Like a real one. With people who don't smell like valve oil.",
            "What about you. You should do music. You're better than you think. Shut up you are.",
        ],
        "mine": [
            "UW. And you're coming. I already looked up the disability office. They have a whole floor.",
            "Seattle. You and me. A tiny apartment. Your keyboard in the kitchen. My flute in the bathroom for the acoustics.",
        ],
    }, 1),
    ("Do you have a job?", {
        "cold": [
            "I babysit. Mostly my brother. For free. That's not a job that's slavery.",
            "I worked at the frozen yogurt place for two weeks. They fired me for eating the mango toppings. Long story. Short story actually.",
            "No. I have band. Band is a job that pays you in trauma.",
        ],
        "warm": [
            "I give flute lessons to a fifth grader. She's better than Brianna already. Don't tell Brianna. Actually tell Brianna.",
            "Not right now. Why. Are you hiring. Do you need somebody to hold your vape.",
        ],
        "mine": [
            "I'm saving up. For something. For like a date that isn't the cafeteria. You're welcome in advance.",
        ],
    }, 0),
    ("What's your favorite food?", {
        "cold": [
            "Pizza. Normal. Boring. Pizza.",
            "My grandma's lumpia. You'd die. You'd actually die.",
            "Fruit. Like. Normal fruit. Apples. Definitely not any specific fruit.",
            "Fries from the cafeteria but only on Fridays when they're crispy.",
        ],
        "warm": [
            "You know what it is. Don't make me say it. Okay. Mango. Mango everything.",
            "Mango sticky rice. If you ever bring me mango sticky rice I'll marry you. I'm joking. Probably.",
        ],
        "mine": [
            "Your mom's steak. I think about it on Thursdays.",
            "Mango. Then you. Then fries.",
        ],
    }, 0),
    ("Do you have pets?", {
        "cold": [
            "A dog named Biscuit. He's a corgi. He's built like a loaf of bread.",
            "One dog. One fish. The fish has outlived three other fish. He's evil.",
            "Biscuit. He howls when I practice. Everybody's a critic.",
        ],
        "warm": [
            "Biscuit howls along when I play high notes. He's the only one in my section who matches pitch.",
            "You'd love Biscuit. He'd walk you everywhere. Badly. Into everything.",
        ],
        "mine": [
            "Biscuit misses you. He's never met you. He misses you anyway. He can tell.",
        ],
    }, 0),
    ("What's your worst habit?", {
        "cold": [
            "I correct people's rhythm when they clap. At concerts. Out loud.",
            "Biting my nails. And my cleaning rod. Don't ask.",
            "I tell people I'm fine when I'm not. Wait that's too real. Next question.",
        ],
        "warm": [
            "Talking to you instead of practicing. That's new. That's your fault.",
            "Saying I hate mango in public. It's a defense mechanism.",
            "Getting jealous of Brianna. She gets first chair and I get second and I get mad and then I practice. So actually it's a good habit.",
        ],
        "mine": [
            "Checking my phone every two seconds to see if you texted. You never text back fast. You're blind. I know. Still.",
        ],
    }, 0),
    ("What are you scared of?", {
        "cold": [
            "Geese. One chased me at the park and I dropped my flute in the pond.",
            "Solos. Standing up alone. Everybody looking. Except you. You can't look.",
            "The principal's shoes. When you hear them coming you just know.",
            "Spiders. And the tubas. In that order.",
        ],
        "warm": [
            "Not getting into UW. And being stuck here forever. Playing second chair till I'm forty.",
            "Honestly. Messing this up. Whatever this is.",
        ],
        "mine": [
            "You getting expelled. You vape in the middle of science Jayden. In the middle.",
            "That you'll get bored of me. Don't laugh. Okay you can say no that's stupid.",
        ],
    }, 0),
    ("When's your birthday?", {
        "cold": [
            "March. And no I don't want a party. I want a new head joint.",
            "Why. Are you gonna get me something. It's in March. It's always in March.",
            "March fourteenth. Pi day. I hate it. Everybody brings pie and makes it about math.",
        ],
        "warm": [
            "March fourteenth. Write it down. Can you write it down. Put it in your phone. Put it in your phone right now.",
        ],
        "mine": [
            "You better know Jayden. You better know. March fourteenth. If you forget I'm telling your mom.",
        ],
    }, 0),
    ("What did you do this weekend?", {
        "cold": [
            "Practiced. Watched a show. Practiced while watching a show.",
            "My grandma made me go to a party with all my cousins. I played flute for them. Against my will.",
            "Nothing. It was glorious.",
            "Went to the mall and bought nothing. I just walked. I'm a walker now.",
            "Cleaned my flute for two hours. Do you know how relaxing that is. You don't.",
        ],
        "warm": [
            "Thought about whether I should text you. Then I didn't. Then I did. Did you get it.",
            "Went to the park and played for the ducks. One duck stayed the whole time. Her name is Brianna now. She's also second best.",
            "My brother and I made a mango smoothie and he told everybody. My cover is blown in my own house.",
        ],
        "mine": [
            "Sunday dinner at yours obviously. And then I told my mom about it for an hour.",
            "Missed you. And practiced. Mostly missed you.",
        ],
    }, 0),
    ("Tell me something about you", [
        "I can play the flute upside down. Not well. But I can.",
        "I've never broken a bone. I've broken three flutes. Not mine.",
        "I was in a spelling bee in fourth grade and got out on the word flute. F l u i t. I've been haunted ever since.",
        "I sleep with my flute case next to my bed in case of fire.",
        "I've got perfect pitch. Sort of. I can tell you the microwave hums in B flat.",
        "My middle school band teacher said I'd never make it past fourth chair. I'm second. Suck it Mister Hollis.",
        "I've watched every episode of a baking show four times. I can't bake. I just judge.",
        "I named my flute. Her name is Gloria. Don't tell anybody that.",
        "I hum when I'm nervous. I'm humming right now. You can hear it can't you.",
        "I hate the sound of people chewing ice. If you chew ice near me I'll leave.",
        "I can't whistle. I play a wind instrument and I can't whistle. Explain that.",
        "When I was little I thought the band hall was where they kept bands. Like in cages.",
        "I've got a scar on my knee from falling off the stage at a concert. I finished the song though. On the floor.",
        "I wanted to play saxophone first. They ran out. Fate gave me the flute.",
        "I read the last page of every book first. I need to know if it's worth it.",
        "My grandma calls me anak. It just means kid. But she says it like it means trouble.",
        "I've never been on a plane. When I go to UW I'm driving. I'm scared of planes and geese.",
        "I keep a list of every song that made me cry. It's long. It's really long.",
        "I can't eat spicy food. Like at all. Ketchup is spicy to me.",
        "I practice in the bathroom at home because the tile makes me sound good. That's cheating I know.",
        "I'm left handed but I play flute right handed. Everybody does. It's not fair to us.",
        "I once got detention for laughing during a moment of silence. Someone sneezed like a goat.",
        "I think about what I'd play at my own funeral. Is that weird. It's a little weird.",
        "I talk to my plants. They're dying. I think I'm saying the wrong stuff.",
        "I have a lucky pencil for band. It's not lucky. I just haven't lost it.",
        "I'm really good at Mario Kart. Like terrifyingly good. I'll destroy you. Can you play Mario Kart. You can't. Never mind.",
        "My first concert I played the whole thing a half step flat. Nobody noticed but me. I still dream about it.",
        "I've been second chair for two years. Second. Chair. It's a whole personality now.",
        "I cried at a commercial for insurance yesterday. A dog was in it.",
        "I'm secretly really good at drawing. Like hands and stuff. You'll have to take my word for it.",
    ], 0),
    ("What's your middle name?", None, 0),  # paige.middle_name
    ("Anything happen today?", None, 0),  # paige.today: a different thing every day
]

# A different thing every day for "Anything happen today?", by the day number.
TODAY = [
    "Brianna dropped her flute in sectionals. It sounded like a wind chime falling down stairs. I didn't laugh. I laughed so hard.",
    "Somebody put a fish in the band hall fridge. A whole fish. Nobody knows whose fish.",
    "The tubas got in trouble for playing the Jaws theme every time the director walked in. It was funny the first nine times.",
    "My brother got sent home for selling candy out of his backpack. He made forty dollars. I'm proud. Don't tell my mom.",
    "I got a hundred on my English test. I don't care about English. It still felt good.",
    "The principal walked right past me in the hallway and said nice shoes. I was wearing slippers. I forgot to change.",
    "I found a five dollar bill in my flute case. I don't know whose it is. It's mine now.",
    "Somebody in the front row of science asked if dinosaurs were on Noah's ark. He said yes. Like actually yes.",
    "The fire alarm went off in my dream last night and I woke up holding my flute. That's not today. But it felt like today.",
    "We sight read a piece and I nailed it and Brianna missed every note. The director looked at me. He looked right at me Jayden.",
    "My mom made me take my brother to the dentist. He bit the dentist. Two for two on biting.",
    "A seagull stole a kid's hot dog in the parking lot. The kid chased it. The seagull won.",
    "My reed broke. I don't even play a reed instrument. I was holding Kayla's clarinet and it just snapped. I'm so dead.",
    "Coach blew his whistle at me in the hallway for walking too slow. I'm not on any team. I'm in band.",
    "The cafeteria had mango cups today and I didn't get one because people were watching. I suffered. I suffered in silence.",
    "I practiced a scale fifty times and it's still bad. Fifty. Times.",
    "Somebody wrote Brianna is mid on the band hall whiteboard. I don't know who did it. I have an alibi.",
    "Nothing happened. Honestly. It was so boring I counted ceiling tiles. There's a hundred and twelve in math.",
    "The vending machine gave me two drinks. It's never done that. I think it likes me.",
    "My grandma called during class and I had to answer because if you don't answer she calls the police. She's done it.",
    "Our section got yelled at for being flat. I wasn't flat. I was the only one not flat. I'm a martyr.",
    "I tripped up the stairs. Up. Not down. Up. Nobody saw. Except everybody.",
    "There was a substitute in English who called me Page like a book page. I let it happen.",
    "I heard the flutes are coming after somebody today. I didn't hear who. Okay it's you. Run.",
    "A freshman asked me if I'm first chair. I said yes. I lied to a child.",
    "The band director said I have a lovely tone. Lovely. He's never said lovely in his life.",
    "My locker wouldn't open so I kicked it and it opened. Violence works.",
    "I wore my UW hoodie and three people asked if I got in. I haven't applied. I'm manifesting.",
]

# ----------------------------------------------------------------- band and the flute

BAND = [
    ("You sounded good today", {
        "cold": [
            "You heard me? From out here? ... Thanks. Don't tell Brianna.",
            "That was a scale. But thanks. Thank you.",
            "I was warming up. You liked my warm up. Wait till you hear me actually play.",
            "That was Brianna. I'm kidding. That was me. Brianna can't do vibrato.",
        ],
        "warm": [
            "You can tell me and Brianna apart now? That's actually really sweet.",
            "I played that part for you. Not for you. In your direction.",
            "You always say that. Keep saying that.",
            "I messed up the high part. You didn't notice? Good. Lie to me forever.",
        ],
        "mine": [
            "Of course I did. My boyfriend was listening through the wall like a weirdo.",
            "I played it twice. The second time was for you.",
        ],
    }, 1),
    ("How long have you played?", {
        "cold": [
            "Since fifth grade. So like a hundred years.",
            "Six years. Six years of my mom saying it sounds like a bird dying.",
            "Long enough to have flute arm. It's a thing. My right shoulder is evil now.",
        ],
        "warm": [
            "Six years. First year I couldn't get a sound out. Just air. Just air for a whole year.",
            "Since I was ten. My first flute was used and it had someone's initials scratched in it. B R. I'm not saying it was Brianna's.",
        ],
        "mine": [
            "Six years. And six weeks of playing for you. Those count double.",
        ],
    }, 0),
    ("Why the flute?", {
        "cold": [
            "It's small. I can carry it. The tuba kids are destroyed.",
            "It's the only one that sounds like a person singing. Kind of. If the person was a bird.",
            "They ran out of saxophones. I'm serious. That's the whole reason.",
            "Because I'm basically a fairy. Don't laugh.",
        ],
        "warm": [
            "My grandpa played. In the Philippines. He gave me his old one before he died. That's Gloria. Okay I'm gonna cry. Next.",
            "Honestly I just love it. It's the first thing I was good at.",
        ],
        "mine": [
            "So I'd have something to play for you. I didn't know that then. It just worked out.",
        ],
    }, 0),
    ("Brianna's got nothing on you", {
        "cold": [
            "I know. But say it louder. She's right there. No she's not. Say it anyway.",
            "Do you mean that or are you just being nice. Doesn't matter. Thank you.",
            "Wow. Okay. You're my favorite person in this hallway.",
            "Everybody knows that except the director. And Brianna. And her mom.",
        ],
        "warm": [
            "Stop. You're gonna make me cocky. I'm already cocky.",
            "I'm writing that down. I'm putting that on my mirror.",
            "She has first chair. I have you saying that. I win.",
        ],
        "mine": [
            "I know. And Brianna doesn't have a boyfriend who says so. Checkmate.",
        ],
    }, 1),
    ("Teach me flute", {
        "cold": [
            "You'd blow your brains out. Literally. People pass out the first time.",
            "Okay hold your mouth like you're spitting out a seed. No. Don't actually spit. Jayden.",
            "Maybe. You're piano. You'd pick it up fast. And then you'd take my chair.",
        ],
        "warm": [
            "Okay. Put your lips like this. You can't see this. Okay. Like you're cooling soup. Blow across. Not in. Across.",
            "First lesson is free. Second lesson costs a mango.",
            "Come to the band hall after school. I'll teach you one note. One. And then we'll see.",
        ],
        "mine": [
            "I'll teach you. Then we can do duets. Piano and flute. We'll be so annoying. Everybody will hate us.",
        ],
    }, 0),
    ("Do you chase me too?", {
        "cold": [
            "No. I'm the one who doesn't. I just walk behind them and say sorry to people.",
            "The section chases you. I'm just there. I'm like a witness.",
            "Brianna makes us. If you can't outrun a flute player you deserve it.",
        ],
        "warm": [
            "I always run slower on purpose. Didn't you notice. You didn't notice.",
            "I chased you once. I didn't wanna catch you. I just wanted to see where you went.",
        ],
        "mine": [
            "Not anymore. Now I chase them. Away. From you.",
        ],
    }, 0),
    ("Why are the flutes so weird?", {
        "cold": [
            "Wow. I'm a flute Jayden.",
            "We're not weird. We're passionate. That's me. I'm the flutes.",
            "Says the kid who vapes in science. Go away.",
        ],
        "warm": [
            "Okay rude. Accurate. But rude.",
            "Because Brianna runs it like a cult. I'm in the cult. I'm sorry.",
        ],
        "mine": [
            "You're dating a flute. What does that make you. Weird. It makes you weird.",
        ],
    }, -1),
    ("What's sectionals like?", {
        "cold": [
            "Brianna talks for an hour and we play for ten minutes.",
            "Eight girls in a tiny room all tuning at once. It's like a tea kettle convention.",
            "Hell. Hell with music stands.",
        ],
        "warm": [
            "Brianna cried. I played the solo. I didn't cry. I wanted to.",
            "We sight read. I sight read better than her. I said so. Out loud.",
            "Somebody brought snacks and it was actually fun. Don't tell anybody I said fun.",
        ],
        "mine": [
            "The section asked about you for twenty minutes. I said nothing. I smiled. They hate it.",
        ],
    }, 0),
    ("What's the band director like?", {
        "cold": [
            "He conducts like he's swatting bees.",
            "He loves Brianna. He looks at her like she's a sunset.",
            "He's nice. He's loud. He says again like three hundred times a class.",
        ],
        "warm": [
            "He told me I'm one good audition from first chair. One. I'm gonna kill it.",
            "He knows about the flutes chasing you. He thinks it's good cardio.",
        ],
        "mine": [
            "He asked if I'm in love because my tone got warmer. I said no. My face said yes.",
        ],
    }, 0),
    ("Can I come to band?", {
        "cold": [
            "You're not in band. They'd notice. Actually they wouldn't. Nobody notices anything.",
            "Sit in the back by the percussion. Nobody looks back there. They're scared of the drums.",
        ],
        "warm": [
            "Yeah. Come. Sit behind the flutes. Brianna will lose her mind.",
            "If you come you have to clap at the end. Loud. Only for me.",
        ],
        "mine": [
            "Come. Sit right behind me. I'll play better. I'll play so good Brianna quits.",
        ],
    }, 0),
    ("What's the hardest thing you've played?", {
        "cold": [
            "There's a piece with a run of thirty second notes. I practiced it till my fingers went numb. Still can't.",
            "Flight of the Bumblebee. The bumblebee won.",
            "Anything with a low C. The low notes on flute are like trying to shout with a whisper.",
        ],
        "warm": [
            "My audition piece. I've played it a thousand times. If you ever wanna hear it come to the band hall.",
        ],
        "mine": [
            "Playing in front of you. My hands shake now. It's annoying. It's cute. It's annoying.",
        ],
    }, 0),
]

# ----------------------------------------------------------------- flirting

FLIRT = [
    ("You smell nice", {
        "cold": [
            "That's a weird thing to say. ... It's vanilla. Thanks.",
            "Thanks. You smell like a mango Geek Bar. Wait. Do you. Do you have one.",
            "It's my shampoo. My brother says it smells like a candle store.",
            "You're like the third person to smell me today. This school is weird.",
        ],
        "warm": [
            "It's vanilla. I switched. Do you like it better. Don't answer. You do.",
            "You noticed? Nobody notices. Okay that's sweet.",
            "You smell like cherry vape and pencil shavings. It's not bad. It's not bad Jayden.",
        ],
        "mine": [
            "I wore the one you like. On purpose. Obviously.",
            "Come closer and say it again.",
        ],
    }, 1),
    ("You have a nice voice", {
        "cold": [
            "I don't sing. I play. My voice is just for complaining.",
            "Thanks. You have a nice. Cane. That's not a compliment. Sorry. You have a nice everything.",
            "People say I sound like a cartoon chipmunk.",
        ],
        "warm": [
            "You'd know. You listen to voices more than anybody. So that actually means something.",
            "Stop. Okay don't stop.",
            "That's the nicest thing anybody's said to me this week. And Brianna said my shoes were cute.",
        ],
        "mine": [
            "It's my you voice. I use it for you. I use another one for my brother. It's lower and angrier.",
        ],
    }, 1),
    ("I like your laugh", {
        "cold": [
            "My laugh is so loud. I sound like a goose. I hate geese.",
            "You've heard me laugh? When? Oh god. Was it at the tuba kid.",
            "Hah. Like that? That's a fake one. You get the real one later.",
        ],
        "warm": [
            "You're the only one who makes me laugh like that. Like the ugly way.",
            "Say something funny then. Go. ... Okay you made me laugh by trying. That counts.",
        ],
        "mine": [
            "You made it like that. It used to be normal. Now it's a honk. Thanks Jayden.",
        ],
    }, 1),
    ("Are you single?", {
        "cold": [
            "Wow. Bold. ... Yes. Why. Why are you asking.",
            "Single. Like a stand alone flute concerto. Tragic and beautiful.",
            "I'm single and happy. Mostly single. Moderately happy.",
        ],
        "warm": [
            "Yes. For now. Why. Do you know somebody. Do you know somebody named Jayden.",
            "For like. A little while longer probably. Ask a better question.",
        ],
        "mine": [
            "No Jayden. I'm dating this idiot who vapes in science. You'd hate him.",
            "Very much not single. My boyfriend is blind and kind of a criminal.",
        ],
    }, 0),
    ("Skip with me", {
        "cold": [
            "Skip what. Life. I'd love to. I have band.",
            "And go where. Behind the bleachers. With you. ... Not today.",
            "I've never skipped. Not once. I'd get caught in like four seconds.",
        ],
        "warm": [
            "Not band. Anything but band. Math. Skip math with me.",
            "If we get caught I'm saying you kidnapped me.",
            "Tempting. Really tempting. Ask me again next period.",
        ],
        "mine": [
            "Only if you promise to walk slow so I can keep up. You walk so fast with that cane.",
            "Dr. McMillan writes passes for you right. Get me a pass. Get me a pass Jayden.",
        ],
    }, 0),
    ("Do you believe in love at first sight?", {
        "cold": [
            "You don't have first sight Jayden.",
            "Do you even. You're blind. That's the funniest question anybody's ever asked me.",
            "I believe in love at first hearing. That's my thing. Instruments only.",
        ],
        "warm": [
            "First sight no. First sound maybe. I heard you play before I ever talked to you.",
            "Love at first sight is for people who can see. You get love at first smell. Hah. That's gross. It's cute.",
        ],
        "mine": [
            "Not at first sight. At like the fifth hallway. Then it was over for me.",
        ],
    }, 0),
    ("You're really funny", {
        "cold": [
            "I'm hilarious. Nobody in my section gets it.",
            "You're funnier. You vape in front of a pastor teacher. That's comedy.",
            "Thanks. I practice my jokes on my dog. He doesn't laugh either.",
        ],
        "warm": [
            "You actually laugh at my jokes. Like the bad ones. I need that.",
            "You're the funny one. I'm just loud.",
        ],
        "mine": [
            "I'm only funny around you. Everybody else thinks I'm a serious musician.",
        ],
    }, 1),
    ("I think about you a lot", {
        "cold": [
            "Like how. Like in a creepy way or a normal way.",
            "That's. Okay. Wow. I don't know what to say to that.",
            "You barely know me. ... Okay that's nice though.",
        ],
        "warm": [
            "I think about you too. Like a normal amount. Like a lot. Okay a lot.",
            "Do you. Really. Okay. Same. Don't tell anybody.",
            "That's the best thing I've heard all day and I heard the tuba kid fall down the stairs.",
        ],
        "mine": [
            "Good. That's your job now. Think about me. In science. Instead of vaping.",
            "I think about you more. I have proof. My grades.",
        ],
    }, 1),
    ("Rate me out of ten", {
        "cold": [
            "You can't even see me. That's the most honest thing anybody's said to me and also go away.",
            "No. I'm not doing that. That's a trap.",
            "Four. Five with the cane. It's a cool cane.",
        ],
        "warm": [
            "Seven. Eight when you're not vaping. Six when you are. You're always vaping.",
            "Why do you need a number. Ugh. Fine. A nine. Happy.",
        ],
        "mine": [
            "Ten. Obviously. Don't ever ask me that again it's embarrassing.",
        ],
    }, -1),
    ("Your section is so annoying", {
        "cold": [
            "That's my section Jayden. My people. My cult.",
            "They're annoying because they chase you. Stop vaping near them.",
            "I'm in that section. So I'm annoying. Wow. Okay.",
        ],
        "warm": [
            "They're annoying. But they're my annoying. Only I can say that.",
            "Brianna is annoying. The rest are fine. Mostly. Kayla's fine.",
        ],
        "mine": [
            "They're terrible and I love them. Like you.",
        ],
    }, -1),
    ("Want to hear a pickup line?", [
        "No. ... Yes. Go.",
        "Is your name Wi-Fi. Because I'm feeling a connection. Oh my god. That's from like nineteen ninety.",
        "Are you a C major scale. Because you're simple and I'd play you every day. That's actually kind of good. No it's terrible.",
        "Do you have a map. I'm blind. Okay that one's actually funny because you're actually blind.",
        "Are you a geek bar. Because I can't stop hitting on you. Jayden. Jayden no.",
        "Is your dad a baker. Because you're a cutie pie. My dad's an accountant.",
        "Are you a metronome. Because my heart keeps time with you. That's so bad. Say it again.",
        "Do you play flute. Because you take my breath away. I do play flute. That's literally my job.",
        "Are you sheet music. Because I can't read you. That's the worst one. Braille joke? Okay it's good.",
    ], 0),
    ("Is Brianna single?", {
        "cold": [
            "Get out. Get out of my hallway.",
            "Wow. Wow. Okay. Go ask her. See what happens. Spoiler she'll chase you.",
        ],
        "warm": [
            "Are you serious right now. You're asking me. Me. About Brianna.",
        ],
        "mine": [
            "I'm going to throw my flute at you. Gloria has never been thrown. You'd be the first.",
        ],
    }, -2),
]

# ----------------------------------------------------------------- mango

MANGO = [
    ("Want a hit? It's mango.", None, 2),  # paige.hit
    ("Do you like mango?", {
        "cold": [
            "Ew. No. Who likes mango. Nobody. I don't.",
            "Mango is for people with no self control. I have total self control.",
            "Why does everybody keep asking me that. I don't. I swear. Stop.",
        ],
        "warm": [
            "Okay. You can't tell anybody. I love it. I love it so much it's embarrassing.",
            "If I say yes are you gonna use it against me. You are. I can hear you smiling.",
        ],
        "mine": [
            "You know I do. You're the only one who knows. And my brother. And now Alena. Thanks.",
        ],
    }, 0),
    ("Why is it a secret?", {
        "cold": [
            "It's not a secret because there's nothing to keep secret. Because I don't like it.",
            "What secret. There's no secret. Go away.",
        ],
        "warm": [
            "Because in seventh grade Brianna said mango is a baby flavor and everybody laughed. I never recovered.",
            "Because it's my only weakness and the section would use it against me.",
        ],
        "mine": [
            "It's our secret now. That's the best kind.",
        ],
    }, 0),
    ("What flavor should I get next?", {
        "cold": [
            "I don't know. Something that doesn't smell like a candle. Not mango. Definitely not mango.",
            "Mint. Boring. Safe. Everybody likes mint.",
        ],
        "warm": [
            "Mango. Obviously. I'm not saying that because I want it. I'm saying it because I want it.",
            "Mango ice. That's like. The best one. Not that I'd know.",
        ],
        "mine": [
            "Mango. And get two. One's mine. You know it's mine.",
        ],
    }, 0),
]

# ----------------------------------------------------------------- school

SCHOOL = [
    ("What do you think of the principal?", [
        "His shoes are so loud. Like he wants you to know he's coming. He's a villain.",
        "He called me Patricia once. I've been here three years.",
        "He's scared of the flutes. I can tell. Everybody's scared of the flutes.",
        "I think he sleeps here. I've never seen him leave. Never.",
        "He gave a speech about vaping and you were vaping during the speech. In the front row. I'll never forget it.",
    ], 0),
    ("What's braille club like?", {
        "cold": [
            "I don't know. I've never been. Is it fun. It sounds fun.",
            "Is that where you go when you disappear after lunch. I always wondered.",
        ],
        "warm": [
            "Can I come. I wanna learn. I wanna write you notes nobody else can read.",
            "Teach me my name in braille. Then I'll write it on my flute case.",
        ],
        "mine": [
            "I learned P. Feel. That's a P. Okay I made it with my fingernail. Is that a P. It's an F isn't it.",
        ],
    }, 0),
    ("Did you hear the morning news?", [
        "He says a student every time. Like we don't all know it's you.",
        "They said something about a song on the radio thing. Was that you. That was you.",
        "I sleep through it. I sleep through everything before nine.",
        "He mispronounced my section again. It's flutes. Not floots.",
        "When he says a student did something I just look at you. You can't tell I'm looking. I'm looking.",
    ], 0),
    ("What do you think of the pep rally?", [
        "Band has to play. We play the fight song nine times. I hear it in my sleep.",
        "Coach does a speech every time. It's the same speech. He just says it louder.",
        "Pep rallies are when everybody's in the gym and the hallways are empty. Hint hint.",
        "I hate it. I love it. I hate that I love it.",
    ], 0),
    ("Who's the worst teacher?", [
        "Your science teacher. He turned photosynthesis into a sermon. I didn't know that was possible.",
        "The math teacher. She grades in red pen so hard it rips the paper.",
        "Coach. He's not even a teacher. He teaches yelling.",
        "My English teacher makes us read out loud and I read too fast and everybody says slow down Paige.",
    ], 0),
    ("What do you think of the cafeteria food?", [
        "Fridays are okay. Every other day is a crime.",
        "The pizza is a square. Pizza isn't a square. That's not pizza. That's a lie.",
        "The fries are good. The rest is a dare.",
        "I saw a lunch lady cry once. I think it was the meatloaf. It knew what it did.",
    ], 0),
    ("Can I copy your homework?", {
        "cold": [
            "No. Who are you. Do your own.",
            "My homework is flute homework. Do you wanna copy scales. Here. Do re mi.",
        ],
        "warm": [
            "I'll read it to you. That's copying with extra steps. Fine.",
            "Only if you sit with me while I do it. That's the price.",
        ],
        "mine": [
            "Fine. But you owe me. A mango. Two mangoes.",
        ],
    }, 0),
    ("Do the flutes talk about me?", {
        "cold": [
            "Constantly. You're like a legend. The blind kid who outran Brianna.",
            "They call you the cane. Like a code name. The cane is in the hallway. Places everybody.",
        ],
        "warm": [
            "They know I talk to you. Brianna made a face. I loved it.",
            "Kayla thinks you're cute. Kayla can back off.",
        ],
        "mine": [
            "They're so jealous. Brianna asked how we started talking. I said none of your business. In C major.",
        ],
    }, 0),
]

# ----------------------------------------------------------------- once you're together

US = [
    ("I love you", [
        "I love you too. Don't make it weird in front of the tubas.",
        "I know. You say it with your whole face.",
        "Say it again. Slower. Okay I love you too. Go to class.",
        "You can't just say that in the hallway Jayden. ... I love you too.",
        "Love you more. No I do. No I do. Okay we're doing this. I love you more.",
        "I told my diary I love you first. So technically I said it first.",
    ], 0),
    ("Come to Sunday dinner?", [
        "Your mom already invited me. She said the good one's mine.",
        "I'll be there. I'm bringing nothing. I'm bringing me.",
        "Yes. Is your sister gonna be there. I need backup.",
        "I'll bring my grandma's lumpia. Your mom's gonna fight me for the recipe.",
        "Only if I sit next to you. And not next to your dad. He asks about my grades.",
    ], 0),
    ("What do you like about me?", [
        "You're funny. And you don't care what anybody thinks. Like at all. It's scary. It's kind of cool.",
        "You listen. Like really listen. You know when I'm sad from how I say hi.",
        "You play piano like you're mad at it. And then you play it like you're sorry.",
        "You make me brave. I played a solo because of you. I've never done that.",
        "You're the only person who doesn't ask me to play Hot Cross Buns.",
        "Your cane taps when you're nervous. It's tapping right now. Stop. It's cute.",
    ], 0),
    ("Will we go to UW together?", [
        "Yes. That's the plan. I already planned it. You just have to show up.",
        "You'll do music. I'll do music. We'll get a dorm with thin walls and drive everybody crazy.",
        "Only if you promise not to vape in the lecture halls. Okay vape a little.",
        "Seattle's got so many hills. I'll walk you up all of them. I'll complain the whole time.",
    ], 0),
    ("Tell me a secret", [
        "I wrote a song for you. It's on flute. It's called Jayden. That's a bad title. It's a good song.",
        "I practiced asking you out. Before you asked me. In the mirror. You took too long.",
        "I let Brianna win the chair test last year because her grandma was sick. Don't tell anybody. Ever.",
        "I listen to your voicemails twice.",
        "I keep the wrapper from the first mango you gave me. It's in my flute case. It's disgusting. It's mine.",
        "I'm scared of the dark. I know. You're not. Teach me.",
        "I told the section we've been together for a year. They believe me. Play along.",
    ], 0),
    ("My mom likes you", [
        "Your mom texted me. Like she has my number. I don't know how. She said hi sweetie.",
        "Your mom is the best. She gave me a whole steak to take home.",
        "Good. I like her. I'm scared of your dad though.",
        "She asked if I'm the piano one. I said no I'm the flute one. She said even better.",
    ], 0),
    ("Can I kiss you?", [
        "On the cheek. Here. ... Okay that was my ear. Close enough.",
        "Not in the hallway Jayden. Everybody's looking. ... Fine. Fast. There.",
        "You missed. That was my nose. It's okay. I'll guide you. There.",
        "Not near the flutes. They'll report it. Brianna has a notebook.",
    ], 0),
    ("Are you mad at me?", [
        "No. Why. What did you do. What did you do Jayden.",
        "A little. You didn't text me back. For like an hour. I know you can hear texts.",
        "No. I'm hungry. Hungry looks like mad. Get me fries.",
        "I'm not mad. I'm disappointed. That's what my mom says. It's worse.",
        "Never. Okay sometimes. Not now.",
    ], 0),
    ("What should we do this weekend?", [
        "Park. Ducks. I'll play. You'll judge.",
        "Movie. I'll describe it to you. Badly. I'll make up a better plot.",
        "Come over and meet Biscuit. He's been waiting his whole life.",
        "Mall. We'll walk around and buy nothing. It's the best.",
        "Let's go get mango sticky rice. I found a place. It's a bus ride. Bring your cane I'm bringing snacks.",
    ], 0),
    ("Who do you like more, me or mango?", [
        "Mango. ... Kidding. Kind of. It's close.",
        "Don't make me choose. Okay you. Barely. By like a mango.",
        "You. Mango's a close second. Brianna's last.",
        "Is the mango you. If you're holding a mango then you.",
    ], 0),
    ("The flutes chased me again", [
        "I'll talk to Brianna. Talk means yell.",
        "Did they catch you. Did you say my name. You should say my name. They stop.",
        "I'm sorry. They're animals. Beautiful talented animals.",
        "You were vaping near the band hall again weren't you. Jayden.",
    ], 0),
    ("Alena says hi", [
        "Hi Alena. Tell her I said she's way too good for that college.",
        "Alena's the best. She told me you practice saying my name.",
        "Tell her thanks for the advice. She knows what advice.",
        "Is she still mad you hit her brother's car with your cane. Tell her hi.",
    ], 0),
    ("Play me something", [
        "Here. ... That was a C. That was for you. You're welcome.",
        "Close your eyes. Oh. You know what I mean. Listen.",
        "Not here. People will hear. ... Fine. Four notes. Done. That was a love song in four notes.",
    ], 0),
    ("Can I carry your flute case?", [
        "You have a cane in one hand. You'll have Gloria in the other. How will you hold my hand.",
        "Yes. Don't drop her. She's older than both of us.",
        "That's the most romantic thing anybody's ever said to me.",
    ], 0),
    ("What are we?", [
        "Together. Officially. Since you asked. Remember. You asked.",
        "Boyfriend and girlfriend Jayden. Do you want it in braille.",
        "We're a duet. That's so corny. We're a duet.",
    ], 0),
    ("Do you miss me?", [
        "You were gone for one period. ... Yes.",
        "Every time you leave. It's pathetic. I'm pathetic now.",
        "I miss you when you're standing right here. You're too far. Come here.",
    ], 0),
    ("Am I handsome?", [
        "Yes. You have a nice jaw. And you always look like you're about to do something illegal.",
        "Very. Your hair's a mess today. It's a good mess.",
        "You're cute. Like a puppy that commits crimes.",
        "Handsome is a big word. You're adorable. That's better.",
    ], 0),
    ("Are you jealous of Alena?", [
        "No. She's helping you with me. That's literally the opposite of jealous.",
        "A little. She gets you second period. I want second period.",
        "She's like your sister. Your smarter sister. No. I'm fine.",
    ], 0),
]

# What you say over the phone that you can't say face to face, and the other way round.
PHONE_ONLY = [
    ("Goodnight", {
        "cold": ["Goodnight. Weird. But goodnight."],
        "warm": ["Night Jayden. Don't vape in your sleep.", "Goodnight. Text me if you can't sleep. I won't answer. I'm asleep."],
        "mine": ["Goodnight. Love you. Don't stay up playing piano. Okay play one song. For me.", "Night. Dream about me. Not about mango. About me."],
    }, 0),
    ("Good morning", {
        "cold": ["It's early. Who texts this early."],
        "warm": ["Morning. I'm already at the band hall. I'm always at the band hall.", "Morning Jayden. I had a dream the flutes were geese."],
        "mine": ["Good morning. Bring me fries at lunch.", "Morning. You sound tired. Did you vape at midnight again."],
    }, 0),
]

# ----------------------------------------------------------------- just talking, for weeks

TALK = [
    ("Tell me a joke", [
        "Why did the flute player get kicked out of school. She kept blowing off class. Okay that's my brother's.",
        "What's a tuba's favorite snack. Tuba bread. No. That's not it. I forgot it. That's the joke now.",
        "How do you get a band kid off your porch. Pay for the pizza.",
        "What do you call a cow that plays an instrument. A moo-sician. I'm so sorry.",
        "What's the difference between a flute and a lawnmower. You can tune a lawnmower. Brianna told me that. About me.",
        "Why couldn't the string quartet find their composer. He was Haydn.",
        "A tuba player walks into a bar. Ow. That's it. That's the joke.",
        "What did the drummer name his twin daughters. Anna one. Anna two.",
        "Knock knock. Who's there. Not Brianna. ... That's it. That's the whole joke. It's good because it's true.",
        "Why are pianos so hard to open. The keys are inside. You play piano. You should've laughed.",
        "What do you get when you drop a piano down a mine shaft. A flat miner. Okay I'm done.",
        "I'd tell you a joke about vaping but you'd just inhale it.",
        "What's the principal's favorite instrument. The silence. Because he loves detention.",
        "How many flute players does it take to change a light bulb. One. But she'll tell everybody about it for a week.",
        "Why did the mango go out with the fig. Because it couldn't find a date. That's so bad. That's my favorite one.",
    ], 0),
    ("Would you rather", [
        "Would I rather what. Okay. Would you rather lose your cane or your vape. Don't answer that. I know.",
        "Would you rather fight one horse sized flute or a hundred flute sized horses. The horses. Easy.",
        "Would I rather be first chair or have you. That's not fair. Don't make me pick. Okay you. Shut up.",
        "Would you rather only eat mango forever or never eat it again. Forever. Obviously. I mean. Never. I hate mango.",
        "Would you rather be stuck in an elevator with the principal or Coach. The principal. Coach would make us do push ups.",
        "Would you rather play every song too fast or too slow. Too fast. Get it over with.",
        "Would I rather live in Seattle or here forever. That's not a would you rather that's a threat.",
        "Would you rather have the flutes chase you every day or have to join the flutes. Join. You'd look good in our section shirt.",
        "Would you rather know when you'll die or how. Okay that's too dark for a hallway.",
        "Would you rather sneeze every time you hit your vape or cough every time you say my name. Cough. You'd never say my name again.",
        "Would I rather read minds or fly. Read minds. So I'd know what you're thinking when you go quiet.",
        "Would you rather always be late or always be early. Early. I'm always early. You're always late.",
    ], 0),
    ("What are you thinking about?", {
        "cold": [
            "Whether I left my flute stand in the band hall. I did. I always do.",
            "Lunch. Always lunch.",
            "How to beat Brianna. Daily. Hourly.",
            "Nothing. Honestly. My brain's just playing scales.",
            "That I have a test next period and I didn't study because I was practicing.",
        ],
        "warm": [
            "You. Kind of. Shut up. Not in a weird way.",
            "Whether you're gonna ask me something. Ask me something.",
            "If you'd come to my concert. You should come to my concert.",
            "How you always know where I am. You can hear me coming can't you. My shoes squeak.",
            "That song you played yesterday. It's stuck in my head. I hate you. I don't.",
        ],
        "mine": [
            "You. What else. Mango. Then you.",
            "Our first date. Which was the cafeteria. It still counts.",
            "How I'm gonna tell my grandma I have a boyfriend. She'll want to feed you. Be ready.",
            "UW. And you. In Seattle. In the rain.",
        ],
    }, 0),
    ("Say something nice", {
        "cold": [
            "You have good taste in music. I've heard you through the door.",
            "Your cane is cool. It's like a wand. You're a wizard.",
            "You're not as bad as Brianna says you are.",
            "You walk like you know exactly where you're going. Even when you walk into the wall.",
        ],
        "warm": [
            "You make the hallways less boring.",
            "You're the funniest person in this school. Don't let it go to your head.",
            "You're brave. You do whatever you want. I wish I did that.",
            "You play piano better than anybody I've heard. And I've heard a lot of piano.",
        ],
        "mine": [
            "You're my favorite person. Even when you smell like a vape shop.",
            "I'm proud of you. For what. For being you. That's corny. I mean it.",
            "Best boyfriend. Best piano player. Worst at being on time.",
        ],
    }, 1),
    ("Want to hear a secret?", {
        "cold": [
            "Is it a crime. If it's a crime I don't wanna know. Okay tell me.",
            "Is it about Brianna. Please be about Brianna.",
            "If it's that you vape I know. Everybody knows. The dogs know.",
        ],
        "warm": [
            "Yes. Always. Whisper it.",
            "Okay. Then I'll tell you one. Fair trade.",
            "Is it about me. Is it a good secret about me.",
        ],
        "mine": [
            "You already told me you love me. That's not a secret anymore. Tell me another one.",
        ],
    }, 0),
    ("What's your dream?", {
        "cold": [
            "Playing in a real orchestra. In like a city. With real chairs.",
            "First chair. Here. Before I graduate. That's it. That's all I want.",
            "Honestly to get out. And be somebody nobody here knows.",
        ],
        "warm": [
            "Play a solo with an orchestra behind me. And everybody I know in the front row. You too.",
            "To be happy. That's so cheesy. But yeah.",
        ],
        "mine": [
            "You playing piano and me playing flute in a concert hall. Our names on the program. Spelled right.",
        ],
    }, 0),
]
