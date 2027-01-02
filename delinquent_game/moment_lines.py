"""What everybody says on the holidays, the two birthdays, Alena's last semester, dinner at
Paige's, the school board's visit, and how the ring started (the user, 2027-01-01). moments.py
says when. Few commas: the voices pause at every one. The kids, your mom, your sister, Alena and
Mama Johnson talk like they do everywhere else; Paige stays sweet; the principal stays dry.
"""

# ----------------------------------------------------------------- the morning news

NEWS = {
    "halloween": [
        "Halloween is this week. Costumes are allowed on Friday. Masks are not. I need to see who I am catching.",
        "A reminder that candy is not a currency. I know what a Kit Kat is trading for. I am not blind. Sorry. I apologize.",
    ],
    "halloween_day": [
        "Happy Halloween. I have already sent home two Shreks and a vending machine. Only one of the vending machines was a costume.",
        "Happy Halloween. If you came as me you will be going home. Several of you came as me.",
    ],
    "thanksgiving": [
        "No school Thursday or Friday. I am thankful. I want that on the record.",
        "Thanksgiving is this week. The cafeteria is serving turkey. The cafeteria would like you to know it tried.",
    ],
    "christmas": [
        "Winter break is coming. I can see it. It is so close.",
        "The holiday concert is next week. The flutes have been practicing. The flutes are always practicing.",
    ],
    "last_day": [
        "Today is the last day before winter break. Do not set anything on fire. I will be thinking of you. I will try not to.",
        "Last day before break. Whoever has the nativity scene's baby. Put him back. He is not a vape.",
    ],
    "back": [
        "Welcome back. I hope your break was restful. Mine was. I did not think about any of you. Not once.",
        "Happy new year. It is a new year and a new me. I am still the principal.",
    ],
    "valentines": [
        "Candy grams are on sale at lunch. A dollar each. We cannot check who they are from. Good luck.",
        "Valentine's Day is this week. Please keep your love in the hallway to a level I do not have to hear.",
    ],
    "birthday": [
        "Today is the birthday of a student. I have been asked not to say which one. He uses a cane. I have said too much.",
        "Happy birthday to a student in braille club. His TVI would like everybody to sing. Do not sing.",
    ],
    "paige_birthday": [
        "The flute section has asked me to say it is their second chair's birthday. They asked me to say it four times. Happy birthday. Happy birthday. Happy birthday. Happy birthday.",
        "It is a flute's birthday. The flutes have decorated her locker. And mine. I do not know why mine.",
    ],
}

# ----------------------------------------------------------------- the hallway

CHATS = {
    "halloween": [
        ["What you going as?", "A vape. I'm just gon stand there and be a vape.", "That's just you bro."],
        ["Bruh the blind kid going as a blind kid.", "He IS a blind kid.", "That's what I'm saying. Free costume."],
        ["I'm trading two Snickers for a Kit Kat.", "Two for one? You getting robbed.", "It's a king size Kit Kat bro. Respect the Kit Kat."],
        ["My mama said I'm too old for trick or treating.", "You seventeen.", "And I'm still hungry."],
        ["Who coming to the haunted house on the strip?", "The car wash one? That's just the car wash with the lights off.", "Still scary though."],
    ],
    "thanksgiving": [
        ["Who making the mac and cheese at y'all house?", "My auntie.", "Then I'm coming to y'all house."],
        ["My granny asked me am I still doing good in school.", "What you say?", "I said yes. On Thanksgiving you lie."],
        ["Bro the cafeteria turkey was gray.", "Gray is a color.", "It ain't a turkey color."],
        ["Four day weekend bruh.", "I'm sleeping all four.", "I'm eating all four."],
    ],
    "christmas": [
        ["What you asking for?", "A PS5 and a lawyer.", "Why a lawyer?", "Don't worry about it."],
        ["The flutes doing a Christmas song at the concert.", "Which one?", "All of them. At once. It's a medley."],
        ["Two more days bro.", "I can't do two more days.", "You been doing days your whole life."],
        ["My mama put the tree up in October.", "That's a Halloween tree then.", "It's got ornaments on it bruh."],
    ],
    "valentines": [
        ["You sending a candy gram?", "To who?", "You know who.", "I don't know who. Tell me who."],
        ["Jordan got four candy grams.", "From who?", "Himself. He sent himself four."],
        ["The flutes doing valentines for the whole section.", "That's like twelve people.", "Fourteen. They counted."],
        ["Who your valentine?", "My mama.", "That's sweet and sad bro."],
    ],
    "birthday": [
        ["It's the blind kid birthday today.", "Which one?", "Ain't but two bro. The other one at college."],
        ["Somebody said it's the kid with the cane birthday.", "We should get him something.", "Get him some socks. Everybody need socks."],
    ],
    "paige_birthday": [
        ["The flutes decorated Paige locker.", "With what?", "Everything. It's so much glitter. The janitor crying."],
        ["It's Paige birthday.", "The flute girl?", "Second chair. Don't call her the flute girl. They'll hear you."],
    ],
}

# ----------------------------------------------------------------- texts

