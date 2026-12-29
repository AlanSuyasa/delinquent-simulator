"""More for braille club (the user, 2026-12-27: "there needs to be more than just five entries
because they are the same entries every day"). talk.AGENDA takes these on after its own, so old
business from yesterday still points at the right one.

Who's who, as in talk.CLUB: 0 is Devin, 2 the tuba, 3 quality control, 4 a runner, 6 the lookout,
7 has the job at Chick-fil-A, and "tvi" is your TVI.
"""

# (who brings it up, what they say, the short version, [(what you decide, [replies], how it went)])
AGENDA = [
    (3, "Somebody keeps leaving gum in the braille. It's reading as the word fart.", "There's gum in the braille. It says fart.", [
        ("Leave it. It's literacy", [("tvi", "It's spelled right."), (3, "That's more than I can do.")], "The gum has been adopted into the curriculum. It's on the state test."),
        ("Find out who did it", [(6, "I'm on it."), (6, "It was me.")], "The lookout has turned himself in. He's been given a promotion."),
        ("Make it say something nicer", [(0, "Like what?"), (2, "Fart but nicer.")], "It now says frat. We've been sent an invitation to rush."),
    ]),
    (0, "The vending machine owes us forty quarters. I counted. I counted twice. It's forty or six.", "The vending machine owes us forty quarters. Or six.", [
        ("Shake it", [(6, "On it."), (2, "Bro the whole floor moved.")], "We got the quarters. And a Snickers from two thousand nine. Quality control ate it."),
        ("Write it a strongly worded letter", [("tvi", "In braille."), (4, "It can't read."), ("tvi", "Neither can most people.")], "The vending machine wrote back. It's sorry."),
        ("Ask the principal for a refund", [(3, "Him? Us? On purpose?"), (7, "That's so stupid. I love it.")], "The principal gave us forty quarters out of his own pocket. He thanked us for our honesty."),
    ]),
    (4, "There's a new kid. He wants in. He says he can keep a secret.", "A new kid wants in. He says he can keep a secret.", [
        ("Test him with a secret", [(3, "What secret?"), ("tvi", "Tell him the tuba's empty.")], "The new kid told everybody the tuba's empty. Everybody believes the tuba's empty. Perfect."),
        ("Make him learn braille first", [(4, "All of it?"), ("tvi", "The letter A. We have standards.")], "The new kid learned all of braille in a weekend. He's terrifying. He's the vice president."),
        ("Tell him there's no club", [(6, "There's no club."), (2, "There's a club. There's no club.")], "The new kid has started his own braille club. It's next door. It's bigger."),
    ]),
    ("tvi", "My boss wants to observe braille club. For my evaluation. Honorable that means a real lesson.", "Her boss wants to watch braille club.", [
        ("Do a real lesson", [(0, "What's a lesson?"), ("tvi", "It's like a meeting but nobody gets paid.")], "Her boss cried. He says it's the best braille club in the district. We learned the letter B."),
        ("Everybody says they're blind", [(2, "I'm blind now."), (7, "I've been blind this whole time.")], "Her boss counted nine blind students. The district is sending us nine more aides. They're all in."),
        ("Bring brownies", [(3, "Which brownies?"), ("tvi", "The left plate. Only the left plate.")], "We brought the right plate. Her boss rated the evaluation a ten. Then he lay down in the hallway."),
    ]),
    (2, "Band has a concert Friday. I can't play the tuba. It's full.", "Band has a concert. The tuba's full.", [
        ("Play it anyway", [(2, "It'll make a noise."), (0, "Every noise is music.")], "He played it. Everything came out on the low note. The front row had a really good night."),
        ("Mime it", [(2, "I've been miming it for a year."), (4, "Oh. That explains it.")], "The band director says the tuba's never sounded better."),
        ("Empty it into the sousaphone", [(2, "That's a marching band thing."), (6, "We march now.")], "The marching band has been very calm and very hungry ever since."),
    ]),
    (6, "Somebody put a camera in the hallway. A real one. It's pointing at the door.", "There's a new camera on the door.", [
        ("Put a braille sign over it", [(6, "What does it say?"), ("tvi", "Nothing to see here.")], "The camera has a sign on it now. Security can't read it. They've left it up."),
        ("Wave at it every day", [(7, "Bro we can't see it."), (2, "We wave at everything.")], "Security made a highlight video of us waving. It plays at assemblies."),
        ("Ask the janitor", [(6, "He says it's not plugged in."), (3, "Was it ever?")], "The camera was never plugged in. It was a smoke detector. It's fine. It's watching."),
    ]),
    (7, "Chick-fil-A changed the sauce cups. The new ones don't close.", "The new sauce cups don't close.", [
        ("Use the old ones", [(7, "We have nine hundred."), (0, "Eight hundred ninety. I'm guessing.")], "We have used the old cups. The manager thinks we're a different restaurant."),
        ("Tape them shut", [(7, "With what?"), (4, "Braille tape. It's in the closet.")], "Every sauce cup now says sauce in braille. Corporate wants to talk to us. Good talk."),
        ("Just drink the sauce", [(3, "That's not a solution."), (3, "That's a lifestyle.")], "Quality control drank the sauce. Quality control is now a sauce expert."),
    ]),
    (0, "Somebody asked me what braille club is. I said it's braille. They asked what we do. I said braille. Then I panicked.", "Somebody asked Devin what braille club does.", [
        ("Say it's a support group", [("tvi", "It is a support group."), (6, "We support each other.")], "Three teachers have asked to join the support group. One of them is the gym teacher."),
        ("Say it's a book club", [(0, "What book?"), (2, "Volume twenty three.")], "The library ordered volume twenty three. There's nothing in it. Somebody's very confused."),
        ("Say nothing. Walk away", [(0, "I already did that."), (0, "Then I came back."), (0, "Then I walked away again.")], "Devin has become a legend. They say he walks the halls saying braille."),
    ]),
    (3, "Is a Pop Tart a sandwich? This affects the menu.", "Is a Pop Tart a sandwich?", [
        ("Yes", [(3, "Okay. Then so is everything."), (7, "Then a taco is a sandwich.")], "We've changed the menu. Everything is a sandwich now. Business is up."),
        ("No", [(3, "Then what is it?"), (0, "A tart. That pops.")], "Devin has been asked to speak at a food conference."),
        ("Ask the lunch lady", [(4, "She'll know."), (6, "She knows everything.")], "The lunch lady said a Pop Tart is a calzone. She's very sure. We don't ask questions."),
    ]),
    ("tvi", "Honorable. Your I E P meeting is next week. They want to see progress.", "Your I E P meeting is next week. They want progress.", [
        ("Show them the map", [("tvi", "The felt one?"), (4, "It's a tactile graphic. It counts.")], "They loved the map. They gave you a goal for spatial reasoning. You've met it."),
        ("Bring the whole club", [(2, "As what?"), ("tvi", "Your support team.")], "Nine people came to your I E P. The school psychologist thinks you're very well connected."),
        ("Tell them the truth", [("tvi", "Which part?"), (6, "Don't do that.")], "You told them the truth. Nobody believed it. They gave you more braille time."),
    ]),
    (4, "Science has a new hall pass. It's a toilet seat. I can't fit it in my backpack.", "Science's new hall pass is a toilet seat.", [
        ("Wear it", [(4, "Like a necklace?"), (7, "Like a crown.")], "The runner has been wearing the toilet seat for three days. Nobody has stopped him once."),
        ("Make a fake one", [(3, "Out of what?"), (0, "Another toilet seat.")], "There are two toilet seats now. Science is down a toilet."),
        ("Let Devin carry everything", [(0, "I'm good at carrying."), (0, "I'm bad at counting.")], "Devin carried it all. Devin is very strong now. Devin can't count to it."),
    ]),
    (6, "I fell asleep on lookout. Nothing happened. I want a raise.", "The lookout fell asleep and wants a raise.", [
        ("Give him the raise", [(6, "Thank you."), (3, "For sleeping?"), (6, "For results.")], "The lookout sleeps every day now. Nothing has ever happened. Results."),
        ("Get him a second lookout", [(6, "Who's watching him?"), (2, "Him.")], "Both lookouts fell asleep. They're very well rested. Nothing has happened."),
        ("Give him a whistle that works", [(6, "This one works?"), ("tvi", "Don't."), (6, "Too late.")], "The whistle works. Coach heard it and blew his back. They've been blowing at each other for a week."),
    ]),
    (2, "The flutes found out where the club is.", "The flutes found the club.", [
        ("Let them in", [(2, "All of them?"), (6, "They're already in.")], "The flutes are in braille club now. Nobody runs anymore. Everybody's just tired."),
        ("Make the door look like a wall", [(4, "With what?"), ("tvi", "A poster that says wall.")], "The flutes walked into the wall. Then they read the poster. Then they left. Respect."),
        ("Tell them Jayden's in the band room", [(2, "That's where I am."), (2, "Oh no.")], "The tuba made it out. The tuba doesn't want to talk about it."),
    ]),
    (7, "My manager says I smell like the product. I said it's the chicken. He said the chicken smells like you.", "His manager says he smells like the product.", [
        ("Spray more chicken", [(7, "Chicken spray?"), (3, "I have some.")], "His manager has been promoted. He says it's the smell of success."),
        ("Change the product to chicken flavor", [(3, "I can do that."), (0, "Should we?")], "The chicken flavor sold out in a day. Corporate is taking notes. Nobody knows who to sue."),
        ("Quit Chick-fil-A", [(7, "Then where does it go?"), (2, "Popeyes.")], "He didn't quit. Now we have a guy at Popeyes too. The sauces have never been better."),
    ]),
    (0, "I made a spreadsheet. It's in braille. It's a whole sheet. It's eleven feet long.", "Devin made an eleven foot braille spreadsheet.", [
        ("Hang it in the hallway", [(6, "People will read it."), ("tvi", "Nobody will read it.")], "The spreadsheet is in the hallway. The principal says it's beautiful art. It's our taxes."),
        ("Roll it up and hide it in the tuba", [(2, "It's full."), (0, "It's a spreadsheet. It's flat.")], "The spreadsheet is in the tuba. Band sounds like a filing cabinet now."),
        ("Shred it", [(0, "No."), (0, "Okay.")], "Devin shredded the spreadsheet. Then he made a spreadsheet of the shreds."),
    ]),
    ("tvi", "There's a substitute TVI on Monday. She doesn't know anything.", "There's a substitute TVI on Monday.", [
        ("Bring her in", [("tvi", "All the way in?"), (6, "All the way.")], "The substitute is in. She was in already. She's been in since nineteen ninety six."),
        ("Tell her it's a real braille club", [(0, "Is it?"), (2, "Is it?")], "The substitute taught a real braille lesson. Everybody can read now. It's a disaster."),
        ("Leave her a list of rules", [("tvi", "In braille."), (4, "Does she read braille?"), ("tvi", "She's a TVI. Probably.")], "She can't read braille. She read the list with her face. We don't know what she got from it."),
    ]),
    (3, "Okay. I tasted something and now I can hear colors.", "Quality control can hear colors.", [
        ("Ask what blue sounds like", [(3, "Like a tuba."), (2, "Thank you.")], "Quality control can still hear colors. He's become a music critic. He's actually good."),
        ("Get him a brownie", [(3, "Which plate?"), (0, "Both.")], "Quality control has a podcast now."),
        ("Write it down for science", [("tvi", "Under what?"), (4, "Sensory processing.")], "It's in his I E P now. Under strengths."),
    ]),
    (4, "Coach wants to know why the bleachers smell like mango.", "Coach wants to know why the bleachers smell like mango.", [
        ("Say it's a new floor wax", [(6, "Mango wax?"), ("tvi", "It's very popular in Europe.")], "Coach ordered the mango floor wax. The gym smells like mango forever now. It's perfect cover."),
        ("Say it's the flutes", [(2, "It was the flutes."), (2, "It's always the flutes.")], "Coach has made the flutes run laps. They loved it. They want to do it again."),
        ("Give Coach a Geek Bar", [(3, "Coach?"), (7, "Coach.")], "Coach doesn't know what a Geek Bar is. He uses it as a whistle. It works."),
    ]),
    (6, "The principal looked right at me and said nice cane. I don't have a cane.", "The principal said nice cane to the lookout.", [
        ("Get him a cane", [(6, "For what?"), ("tvi", "For consistency.")], "The lookout has a cane now. He's actually really good with it. He's got a lesson Thursday."),
        ("Get the principal glasses", [(4, "From where?"), (3, "From the lost and found.")], "The principal's wearing the lost and found glasses. Now he sees everything twice. Very confused man."),
        ("Pretend it's yours", [(6, "It is my cane."), (6, "I've always had a cane.")], "The lookout's cane is a mop handle. Nobody has noticed. It's been weeks."),
    ]),
    (2, "Somebody took the mouthpiece off my tuba. Without it it's just a pipe.", "Somebody took the tuba's mouthpiece.", [
        ("Look in the lost and found", [(6, "Nobody finds anything there."), (2, "That's where I'd hide it.")], "It was in the lost and found. So were four other mouthpieces. We own a brass section now."),
        ("Ask Devin", [(0, "I didn't take it."), (0, "I counted it.")], "Devin had it. He was counting it. He's counted it four hundred times."),
        ("Play it as a pipe", [(2, "What does a pipe play?"), (7, "Anything.")], "He played the pipe at the concert. They're calling it avant garde. He's got a scholarship."),
    ]),
    (7, "Somebody's mom wants to volunteer for braille club.", "Somebody's mom wants to volunteer for braille club.", [
        ("Let her bake", [(3, "Bake what?"), ("tvi", "Brownies. Normal ones.")], "She baked normal brownies. Nobody knows which plate is which anymore. We've had a great time."),
        ("Make her the lookout", [(6, "That's my job."), (7, "She's so good at it.")], "She's the best lookout we've ever had. She texts the principal. They're friends."),
        ("Give her a real braille lesson", [("tvi", "A real one?"), (0, "Do we have one?")], "She's reading braille better than all of us. She's started her own club. We're scared."),
    ]),
    (0, "I lost the key to the locker. I don't know which locker. I don't know which key.", "Devin lost a key. To a locker.", [
        ("Try every locker", [(0, "There's a thousand."), (6, "I'll help."), (6, "Never mind.")], "We tried every locker. We found three hamsters and a kid named Kevin. Kevin's in."),
        ("Get a new lock", [(0, "For which locker?"), (4, "All of them.")], "We bought nine hundred locks. Nobody can get into anything. The school is very secure."),
        ("Ask the janitor", [(6, "He's got every key."), ("tvi", "He's a partner.")], "The janitor had the key. He had all the keys. He's always had all the keys."),
    ]),
    ("tvi", "My embosser is making a noise. Not the usual noise. A different noise.", "Her embosser's making a new noise.", [
        ("Call Ethan", [(4, "The kid who fixes stuff?"), ("tvi", "He fixes everything. He broke it.")], "Ethan fixed the embosser. It's making the usual noise. It's also a radio now."),
        ("Hit it", [(6, "Where?"), (2, "Everywhere.")], "We hit the embosser. It's making a better noise now. It's in a key."),
        ("Leave it. It's music", [(2, "It's in four four."), (3, "It slaps.")], "The embosser has a following. People come to second period just to listen."),
    ]),
    (3, "I think the brownies know we're watching them.", "Quality control thinks the brownies know.", [
        ("Look away", [(3, "Nobody's looking."), (0, "We're never looking.")], "The brownies have stopped behaving strangely. They're just brownies. That's suspicious."),
        ("Eat them before they talk", [(7, "Both plates?"), (3, "Both plates.")], "Both plates are gone. Quality control is fine. Quality control is everywhere."),
        ("Interrogate them", [(6, "Where were you second period?"), (3, "They won't say.")], "The brownies said nothing. They're professionals."),
    ]),
    (4, "I got lost delivering in the band room. I was in there three hours.", "The runner got lost in the band room for three hours.", [
        ("Give him a map", [(4, "The felt one?"), ("tvi", "A smaller felt one.")], "The runner has his own felt map now. He's never been lost again. He's been late."),
        ("Make him a band member", [(2, "He's in band now?"), (4, "I play triangle.")], "The runner is first chair triangle. Delivery has never been faster or more musical."),
        ("Teach him to use the walls", [("tvi", "Shoreline it."), (4, "Like the blind kid?")], "The runner shorelines every hallway now. He's very fast. He's touched every wall in the building."),
    ]),
    (6, "There's a kid in the bathroom who won't stop asking for the yart.", "There's a kid in the bathroom who wants the yart.", [
        ("Give him a job", [(6, "As what?"), (3, "Quality control assistant.")], "He's the best assistant we've ever had. He tests everything. Twice."),
        ("Give him a fake yart", [(4, "A pen?"), (7, "A pen.")], "He hit the pen. He says it's the best yart he's ever had. He's got blue lips."),
        ("Tell him to come to braille club", [(2, "He'll come."), (6, "He's already here.")], "He's in braille club now. He's very focused. He reads at a fifth grade level."),
    ]),
    (2, "I want a title. Everybody has a title. Quality control. Lookout. I'm just tuba.", "The tuba wants a title.", [
        ("Head of storage", [(2, "Head of storage."), (2, "I love it.")], "The tuba has business cards. In braille. They say head of storage. He hands them to teachers."),
        ("Chief tuba officer", [(0, "C T O."), (2, "Like a tech guy.")], "The tuba is the C T O. He's been asked about the cloud. He said it's in the tuba."),
        ("He's just tuba", [(2, "Just tuba."), ("tvi", "And we love you.")], "Just tuba is now the most respected title in the club. Everyone wants it."),
    ]),
    (7, "Somebody at work asked if I'm in a gang. I said braille club. He said that's worse.", "Somebody asked if braille club's a gang.", [
        ("Say yes", [(7, "We're a gang?"), (6, "We've always been a gang.")], "Braille club is a gang now. Our colors are white and also white. Dot one."),
        ("Get jackets", [(3, "With what on them?"), ("tvi", "Braille. It says braille club.")], "We have jackets. They say braille club in braille. Everybody thinks they're decorative studs."),
        ("Do a hand sign", [(4, "What's the sign?"), (0, "Dot one.")], "The hand sign is pointing. Everybody points at each other now. It's beautiful."),
    ]),
    (0, "The principal asked how many members we have. I said yes.", "The principal asked how many members we have.", [
        ("Say nine", [(0, "Nine."), (2, "Plus the tuba.")], "The principal wrote down ten. The tuba has a student ID now."),
        ("Say all of them", [(6, "All of who?"), ("tvi", "All of them.")], "The principal thinks everyone in the school is in braille club. He's so proud. Funding's tripled."),
        ("Say braille", [(0, "Braille."), (0, "That's my answer to everything.")], "The principal nodded. He says that's the most honest answer he's gotten all year."),
    ]),
    ("tvi", "It's Braille Literacy Month. We have to do an event. In public. With the public.", "Braille Literacy Month. There's got to be a public event.", [
        ("Braille bake sale", [(3, "Which plates?"), ("tvi", "Only the left plates.")], "The bake sale sold out in twelve minutes. Two parents are still in the parking lot. Smiling."),
        ("A reading in the cafeteria", [(0, "Who's reading?"), ("tvi", "Honorable is.")], "You read the menu in braille to the cafeteria. It got a standing ovation. The lunch lady wept."),
        ("A braille scavenger hunt", [(4, "What are they hunting?"), (6, "Don't say it.")], "The scavenger hunt went great. Somebody found the decoy. Somebody found the real one. We've moved."),
    ]),
]