TEXTS = {
    "halloween": {
        "mom": ["you going trick or treating? you're 16. I'm not stopping you", "I bought the good candy. don't eat it before the kids come. you ARE the kids come"],
        "sister": ["sister bernadette said halloween is pagan. we having a harvest festival. it's halloween", "what you going as. I'm going as you. I'm bringing a stick"],
        "alena": ["my brother going as a subwoofer. he just gon walk around loud", "college kids dress up so much. a man in my stats class is a lobster"],
        "devin": ["bro what we going as", "I'm going as a geek bar. it's a box. I'm just a box"],
        "tvi": ["Honorable the office got candy today. The good kind. Don't tell the principal", "Happy Halloween baby. Come get you a Reese's"],
        "paige": ["the flutes are going as a flute section. we're wearing all black. it's our concert clothes", "I'm going as a mango. nobody will get it. you'll get it"],
    },
    "thanksgiving": {
        "mom": ["Thursday. Dinner. I'm making it. It's gon be fine", "tell Alena she's welcome Thursday. I'm making enough for a football team"],
        "sister": ["mom said she's making the turkey. pray for us", "I'm thankful for you. don't tell nobody"],
        "alena": ["happy thanksgiving. my brother burnt the rolls already and it's 10 AM", "I'm thankful for you and for the college disability office. just you"],
        "devin": ["happy turkey bro", "my uncle asked me what I wanna be. I said rich"],
        "tvi": ["Happy Thanksgiving honorable. I'm thankful for all my employees. Students. My students", "Eat good baby. Volume 23 closed till Monday"],
        "paige": ["happy thanksgiving! I'm thankful for the flute section and for you", "my dad is carving the turkey with an electric knife. it sounds like a dentist"],
    },
    "christmas": {
        "mom": ["what you want for christmas? don't say a vape. say it with your chest", "your father sent a card. I put it on the fridge. it's got his company logo on it"],
        "sister": ["what you getting me. I already know what I'm getting you. it's an IOU", "we got midnight mass. I'm bringing a snack in my coat"],
        "alena": ["merry christmas. I got you something and it's in braille and you gon cry", "my college break is a MONTH. I don't know what to do with my hands"],
        "devin": ["merry christmas bruh", "what you get. I got socks. they're good socks though"],
        "tvi": ["Merry Christmas honorable. Your gift in volume 23", "Don't come by the office on break baby. I'm not there. Nobody's there. Especially volume 23"],
        "paige": ["merry christmas!! the flutes played carols at the mall. a man gave us five dollars to stop", "I got you something. it's small. it's the thought"],
    },
    "new_year": {
        "mom": ["happy new year baby. new year same me", "I'm not making a resolution. I'm perfect"],
        "sister": ["new year new IOUs", "happy new year. I'm giving up nothing"],
        "alena": ["happy new year. this the year I learn statistics. just kidding", "my resolution is get my braille on time. so never"],
        "devin": ["HAPPY NEW YEAR BRO", "new year bro. we grown. kind of"],
        "tvi": ["Happy new year honorable. New year same business", "Rest up baby. Back to work Monday. School work."],
        "paige": ["happy new year!! my resolution is first chair", "I stayed up till midnight. my dad didn't. he was asleep at 10:40"],
    },
    "valentines": {
        "mom": ["happy valentine's baby. you my valentine. don't tell your sister", "your father sent me nothing. good"],
        "sister": ["a boy at the church school sent me a candy gram. the nuns confiscated it", "if you sending Paige something make it good. I'm watching"],
        "alena": ["happy valentine's. I'm single and in statistics. both sad", "a college boy asked me out. he said he likes my cane. I said thanks it's new"],
        "devin": ["bro who your valentine", "I'm my own valentine this year. I'm treating myself"],
        "tvi": ["Happy Valentine's honorable. I love all my employees. Students", "Candy in the office. Heart shaped. Tastes like chalk"],
        "paige": ["happy valentine's day. I made you a card. it has a flute on it. and a mango. for no reason", "the flutes are doing a valentine for the whole section. you're an honorary flute today"],
    },
    "birthday": {
        "mom": ["happy birthday baby. seventeen years ago you and your sister ruined my whole body. worth it", "come straight home after school. I got a whole thing"],
        "sister": ["happy birthday to me. and you I guess", "we twins so don't act like this your day. this OUR day"],
        "alena": ["HAPPY BIRTHDAY. I'm coming over tonight. your mom already said", "happy birthday to the only other one"],
        "devin": ["HAPPY BIRTHDAY BRUH", "bro you old now. like 17 old"],
        "tvi": ["Happy birthday honorable. Come see me second period. I got you something", "Happy birthday baby. Don't get in trouble today. Birthday rule"],
        "paige": ["happy birthday!!! the flutes want to play for you. I said no. they might anyway", "happy birthday. I'll see you tonight"],
    },
    "paige_birthday": {
        "paige": ["it's my birthday!! you don't have to get me anything. but", "the flutes decorated my locker and I can't open it"],
        "alena": ["it's Paige birthday. you better have something. I'm not playing", "do you have a gift for Paige. tell me you have a gift for Paige"],
        "devin": ["bro it's the flute girl birthday. don't call her the flute girl"],
    },
}

DAD_HELLO = ["This is your father. I have four minutes.", "I'm between meetings. Go ahead."]
DAD_FIRST = {
    "birthday": "Happy birthday son. I've sent something. Your mother has the details.",
    "thanksgiving": "Happy Thanksgiving from all of us at Hammer. That's an automated message. Also from me. Dad",
    "christmas": "Merry Christmas. I've put something in the usual account. We should get lunch in the new year.",
    "new_year": "Happy new year. Let's make this one count. Dad",
}
DAD_TOPICS = [
    ("Hi Dad", ["Hello son. I'm boarding a plane. Is everything all right with school?", "Hi. Your mother says you're doing well. Are you doing well?"]),
    ("Thanks for the money", ["It's nothing. Well. It's something. Spend it wisely.", "Don't thank me. Thank Hammer's fourth quarter."]),
    ("When are you coming to see us?", ["Soon. After the board meeting. After the next board meeting.", "I'll have my assistant look at the calendar."]),
    ("Are you proud of me?", ["Of course I am. I'm very busy. But of course I am.", "Your mother says you're a natural. At what she didn't say."]),
]

# ----------------------------------------------------------------- at home

MOM_HOME = {
    "halloween": ["Happy Halloween baby. I'm giving out full size bars. We rich. Act like it.", "Some kid came to the door dressed as a vape. I gave him two."],
    "thanksgiving": ["Happy Thanksgiving baby. Dinner at the stove when you're ready. I made it. Be nice.", "I'm thankful for you and your sister and the alimony. In that order. Mostly."],
    "christmas": ["It's almost Christmas baby. I bought everything. I don't remember what.", "Your father sent a card. It's signed by his assistant. I know her handwriting."],
    "new_year": ["Happy new year baby. I'm staying up till midnight. I'm lying.", "New year. Same couch."],
    "valentines": ["Happy Valentine's baby. You my valentine. Your sister my other valentine.", "Your father used to send roses. Now he sends the wire. Honestly better."],
}
THANKSGIVING_HOME = "It's Thanksgiving. No school. Your mom's been in the kitchen since six, and the whole house smells like it. Your sister's home."
CHRISTMAS_HOME = "It's Christmas. No school. Your mom and your sister are in the living room, and there's paper everywhere."
BREAK_HOME = "It's {weekday} and it's winter break. No school. Your mom left you {allowance} points."
OFF_HOME = "{why}. No school. Your mom left you {allowance} points."

# ----------------------------------------------------------------- in her office

TVI_SEASON = {
    "halloween": ["Happy Halloween honorable. I got candy in the desk. The good kind. Don't touch the Almond Joy. That's mine.", "You dress up baby? Me neither. I came as a TVI."],
    "thanksgiving": ["I'm thankful for you baby. You never been caught. That's something to be thankful for.", "Eat good this weekend honorable. Come back full."],
    "christmas": ["Almost break baby. Don't bring nothing to the office till January.", "I got y'all something for Christmas. You'll see."],
    "valentines": ["Happy Valentine's honorable. I love all my students the same. Some of y'all more."],
    "birthday": ["Happy birthday honorable. Seventeen. I remember seventeen. I was already doing this.", "There he is. The birthday boy. Don't get caught today baby. Birthday rule."],
}
TVI_GIFT = "Merry Christmas to my employees. I mean my students. {points} points, in a card, in braille. Don't open it in the hallway."
TVI_BIRTHDAY_GIFT = "Happy birthday baby. It's {points} points, in a card. And a Reese's. The Reese's is from the heart."

# ----------------------------------------------------------------- what you can say

MATE_TOPICS = {
    "halloween": [
        ("What you going as?", ["A vape. Just a big box.", "Me. I'm going as me but worse.", "Shrek. Every year. It's tradition bro."]),
        ("Trick or treat", "candy"),
    ],
    "thanksgiving": [
        ("What y'all eating Thursday?", ["Everything. My granny don't play.", "Mac and cheese. Just mac and cheese. I'm a mac and cheese guy.", "Whatever my auntie bring. It's always a mystery."]),
    ],
    "christmas": [
        ("What you want for Christmas?", ["A PS5. I been good. Mostly.", "Money. Just money. Put it in a card.", "New shoes. These talking to me."]),
    ],
    "new_year": [
        ("Happy new year", ["Happy new year bro. This the year.", "Happy new year. I'm already tired of it."]),
    ],
    "valentines": [
        ("You got a valentine?", ["No. Yes. Don't worry about it.", "My mama. She's the only one that get it.", "I sent myself a candy gram. Don't judge me."]),
    ],
    "birthday": [
        ("It's my birthday", "birthday"),
    ],
    "paige_birthday": [
        ("It's Paige's birthday", ["I know. The flutes made everybody know.", "You get her something? You better get her something."]),
    ],
}
CANDY = ["Here. A fun size Snickers. Fun size the worst size.", "Take a Kit Kat. Don't trade it. Eat it.", "Here. It's a Tootsie Roll. I'm sorry."]
NO_MORE_CANDY = ["I already gave you some. Go knock on somebody else.", "That's all I got bro. I ate the rest."]
BIRTHDAY_MATE = ["Happy birthday bruh! Here. It's twenty points. It's the thought.", "Ayy happy birthday! Seventeen! Here. Don't spend it on nothing smart.", "Happy birthday bro. I ain't got nothing but here. Twenty points."]
BIRTHDAY_AGAIN = ["You told me already bruh. Happy birthday again.", "I know! Happy birthday! Still!"]

PAIGE_TOPICS = {
    "halloween": [
        ("What are you going as?", ["A mango. Nobody will get it. You'll get it.", "The flutes are going as the flute section. It's just our concert clothes. It's very spooky."]),
    ],
    "thanksgiving": [
        ("What are you thankful for?", ["The flute section. My dad's electric knife. And you. Not in that order.", "You. And first chair someday. You first though."]),
    ],
    "christmas": [
        ("What do you want for Christmas?", ["Honestly? A new flute case. And for you to come to the concert.", "Nothing. Okay something. Something mango."]),
    ],
    "valentines": [
        ("Will you be my valentine?", {"cold": ["Oh. Um. Maybe ask me again next year?", "That's really sweet. I don't know you that well yet."],
                                       "warm": ["Are you asking? Like really? Okay. Maybe. Yes. Maybe yes.", "I'll think about it. I thought about it. Yes."],
                                       "mine": ["You're already my valentine. You were my valentine before it was Valentine's.", "Yes. Obviously. I made you a card. It has a mango on it."]}),
    ],
    "birthday": [
        ("It's my birthday", ["Happy birthday! I know. I knew. Alena told me. Twice.", "Happy birthday Jayden. I wanted to say it first. Did I say it first?"]),
    ],
}
PAIGE_BIRTHDAY = {
    "hi": ("Happy birthday Paige", ["Thank you! The flutes sang. In a round. It took nine minutes.", "Thank you! I'm a whole year older. I feel exactly the same. Is that normal?"]),
    "gift": "I got you something",
}
PAIGE_GIFTS = [  # (what, price in points, how much she likes it, what she says)
    ("A mango smoothie", 80, 3, "Mango? How did you know. Nobody knows. Did Alena tell you? Don't answer. Thank you."),
    ("A cleaning kit for her flute", 150, 2, "Oh my gosh. The good swab. You went to the music store for me? Thank you."),
    ("A card you brailled yourself", 0, 2, "It's dots. I can't read it. Tell me what it says. No. Don't. I'm keeping it. It's perfect."),
]
PAIGE_GIFT_DONE = "You already gave me something. It was perfect. You don't have to do it again."

ALENA_TOPICS = {
    "halloween": [("What are you going as?", ["A college student. It's the scariest thing I know.", "My brother a subwoofer so I'm going as the car."])],
    "thanksgiving": [("Are you coming Thursday?", ["Your mom said I'm welcome. I'm coming for the food. And you. The food first.", "My brother gon drop me off. You gon hear it from the kitchen."])],
    "christmas": [("What do you want for Christmas?", ["My braille. On time. One time.", "Nothing. A new cane tip. A man at the college stepped on mine."])],
    "valentines": [("Got a valentine?", ["Bruh. I'm in statistics. I don't have time for love.", "A college boy said he likes my cane. I said thanks it's new."]),
                   ("What do I do for Paige?", ["A card. In braille. She can't read it. That's the point.", "Something mango. Trust me. Don't ask me how I know."])],
    "birthday": [("It's our birthday", ["It's YOUR birthday. Your sister birthday too. I'm coming tonight.", "Happy birthday Jayden. I got you something. You gon see."])],
}
SISTER_TOPICS = {
    "birthday": [("Happy birthday to us", ["Happy birthday to me. You was second. I came out first and I'm never letting that go.", "Happy birthday. I'm still older. By four minutes. That's four minutes of wisdom."])],
    "christmas": [("What do you want for Christmas?", ["Forgive all my IOUs. That's the gift.", "A new rosary. The old one got confiscated. Don't ask."])],
}

# ----------------------------------------------------------------- the birthday party