# More on the map: (what, where it starts). A few of them each day, with talk.THINGS.
THINGS = [
    ("The fake IDs", "in the yearbook"),
    ("The good brownies", "in the left plate"),
    ("The Boutiq", "in the trophy case"),
    ("The car wash keys", "in the band room"),
    ("The smoke shop money", "in a sock"),
    ("The spare tuba", "location unknown"),
    ("The quarters from the change machine", "in Devin"),
]

# More of what you say to Devin while he counts, and what that does to him.
COUNTING = [
    ("You say, what's nine plus ten?", "Nineteen. Twenty. Twenty one. Dude. Why."),
    ("You tap your cane next to him. Tap. Tap. Tap.", "One. Tap. Two. Tap. Are you counting? Stop counting."),
    ("You hum the bell.", "Is that the bell? Is it lunch? I lost it. I had it."),
    ("You say, Devin. Devin. Devin.", "One Devin. Two Devin. Bro."),
    ("You read him your locker combination.", "Four, twelve, thirty. That's a lot of numbers. That's all my numbers."),
    ("You ask him how many fingers you're holding up.", "You can't see them either! How would I know! Five? I lost count."),
    ("You say, infinity.", "Infinity, infinity one. That's not a number. Is it? It's a number."),
    ("You put a brownie in front of him.", "One brownie. Zero brownies. What was I counting?"),
    ("You say, a lot.", "A lot one, a lot two. That's actually how I count."),
    ("You ask him what's the biggest number.", "Forty. No. Forty one. Oh no it keeps going."),
]

# More of what the lookout says, and a few more ways to react to a hit in here.
LOOKOUT = [
    "Hallway's clear. Unless they're quiet. Then I don't know.",
    "I heard shoes. Then I heard more shoes. It was the same shoes.",
    "If the principal comes, I'm going to say braille really loud. That's the plan.",
    "Somebody walked by with a hall pass. A real one. Disgusting.",
    "I've been lookout for a year and I've never once seen anything. That's how good I am.",
]
CLUB_HITS = [(0, "That's one. Two. Three. That's a long one."), (4, "Bro that cloud's going upstairs."), (2, "I'm putting that in the tuba."), (3, "Quality control has notes."), ("tvi", "Honorable. Out the window. The humidifier only covers so much.")]