PARTY_ARRIVE = {
    "mom": "Happy birthday to my babies! Both of y'all! Everybody in the living room!",
    "sister": "It's my birthday too. Everybody be aware.",
    "alena": "Happy birthday! My brother dropped me off. You heard it.",
    "paige": "Happy birthday Jayden. Hi. Hi everybody. Hi. I brought something.",
    "dre": "Happy birthday bro. I made you a business card. It says Jayden. Birthday.",
    "mike": "HAPPY BIRTHDAY! Is there cake? Where's the cake? Happy birthday.",
    "quan": "Happy birthday bro. My uncle say happy birthday. He don't know you.",
    "kiara": "Happy birthday! Celeste say happy birthday from Canada. She said sorry too. For nothing.",
}
PARTY_CLASH = [  # (who, text): the table, everybody at once
    ("sister", "Alena you still at the college? They let you just leave?"),
    ("alena", "Whenever I want. I left twice today."),
    ("mom", "Mike baby that's the centerpiece. That ain't food."),
    ("mike", "Everything is food ma'am."),
    ("dre", "Ms. Jayden's mom. I have a proposal."),
    ("mom", "I don't work baby. I'm never gon work."),
    ("paige", "Your house is so nice. Is that a bong? That's a vase. It's a vase."),
    ("sister", "It's a bong."),
    ("quan", "Bro your mama cool."),
    ("kiara", "Sorry. Celeste says sorry. Sorry."),
]
CAKE = [
    ("mom", "Okay everybody. Cake. Seventeen candles on his half. Seventeen on hers."),
    ("sister", "Why do I got the side with the frosting smudge?"),
    ("mom", "Make a wish babies. Don't say it out loud."),
    ("sister", "I wished you'd pay me back."),
    ("mom", "You said it out loud."),
]
CAKE_AFTER = [
    ("mike", "Can I have the corner? Both corners? All four?"),
    ("alena", "It's so good. It's chocolate. It's confusing. I thought it was vanilla."),
    ("paige", "This is the best cake I've ever had. What is that? Is that mango?"),
    ("mom", "It's a little mango. Don't tell nobody."),
]
PRESENTS = {  # who: (what they say, what you get: points, or a thing in moments.give)
    "mom": ("Here baby. I don't know what's in it. I gave my card to the store and said make it good.", ("points", 1000)),
    "sister": ("Here. I'm paying back one IOU. One. Happy birthday.", ("iou", 0)),
    "alena": ("It's a card. In braille. Read it. Read it out loud. No don't. Okay read it.", ("points", 300)),
    "paige": ("It's a mango candle. I know. I KNOW. Just smell it.", ("points", 200)),
    "dre": ("It's an investment. In you. It's points. Give it back with interest.", ("points", 500)),
    "mike": ("I was gon get you something. Then I ate it. Happy birthday.", ("points", 0)),
    "quan": ("My uncle said he'll drive you once. Anywhere. He don't know you but he said it.", ("points", 250)),
    "kiara": ("Maple candy. From Canada. Celeste sent it. She said sorry it's small.", ("points", 250)),
}
SISTER_CARD = "It's a card. She wrote it in braille. She doesn't know braille. It's dots. It's a lot of dots."
DAD_CARD = "There's a card from your father on the table. No note. The Hammer logo and {points} points in it. Your mom reads it twice, and puts it face down."
PARTY_DONE = "The party's over. Everybody went home full. Your mom's asleep on the couch in a party hat. {points} points in presents, in your shoebox."

# ----------------------------------------------------------------- Thanksgiving and Christmas

THANKSGIVING = [
    ("mom", "Okay. Okay. It's done. I did it. It's mostly done."),
    ("sister", "Mom why is the turkey still cold in the middle?"),
    ("mom", "It's thawing. It's a process baby. Eat the outside."),
    ("guest", "The mac and cheese is so good though."),
    ("mom", "I bought that. I'm being honest on Thanksgiving."),
    ("sister", "Okay everybody say what you thankful for. Me first. I'm thankful I got a twin to blame."),
    ("mom", "I'm thankful for my babies. And the alimony. And the good turkey place that opens tomorrow."),
]
THANKSGIVING_DONE = "Dinner's done. It was mostly sides. {points} points. Your phone buzzes on the table: a text from your father."
CHRISTMAS = [
    ("mom", "Merry Christmas babies! Open everything! I don't remember what I bought!"),
    ("sister", "It's a rosary. It's a new rosary. How did you know?"),
    ("mom", "The nuns called me."),
    ("sister", "What did you get him?"),
    ("mom", "The same as you. In a different box. I'm fair."),
    ("sister", "Here. Merry Christmas. It's an IOU but it's wrapped."),
]
CHRISTMAS_DONE = "Presents are open. Your mom put {points} points in your shoebox and two packs of kreteks from Bali in your stocking. Your father's card is on the fridge."

# ----------------------------------------------------------------- Alena's last semester

ALENA_LEAVING = [  # on FaceTime and face to face, the last two weeks
    ("You're really leaving?", ["After this semester. Full time at the college. I'm gon be a real college student. With a meal plan.",
                                "Yeah. Mama Johnson signed off. The college got a blind kid program. It's me. I'm the program."]),
    ("Who am I gonna talk to in the office?", ["Mama Johnson. The embosser. The chair that screams. You got options.",
                                               "Bruh you gon be fine. You the only other one now. That's a title."]),
    ("What's it gonna be like?", ["Big. Loud. Nobody gon walk me to class. I'm scared. Don't tell nobody I said that.",
                                  "I don't know. I'll call you and tell you. Every week. I'm serious."]),
    ("I'm gonna miss you", ["Stop. I'm not gon cry in a parking lot. Okay I might.", "I'm gon miss you too. You the only one who know what it's like."]),
]
ALENA_LAST_DAY = "This is your last day"
ALENA_GOODBYE = [
    ("alena", "So. This it. Last day."),
    ("you", "You gon call me?"),
    ("alena", "Every week. I said it. I'm gon do it. I'm gon call you from the meal plan."),
    ("tvi", "Twenty six years and I still hate this part. Come here baby."),
    ("alena", "Bye Mama Johnson. Thank you for the braille. Even the statistics."),
    ("tvi", "Especially the statistics. I brailled every damn one of them."),
    ("alena", "Bye Jayden. You the only other one now. Don't mess it up."),
]
ALENA_GOODBYE_DONE = "Outside, her brother's car pulls off with the subs going. You can hear it all the way down the block. She's on FaceTime now, whenever you want."
ALENA_NO_BYE = "you didn't even say bye. it's ok. I'm at college. I'll call you. every week I said it"
TVI_ALENA_GONE = [
    "It's just you in here now honorable. I put her chair in the closet. I couldn't look at it.",
    "Twenty six years baby. They all leave. The good ones call. She gon call.",
]
ALENA_COLLEGE = {
    "hello": ["Hey Jayden. I'm in the dining hall. It's so loud. I love it.", "Hey! I'm on the quad. I think. Somebody said quad."],
    "first": ["the college gave me a meal plan. I've eaten four breakfasts", "my roommate labeled everything in the fridge in braille. she don't know braille. it's dots",
              "a professor said I'm the first blind student he ever had. I said I'm the first one in most places", "call me. I'm serious. every week"],
    "topics": [
        ("How's college for real?", ["Big. Loud. I got lost four times. On purpose twice.", "I love it. I miss the office though. I miss the chair that screams."]),
        ("Do you miss us?", ["Every day. Tell Mama Johnson I said hi. Tell her the college braille is worse than hers.", "I miss you. I miss Paige's flute through the wall. Don't tell her."]),
        ("Who walks you to class?", ["Nobody. I walk me to class. It's amazing.", "A boy offered. I said I'm good. He walked next to me anyway. He's nice."]),
        ("What do I say to Paige?", "paige"),
    ],
}

# ----------------------------------------------------------------- dinner at Paige's

PAIGE_INVITE = "my parents want to meet you. dinner Saturday at my house? my mom will pick you up. she's going to ask if you need help with your seatbelt. say no"
PAIGE_INVITED = "Dinner at Paige's. Her mom's picking you up at the front door tonight."
PAIGE_DINNER_ARRIVE = [
    ("paige_mom", "Hi sweetheart! Come in! Watch the step! There's no step. I just say that."),
    ("paige", "Mom."),
    ("paige_dad", "Jayden. Good to meet you. Firm handshake. I like that. Paige says you play piano."),
    ("paige_mom", "Sit here honey. Let me get your plate. I cut everything up. Is that okay? I cut it very small."),
    ("paige", "Mom he can cut his own food."),
]
PAIGE_QUESTIONS = [  # (her dad's question, [(what you say, how she likes it, what he says back)])
    ("So. What are your plans? After high school?", [
        ("College. Maybe music.", 1, "Music. Good. Good. Have a backup plan. I say that to Paige too. She doesn't listen."),
        ("Honestly? I'm figuring it out. I'm in high school.", 1, "Ha. Honest. I like honest. I didn't know either. I sold insurance for twenty years."),
        ("I kind of already have a job.", -1, "A job? Good for you. What kind of job?"),
    ]),
    ("How do you get around? If you don't mind me asking.", [
        ("My cane. And the bus. I'm good.", 1, "The bus! Independent. Paige takes the bus. She's always on the bus."),
        ("I listen. You'd be surprised what you hear.", 1, "Huh. I guess you hear everything. I'll keep my voice down. Ha."),
        ("Paige walks me places.", 0, "Does she now. Does she now."),
    ]),
    ("Do you like sports? Football?", [
        ("I listen to games on the radio.", 1, "The radio! That's how my dad did it. That's the real way. You and me. We'll listen sometime."),
        ("Not really. Music's my thing.", 0, "That's fine. That's fine. I'm just a dad. I ask about football. It's the law."),
        ("I like fight club.", -1, "Fight club? Like the movie? Ha. Ha. Like the movie right?"),
    ]),
]
PAIGE_MANGO = [
    ("paige_mom", "Who wants dessert? I made mango pie. Nobody in this house eats mango. I don't know why I made it."),
    ("paige_dad", "Paige hates mango. Ever since she was little."),
]
PAIGE_MANGO_CHOICES = [
    ("Keep her secret: say you'll have hers", 2, [("you", "I'll have hers."), ("paige_dad", "Ha. Brave man."), ("paige", "Thank you.")],
     "Under the table Paige squeezes your hand. She eats half of yours anyway."),
    ("Tell them she secretly loves it", -1, [("you", "She loves mango."), ("paige", "Jayden!"), ("paige_dad", "Since when?"), ("paige_mom", "I KNEW it. I knew it.")],
     "Paige is pink for the rest of dessert. She has two slices."),
]
PAIGE_DINNER_BYE = [
    ("paige_dad", "Jayden. You're welcome here anytime. I mean that. Bring the radio."),
    ("paige_mom", "Let me walk you to the car. There's a step. There's no step."),
    ("paige", "Bye. Thank you for coming. They love you. I can tell. My dad never says anytime."),
]
PAIGE_DINNER_DONE = "Her mom drives you home with the seat heater on, telling you which turns she's taking."
PAIGE_DAD_HI = ["Is that Jayden? Hi Jayden! Bring the radio! Okay okay I'm leaving.", "Tell him I said hi. Tell him about the radio."]

# ----------------------------------------------------------------- the school board (a mission for Tyler)

BOARD_OFFER = "Fellow teen. The school board visits this week. I require assistance. Come to my office door."
BOARD_ASKS = [
    ("principal", "Fellow teen. Thank you for coming. The school board is walking the hallway today. If they find problems I will be. How do teens say. Fired."),
    ("you", "What do you need?"),
    ("principal", "Calm. Keep the hallway calm. No announcements on the PA. No vapes where I can see. And when they pass say something good about me. I am a good principal. And a fellow teen."),
    ("you", "Why me?"),
    ("principal", "You are the most innocent student in this building. Everybody says so. Nobody would ever suspect you of anything."),
]
BOARD_CALLS = ["Fellow teen. Over here. It is I. Tyler.", "Psst. Student. The board is coming. Come here."]
BOARD_JACKSON = "Mr. Tyler! Mr. Tyler! I have a report! The hallway has a vape problem! Sir!"
BOARD_TYLER_HUSH = "Jackson. Not now. Not today. Please Jackson."
BOARD_SPOILED = "The board heard that. Tyler is sweating through his suit. Keep it quiet till the next bell."
BOARD_SAY = [  # what you say to the board as they pass, and what Tyler says after
    ("This school changed my life", "You said my school changed your life. I will be thinking about that for the rest of my career. Which continues."),
    ("Mr. Tyler is a great principal. And a fellow teen", "You called me a fellow teen in front of the board. They wrote it down. I do not know if that is good."),
    ("Braille club is very active", "Braille club. Yes. Very active. Nobody knows what they do. The board loved it."),
]
BOARD_MEMBER = "Good afternoon young man. We're with the school board. How do you like it here?"
BOARD_DONE = "The board leaves. Tyler keeps his job. He shakes your hand for much too long."

# ----------------------------------------------------------------- how the ring started

RING_ASK = "How did all this start?"
RING_STORY = [
    "Sit down honorable. Close the door. Twenty six years I been doing this. You know how many of them the braille came on time? None.",
    "My first year I had a little boy. Fourth grade. His whole math book came in October. October baby. He sat in class with nothing for two months.",
    "I called the district. I called the state. I called the printing house. A man told me he'd put it in a queue. A queue.",
    "So I learned the embosser myself. Stayed late. Brailled every page. And you know what I noticed? Nobody checks a TVI's boxes. Nobody.",
    "Big boxes of dots. Go anywhere in the building. The principal hold the door for you. Twenty six years of principals holding the door for me baby.",
    "It started small. Candy. Then it wasn't candy. And every dime went back to the kids. Cane tips. Braille paper. That good embosser. I bought that embosser.",
    "That's how. The district never sent nothing so I sent it myself. Honorable.",
]
RING_FOLLOW = [
    ("Who had my spot before me?", [
        "His name was Terrence. Totally blind. Quiet. Could walk this whole building in the dark. Well.",
        "He ran volume 23 four years. Never got caught. Not once. Graduated with honors. He cried at the ceremony. I cried at the ceremony.",
        "He's at a law school now baby. Studying to be a lawyer. I told him he better not ever come after me.",
    ]),
    ("Did Big Mark know him?", [
        "Know him? Mark taught him the business side. Terrence used to sit in that club when it was a laundromat. Mark was the laundromat.",
        "That's how me and Mark met. Over a blind boy with a backpack. Two rings and one kid in the middle. Sound familiar?",
    ]),
    ("What set it off for you? Really?", [
        "A form. A form baby. The district sent me a form to say the braille was late. The form came on time. The braille didn't.",
        "I read that form and something in me just said. Okay. Okay then. We gon do it ourselves.",
        "Don't look at me like that. You'd have done the same. You did do the same.",
    ]),
    ("Are you ever gonna stop?", [
        "When the braille come on time. So never.",
        "When I retire honorable. And then I'm gon give it to somebody. Somebody I trust. Somebody nobody would ever suspect.",
    ]),
]
RING_LOCKED = "Mama Johnson looks at you a long time. Not yet honorable. Ask me when you been here longer."

# ----------------------------------------------------------------- New Year's Eve at the De Facto

COUNTDOWN_START = "Alright alright everybody! It's almost midnight! Get ready! Here we go!"
COUNTDOWN = ["Ten!", "Nine!", "Eight!", "Seven!", "Six!", "Five!", "Four!", "Three!", "Two!", "One!"]
COUNTDOWN_END = "HAPPY NEW YEAR! Everybody hit it! Big Mark's buying the mocktails!"
COUNTDOWN_DONE = "The whole De Facto goes up at once. Confetti cannons, the bass, everybody yelling. {points} points."


# ----------------------------------------------------------------- spring, prom, the last day, summer (the user, 2027-01-01)

NEWS.update({
    "spring_break": [
        "Spring break starts Monday. I will be at a beach. I will not be thinking about this building.",
        "Reminder. Spring break is one week. Not two. Several of you took two last year. I have the list.",
    ],
    "prom": [
        "Prom is Saturday in the gym. I will be chaperoning. I will also be dancing. Those are not the same job.",
        "Prom tickets are on sale at lunch. There is no alcohol at prom. There is punch. The punch is being watched.",
    ],
    "school_out": [
        "This is the last week of school. Return your library books. Return my vending machine. You know who you are.",
        "Seniors. Please stop carrying freshmen out the front door. They are not graduating. Put them down.",
    ],
    "school_out_day": [
        "Today is the last day of school. I want to say something meaningful. I have nothing. Have a safe summer. Please.",
        "The last day. I survived another year. Several of you are why that was hard. Have a great summer.",
    ],
    "first_day": [
        "Welcome back to a brand new year. New faces. New rules. The same vending machine. Do not touch it.",
        "Welcome back. I am still the principal. I did not take the job in Tuscaloosa. They did not call.",
    ],
})

CHATS.update({
    "spring_break": [
        ["What you doing for spring break?", "Nothing. Sleeping. Eating.", "That's the best spring break."],
        ["My cousin going to Panama City.", "On the bus?", "On the Greyhound bro. Fourteen hours."],
        ["One more day bruh.", "Then a whole week.", "I'm not even coming back. I'm just gon be on break forever."],
    ],
    "prom": [
        ["Who you taking to prom?", "I'm going with the group.", "The group is just you and Jordan bro."],
        ["Jordan rented a tux that's purple.", "Like light purple?", "Like grape. He look like a Jolly Rancher."],
        ["The flutes going to prom together.", "All of them?", "All fourteen. In matching dresses. They practiced walking in."],
        ["Tyler chaperoning prom.", "Tyler the principal?", "He said he's going as a student. He bought a corsage."],
    ],
    "school_out": [
        ["Sign my yearbook.", "What I write?", "Anything. Just don't write have a great summer. Everybody write that."],
        ["Summer bro. SUMMER.", "Three months.", "Three months of nothing. I'm so ready."],
        ["You gon miss this place?", "No.", "Me neither. I'm gon miss the vending machine though."],
    ],
    "first_day": [
        ["New year bro.", "Same school.", "Same everything. They ain't even paint."],
        ["Who your homeroom?", "Same as last year.", "They just moved everybody up a number."],
    ],
})

TEXTS["spring_break"] = {
    "mom": ["spring break! I'm not driving you anywhere. the bus goes everywhere", "your sister's school gets Holy Week off too. y'all home together. God help me"],
    "sister": ["we home the same week. don't touch my side of the couch", "spring break and I gotta go to church every day. that's not a break that's a shift"],
    "alena": ["I'm HOME for spring break. college gave me a week. come see me", "my brother picked me up and played the subs the whole way. my ears are ringing"],
    "devin": ["spring break bro what we doing", "I'm finna sleep till wednesday"],
    "tvi": ["Enjoy spring break honorable. The office closed. Volume 23 closed. I'm at the beach", "Rest up baby. Don't do nothing I wouldn't do. That's a long list"],
    "paige": ["spring break! the flutes have sectionals anyway. on BREAK", "want to hang out this week? the arcade? I'll beat you at the claw"],
}
TEXTS["prom"] = {
    "mom": ["prom Saturday! I'm taking a thousand pictures. I don't care if you can't see them", "I ordered you a suit. it's on the bed. it's velvet. you're welcome"],
    "sister": ["a boy from the church school asked me to THEIR prom. the nuns chaperone. I'm going anyway", "send me a picture. I know you can't take one. figure it out"],
    "alena": ["it's your prom? ask Paige. if you don't ask Paige I'm driving down there", "I didn't go to my prom. I was at college. I regret nothing. go to yours"],
    "devin": ["bro we going to prom as a group. the group is me and you", "I rented a tux. it's too big. it's fine. I'll grow"],
    "tvi": ["Prom Saturday honorable. Don't sell nothing at prom. Just dance", "Mama Johnson chaperoning. I'm watching the punch and the bathroom. Both"],
    "paige": ["the flutes are all getting ready at my house. it's so much hairspray", "prom is Saturday. I'm so nervous. why am I nervous"],
}
TEXTS["school_out"] = {
    "mom": ["last day of school! I'm so proud. you passed. I think you passed", "summer! you and your sister home all day. I'm getting a pool"],
    "sister": ["we got out yesterday. catholic school finishes first. we won", "summer. three months of you. pray for me"],
    "alena": ["you finished junior year!! I'm so proud. I'm coming home next week", "college done for the summer. I'm home. we should hang out every day"],
    "devin": ["LAST DAY BRO", "sign my yearbook. I'll braille it for you. I can't braille"],
    "tvi": ["Last day honorable. You did good this year. You never got caught. That's an A", "Come by the office today baby. I'm giving out summer bonuses. Braille ones"],
    "paige": ["last day!! sign my yearbook? I'll sign yours. I'll press really hard so you can feel it", "summer! the flutes have summer band camp. I'll text you from band camp"],
}
TEXTS["summer"] = {
    "mom": ["I'm at the pool. we don't have a pool. I'm at somebody's pool", "it's too hot to do anything. let's do nothing together"],
    "sister": ["it's 100 degrees and the AC making a noise", "I'm bored. entertain me. not like that"],
    "alena": ["it's summer and I'm still waking up at 7 for class I don't have", "come over. my brother got a new sub. it's illegal probably"],
    "devin": ["bro it's so hot", "summer league at the rec center. I'm benched. on purpose"],
    "tvi": ["Summer honorable. I'm still in the office. Extended school year. Braille don't take a break", "Come by if you bored baby. I got summer work. Braille work"],
    "paige": ["band camp is so hot. the flutes are wilting", "I'm home from band camp! I got a sunburn on only one arm"],
}
TEXTS["july4"] = {
    "mom": ["fourth of july! fireworks on the porch tonight. I bought the big ones", "your father used to do the grill. now I do the grill. I'm better"],
    "sister": ["fireworks tonight. I'm holding the sparklers. you're not", "the neighbors already started. or those are shots. this neighborhood"],
    "devin": ["HAPPY FOURTH BRO", "my uncle got fireworks from Tennessee. they're not legal here. they're legal there"],
    "paige": ["happy fourth! the flutes are playing in the parade. in the heat. in black", "fireworks tonight? I'll tell you what colors they are"],
}
TEXTS["first_day"] = {
    "mom": ["first day back baby! senior year! my baby's a senior", "have a good first day. don't get expelled. it's the first day"],
    "sister": ["first day. new nun. she's young. she's scary", "senior year. we old now"],
    "alena": ["first day of sophomore year of college. I'm a veteran now", "have a good first day. say hi to Mama Johnson. tell her the college braille still late"],
    "tvi": ["Welcome back honorable. Senior year. Come see me second period. Business as usual", "New year baby. New students. Same volume 23"],
    "paige": ["first day! I'm first chair now. FIRST CHAIR", "senior year. we're seniors. that's so weird"],
}

MOM_HOME.update({
    "spring_break": ["Spring break baby. I took the week off. I'm joking. I don't work.", "You and your sister home all week. I hid the good snacks."],
    "prom": ["Prom this week! Your suit's on the bed. It's velvet.", "I'm so excited. Are you excited? I'm excited for you."],
    "school_out": ["Last week of school! Then summer! Then I got you both all day. Oh no.", "Almost summer baby. I'm so proud of you. For whatever you did."],
    "summer": ["It's summer baby. Do whatever. Don't do it in the house.", "Too hot to cook. We eating cereal. It's summer cereal."],
    "july4": ["Happy Fourth baby. Fireworks on the porch tonight.", "I'm grilling. I'm scared of the grill. I'm grilling anyway."],
})
TVI_SEASON.update({
    "spring_break": ["Spring break next week honorable. The office closed. Don't come by. I mean it. Come by once."],
    "prom": ["You going to prom baby? Wear something nice. I'll be at the punch bowl. Watching it."],
    "school_out": ["Last week honorable. Twenty six years. Twenty seven now. You was one of the good ones this year.", "Summer baby. I'll be here in the summer. Extended school year. And extended business."],
    "first_day": ["Welcome back honorable. Senior year. You know the routine. Embosser first.", "Look at you. Taller. Same cane. Sit down baby."],
})
TVI_LAST_DAY = "Here baby. Your summer bonus. {points} points. For a year of tactile learning materials. Have a good summer honorable."

MATE_TOPICS.update({
    "spring_break": [("What you doing for spring break?", ["Nothing. Sleeping. It's gon be beautiful.", "Going to my granny house. She got cable.", "Panama City. On the Greyhound. Pray for me."])],
    "prom": [("You going to prom?", ["Yeah. With the group. The group is four people and one of them's a flute.", "I rented a tux. It's purple. Don't say nothing.", "Nah. I'm gon stand outside and watch everybody walk in. That's my prom."])],
    "school_out": [("Sign my yearbook", ["Here. I wrote have a great summer. Sorry. I panicked.", "I wrote my number in braille. I don't know braille. It's just dots.", "Done. I drew you a Geek Bar. It's a rectangle."])],
    "summer": [("What you doing this summer?", ["Summer league. I'm benched. On purpose.", "Nothing. I'm gon sit in front of the fan for three months.", "My mama got me a job. At the car wash. The manager hate me already."])],
    "first_day": [("What you do this summer?", ["Nothing. It was perfect.", "Car wash. I'm never washing a car again in my life.", "Grew an inch. That's it. That's the whole summer."])],
})
PAIGE_TOPICS.update({
    "spring_break": [("Want to hang out over break?", ["Yes! The arcade? I want to win you something from the claw.", "I have sectionals Tuesday. Every other day I'm free. For you."])],
    "prom": [("Will you go to prom with me?", {"cold": ["Oh. Um. I'm going with the flutes. All of them. Sorry.", "That's really nice. I think I'm going with the section. Ask me next year?"],
                                              "warm": ["Are you serious? Yes. Yes. Okay. Yes.", "I was hoping you'd ask. I was going to ask you. Yes."],
                                              "mine": ["Obviously! I already have the dress! It's mango colored. Don't tell anybody.", "Yes. You're my boyfriend. I was going with you anyway. But yes."]})],
    "school_out": [("Sign my yearbook?", ["I pressed really hard so you can feel it. It says I'll miss you this summer. And a mango.", "Done. I wrote a lot. Alena can read it to you. Actually no. I'll read it to you."])],
    "summer": [("What are you doing this summer?", ["Band camp. Two weeks. It's so hot. I'll text you every day.", "Seeing you. And band camp. Mostly seeing you."])],
})
ALENA_TOPICS.update({
    "spring_break": [("How's college?", ["I'm HOME. Don't say college. I'm on break from college.", "Good. Tired. I learned what a syllabus is. It's a lie."])],
    "prom": [("Should I ask Paige to prom?", ["Yes. Today. Right now. Why are you asking me.", "If you don't ask Paige to prom I'm never speaking to you."])],
    "summer": [("What are you doing this summer?", ["Nothing. Being home. It's so quiet. I miss the dining hall.", "Come over. My brother got a new sub. The neighbors called somebody."])],
})
SISTER_TOPICS.update({
    "prom": [("Are you going to prom?", ["Their prom. The church school. With the nuns watching. It's gon be so awkward. I can't wait.", "Yes. I'm wearing your suit. The velvet one. Mom bought two."])],
    "summer": [("What are you doing this summer?", ["Church camp. Two weeks. I'm bringing contraband.", "Laying down. I'm gon lay down all summer."])],
})

# ----------------------------------------------------------------- prom night

PROM_DOOR = "The front door. It's prom night. Your mom's waiting with her phone out."
PROM_PAIGE = [
    ("paige_mom", "Pictures! Pictures! Stand closer! Paige fix his flower! Okay one more!"),
    ("paige_dad", "Jayden. Home by eleven. I'll be listening to the game. On the radio. I'll know."),
    ("paige", "You look so nice. I can tell. Your suit feels nice. It's velvet? It's so velvet."),
]
PROM_GROUP = [
    ("mom", "Pictures! I can't see the screen it's so bright. Just stand there. Perfect."),
    ("sister", "He look like a couch. A nice couch."),
]
PROM_GYM = [
    ("tell", "The gym. It's decorated with crepe paper and a disco ball somebody donated. The bass bounces off the bleachers."),
    ("principal", "Welcome fellow teens to the prom. I am Tyler. I am here as a student. And also in charge."),
    ("tvi", "Hey honorable. You look good baby. Don't touch the punch. I'm watching the punch."),
    ("jackson", "Sir. Sir. Dancing is permitted. Grinding is not. I have a chart."),
]
PROM_DANCE = "The DJ slows it down."
PROM_CHOICES_PAIGE = [
    ("Slow dance with Paige", 3, [("paige", "I don't know how to slow dance. You just sway? Okay. Okay we're swaying."), ("paige", "This is the best night. Don't step on my foot. You stepped on my foot. It's fine.")],
     "You sway for the whole song. The flutes are watching from the bleachers, all fourteen of them, and one of them is crying."),
    ("Get her a punch", 1, [("tvi", "Go ahead baby. It's just punch. I checked it four times."), ("paige", "Thank you. It's so red. Is it red? It tastes red.")],
     "You bring her punch without spilling any. She tells everyone."),
]
PROM_CHOICES_GROUP = [
    ("Dance with the group", 0, [("devin", "THIS MY SONG. This is everybody song."), ("devin", "Bro you dance like a blind kid. That's a compliment. That's a compliment.")],
     "The group dances in a circle around you. Somebody takes your cane for safekeeping and gives it back covered in glitter."),
    ("Stand by the punch with Mama Johnson", 0, [("tvi", "Smart baby. Best view in the gym. I can hear everything from here."), ("tvi", "That boy by the bleachers got a flask. Watch this.")],
     "Mama Johnson walks over to the bleachers. The flask is gone. She doesn't come back with it."),
]
PROM_CROWN = [
    ("principal", "And your prom king. Is. This is not right. It says. The blind kid. Is that allowed? It is allowed."),
    ("tell", "Half the gym is chanting. Somebody puts a plastic crown on your head."),
]
PROM_DONE = "Prom's over. You're home by eleven. {points} points, and a plastic crown."

# ----------------------------------------------------------------- the Fourth of July

JULY4_DOOR = "The front door. It's the Fourth of July, and your mom's on the porch with a lighter."
JULY4 = [
    ("mom", "Everybody back. Back. I read the box. I didn't read the box."),
    ("fx", "shot", 0.35),
    ("sister", "Was that ours?"),
    ("mom", "No. That was the neighbors. Or that was shots. In this neighborhood. Both."),
    ("fx", "shot", 0.5),
    ("sister", "That one's green. It's green and gold. It's so big. Jayden it's so big."),
    ("mom", "Happy Fourth babies. Your daddy used to do this. I'm better."),
    ("fx", "shot", 0.6),
    ("sister", "Okay that one was definitely shots."),
]
JULY4_DONE = "The porch smells like gunpowder and hot dogs. The neighborhood keeps going till two in the morning. {points} points."

# ----------------------------------------------------------------- weekend plans (the user: "Saturday and Sunday days need more progression")

PLANS = [  # (id, who asks, what it says, event, what it has to carry, days: "sat", "sun" or "any")
    ("simon", "devin", "Devin: arcade today. Get eight rounds on Simon. I bet you can't", "simon", {"rounds": 8}, "any"),
    ("moles", "devin", "Devin: beat me at whack a mole at the arcade", "moles", {}, "any"),
    ("claw", "paige", "Paige: win me something from the claw machine at the arcade?", "claw", {"won": True}, "any"),
    ("dance", "jordan", "Jordan: De Facto tonight. Get on the floor and dance", "dance", {}, "any"),
    ("gig", "bigmark", "Big Mark: the stage is open tonight little man. Play a gig", "gig", {}, "any"),
    ("vip", "bigmark", "Big Mark: come sit in VIP tonight", "vip_thing", {}, "any"),
    ("busk", "mom", "Your mom: go play on the corner on the strip. Make some money. Don't tell me how much", "busk", {}, "any"),
    ("jam", "sister", "Your sister: practise something. Anything. Through the wall", "jam", {}, "any"),
    ("lesson", "mom", "Your mom: I paid for a lesson at Guitar Center. Go take it", "lesson", {}, "any"),
    ("skate", "marcus", "Marcus: come land an ollie on the skateboard in the strip's lot", "skate", {"ok": True}, "any"),
    ("ride", "quan", "Quan: get a ride from the lot. My uncle bored", "ride", {}, "any"),
    ("fight", "mike", "Lil Mike: win one at fight club. I'm your corner man", "fight_won", {"club": True}, "any"),
    ("train", "alena", "Alena: take the train somewhere. Just to ride it. Tell me what it sounds like", "train", {}, "any"),
    ("savory", "mom", "Your mom: bring me mango sticky rice from Savory in Riversight", "savory_food", {}, "any"),
    ("chicken", "sister", "Your sister: bring me Chick-fil-A. I'll pay you back. I won't", "food", {}, "sat"),
    ("dice", "devin", "Devin: win a game of cee-lo. On the train or wherever", "dice", {"won": True}, "any"),
    ("carwash", "aaliyah", "Aaliyah: run the car wash on somebody. I wanna hear about it", "carwash", {}, "any"),
    ("steaks", "mom", "Your mom: steaks tonight. Be home in time", "steaks", {}, "sun"),
    ("bong", "mom", "Your mom: break out the bong with me later", "bong", {}, "sat"),
    ("decks", "devin", "Devin: get on the decks at Savory. The DJ likes you", "decks", {}, "any"),
    ("seen", "jordan", "Jordan: hit it where a crowd can see. Be famous", "seen", {}, "any"),
    ("sold", "og", "The OG on First Avenue: come sell on the corner", "sold", {}, "any"),
]
PLANS_MORNING = "Today's plans. {plans}. The phone has them too."
PLAN_DONE = "Plan done: {what}. {points} points."
ALL_PLANS = "All three plans done. {points} points more."
STREAK = "That's {n} days off in a row with every plan done. {points} points on top."
