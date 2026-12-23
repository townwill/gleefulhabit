// The 10 story levels and every line of dialogue. build.py puts this file into the game; blender/maps3d.py makes the maps for levels 3-10.
// STORY TEXT IS CLAUDE'S FIRST DRAFT (Dec 23, 2026). Will hasn't approved it: change any line here, then run build.py.
// tough: extra baddie health for each wave, found by a bot that plays the level until baddies get about half way in wave 1 and nearly all the way at the end
// pay: share of the usual coins. (blender/README.md, "Balance"). Change a wave and its number needs finding again.
// waves: [who, how many, seconds between them]. ranks: first armored wave, first golden wave. say: a line shouted at the start of a wave.
const LEVELS = [
  { name: "Santa's Workshop", tag: 'The Nice List is gone', money: 120, grow: 0.13, bossMul: 1, song: 'jingle', art: 'workshop',
    tough: [0.8, 1.15, 0.8, 0.8, 0.73, 1.07, 1.04, 0.87, 1.12, 1.61, 1.26, 1.68, 2.19, 2.34, 3],
    paths: [[[-1.6,1],[5,1],[5,5],[9,5],[9,2],[12,2],[12,6],[14.1,6]]],
    blocked: [[8,0],[9,0],[10,1],[15,1],[0,2],[1,2],[4,2],[7,2],[15,2],[0,3],[1,3],[14,3],[15,3],[0,4],[1,4],[2,4],[3,4],[6,4],[8,4],[11,4],[13,4],[14,4],[15,4],[1,5],[2,5],[3,5],[13,5],[14,5],[15,5],[0,6],[1,6],[2,6],[3,6],[10,6],[13,6],[14,6],[15,6],[7,7],[10,7],[11,7],[12,7]],
    waves: [
      [['naughty', 8, 1.2]], [['naughty', 12, 0.95]], [['naughty', 10, 1], ['coal', 6, 0.9]], [['naughty', 12, 0.8], ['coal', 10, 0.7]],
      [['santa', 3, 3.2], ['naughty', 10, 0.9]], [['copter', 6, 1.3], ['naughty', 12, 0.8], ['robin', 2, 3]], [['coal', 18, 0.5], ['santa', 3, 3]],
      [['naughty', 20, 0.55], ['copter', 8, 1.1], ['robin', 3, 2.5]], [['santa', 6, 2.2], ['coal', 14, 0.55]], [['yeti', 1, 1], ['naughty', 16, 0.6], ['copter', 6, 1.2]],
      [['santa', 8, 1.8], ['copter', 12, 0.8], ['robin', 4, 2]], [['coal', 30, 0.35], ['santa', 5, 2]], [['naughty', 28, 0.4], ['copter', 14, 0.7], ['santa', 7, 1.7], ['robin', 5, 1.8]],
      [['santa', 12, 1.3], ['coal', 24, 0.4], ['copter', 16, 0.65]], [['krampus', 1, 1], ['naughty', 20, 0.6], ['coal', 16, 0.5], ['robin', 6, 2]]],
    say: { 1: ['badmouthy', "Move it, Mouthy! These presents are ours now!"], 3: ['burnie', "Hot stuff, coming through!"], 5: ['notsanta', "Ho ho ho! It is I. One regular Santa."], 6: ['robin', "I steal from the good and give to... me!"], 10: ['yeti', "Giddy up, Fluffy! Freeze 'em!"], 15: ['krampus', "Enough! I will do this myself."] },
    intro: [
      ['mouthy', "Morning, everybody! Big day! I've got jokes, I've got snowballs, I've got... hey. Why is the Nice List gone?"],
      ['robot', "Beep. Scanning shelf. Nice List: missing. Cookies: also missing."],
      ['mouthy', "The cookies were me. The list was NOT me."],
      ['badmouthy', "Ha! Krampus took it. He crosses your name off, and poof! No more rules. I feel GREAT!"],
      ['mouthy', "Badmouthy? You used to wrap presents next to me!"],
      ['badmouthy', "And now I'm UNwrapping them. All of them. Get 'em, boys!"],
      ['robot', "Advice: throw snow. I will drop candy. Heavy candy."] ],
    outro: [
      ['krampus', "Fine. Keep your little workshop. I still have the list, and I have a LOT of ink."],
      ['mouthy', "He's crossing off everybody! If we don't get that list back, there won't be a nice elf left."],
      ['robot', "Tracks lead across Frozen Lake. Warning: I am a robot. I sink."] ] },

  { name: 'Frozen Lake', tag: 'A wide road and slippery ice', wide: 2, reach: 0.5, money: 140, grow: 0.15, bossMul: 1.3, song: 'deck', art: 'lake',
    tough: [1.15, 1.15, 0.8, 0.8, 0.96, 0.7, 1.2, 0.99, 1.22, 2.54, 1.54, 1.74, 3.3, 2.28, 3],
    paths: [[[-1.6,1.5],[4.5,1.5],[4.5,5.5],[9.5,5.5],[9.5,1.5],[13.4,1.5]]],
    ice: [[6,5],[7,5],[8,5],[6,6],[7,6],[8,6]],
    blocked: [[0,3],[0,4],[0,5],[0,6],[0,7],[1,4],[1,6],[1,7],[2,3],[2,5],[2,7],[3,7],[5,5],[5,6],[5,7],[6,0],[6,5],[6,6],[6,7],[7,5],[7,6],[7,7],[8,0],[8,1],[8,5],[8,6],[8,7],[9,0],[9,5],[9,6],[9,7],[11,3],[11,6],[12,0],[12,7],[13,0],[13,1],[13,2],[13,5],[13,7],[14,0],[14,1],[14,2],[14,3],[14,7],[15,0],[15,1],[15,2],[15,3],[15,4],[15,6],[15,7]],
    waves: [
      [['naughty', 10, 1.1]], [['coal', 10, 0.8], ['naughty', 6, 1]], [['naughty', 12, 0.9], ['copter', 4, 1.5]], [['coal', 16, 0.6], ['robin', 2, 3]],
      [['santa', 4, 2.8], ['naughty', 12, 0.8]], [['copter', 10, 1], ['coal', 12, 0.6]], [['santa', 5, 2.4], ['robin', 4, 2.2], ['naughty', 12, 0.7]],
      [['coal', 26, 0.4], ['copter', 8, 1]], [['santa', 8, 2], ['copter', 12, 0.8]], [['yeti', 1, 1], ['coal', 20, 0.45], ['naughty', 14, 0.6]],
      [['santa', 9, 1.7], ['robin', 6, 1.8], ['copter', 12, 0.8]], [['coal', 34, 0.32], ['copter', 14, 0.7]], [['naughty', 30, 0.4], ['santa', 10, 1.5], ['robin', 6, 1.8]],
      [['copter', 22, 0.55], ['coal', 30, 0.35], ['santa', 8, 1.6]], [['yeti', 2, 9], ['naughty', 24, 0.5], ['coal', 20, 0.45], ['robin', 6, 2]]],
    say: { 1: ['badmouthy', "Wheee! Ice! We're even faster now!"], 4: ['burnie', "I don't like this. I'm melting the floor."], 10: ['yeti', "Did somebody say SNOW DAY?"], 15: ['yeti', "I brought my cousin!"] },
    intro: [
      ['brrrnard', "Shh. You're scaring the fish."],
      ['mouthy', "Hi! I'm Mouthy! Who are you? Do you live here? Is it always this cold? Why are you so tall?"],
      ['brrrnard', "Brrrnard. Yes. Yes. Good soup."],
      ['robot', "Baddies approaching. They want the sleigh. It is full of presents."],
      ['brrrnard', "They're loud. I'll freeze them."],
      ['mouthy', "Brrrnard joins the crew! Everybody say hi to Brrrnard!"],
      ['brrrnard', "Please don't."] ],
    outro: [
      ['mouthy', "We did it! Brrrnard, that was the coolest thing I ever saw. Get it? COOLEST?"],
      ['brrrnard', "...That one was all right."],
      ['robot', "New clue. A trail of ink. It goes into Candy Cane Forest."] ] },

  { name: 'Candy Cane Forest', tag: 'Two roads become one', money: 200, grow: 0.13, bossMul: 1, song: 'wish', art: 'l3', ranks: [5, 9],
    tough: [0.8, 0.8, 0.8, 0.8, 1.55, 1.35, 1.36, 1.64, 3.3, 1.75, 3.3, 2.09],
    waves: [
      [['naughty', 12, 1]], [['naughty', 12, 0.8], ['coal', 8, 0.8]], [['copter', 6, 1.3], ['naughty', 14, 0.8]], [['santa', 4, 2.6], ['coal', 12, 0.6]],
      [['naughty', 18, 0.6], ['robin', 3, 2.5]], [['copter', 12, 0.8], ['coal', 14, 0.55]], [['santa', 6, 2.1], ['naughty', 18, 0.6]], [['yeti', 1, 1], ['coal', 18, 0.5], ['copter', 8, 1]],
      [['robin', 5, 1.8], ['naughty', 24, 0.5]], [['santa', 8, 1.7], ['copter', 14, 0.7]], [['coal', 32, 0.35], ['robin', 6, 1.6]], [['bigmouth', 1, 1], ['naughty', 30, 0.45], ['santa', 6, 2]]],
    say: { 1: ['badmouthy', "Split up! They can't watch both roads!"], 5: ['robin', "Two roads, twice the loot!"], 12: ['badmouthy', "You called me a pipsqueak. WELL LOOK AT ME NOW."] },
    intro: [
      ['bowregard', "Well, I do declare. Visitors. Mind the lollipops, if you please."],
      ['mouthy', "Ooh, can I lick one?"],
      ['bowregard', "You may not. Name's Bowregard. I've been guarding these woods all on my own since my best friend up and left."],
      ['robot', "Query: who was your best friend?"],
      ['bowregard', "Fella by the name of Burnie. Warmest heart you ever met. Then Krampus crossed him off."],
      ['mouthy', "Come with us! We're getting that list back."],
      ['bowregard', "Two roads through these woods, and they all want that gingerbread house. Let's aim true, friends."] ],
    outro: [
      ['bowregard', "Not one gumdrop lost. I'm obliged to you."],
      ['mouthy', "The crew is complete! We need a team name. The Snow Pros! The Jingle Gang! Mouthy and Those Other Guys!"],
      ['brrrnard', "No."],
      ['robot', "Alert. Somebody is at the Reindeer Stables. Somebody in tights."] ] },

  { name: 'Reindeer Stables', tag: 'Robin wants every present', wide: 2, reach: 0.5, money: 220, grow: 0.14, bossMul: 1, song: 'king', art: 'l4', ranks: [5, 9],
    tough: [1.15, 1.15, 1.15, 0.99, 1.07, 1.96, 2.14, 1.59, 1.51, 2.66, 2.09, 2.13],
    waves: [
      [['robin', 4, 2.2], ['naughty', 8, 1]], [['robin', 6, 1.7], ['coal', 8, 0.8]], [['naughty', 18, 0.65], ['robin', 4, 2]], [['copter', 10, 0.9], ['robin', 5, 1.8]],
      [['santa', 5, 2.2], ['robin', 6, 1.6]], [['coal', 24, 0.42], ['robin', 6, 1.6]], [['robin', 14, 0.95]], [['yeti', 1, 1], ['robin', 8, 1.4], ['naughty', 14, 0.7]],
      [['santa', 8, 1.6], ['copter', 14, 0.7]], [['robin', 18, 0.75], ['coal', 16, 0.5]], [['santa', 9, 1.5], ['robin', 10, 1.2], ['copter', 12, 0.8]], [['bigrobin', 1, 1], ['robin', 16, 0.9], ['naughty', 22, 0.5]]],
    say: { 1: ['robin', "Lovely night for a robbery!"], 7: ['robin', "Send in all my merry men! They're all me, basically."], 12: ['robin', "Behold! Robin the MAGNIFICENT!"] },
    intro: [
      ['robin', "Good evening! I am Robin Presents. I rob. Presents. It's right there in the name."],
      ['bowregard', "Sir, those are bells on your shoes. We heard you a mile off."],
      ['robin', "They're part of the LOOK."],
      ['mouthy', "Guys, if he grabs a present he runs all the way back with it. Bonk him before he gets out!"],
      ['brrrnard', "The reindeer look worried."],
      ['robin', "The reindeer look FABULOUS. I'm taking them too. Tally ho!"] ],
    outro: [
      ['robin', "Curses! My tights! You'll never catch the rest. They're already on the train!"],
      ['mouthy', "What train?"],
      ['robin', "...I have said too much. Farewell!"],
      ['robot', "To the Train Yard. I like trains. They are my cousins."] ] },

  { name: 'Train Yard', tag: 'Look both ways: the train squashes baddies', money: 250, grow: 0.15, bossMul: 1.2, song: 'joy', art: 'l5', ranks: [5, 9],
    tough: [1.15, 1.15, 1.15, 0.95, 1.74, 1.28, 1.67, 1.8, 1.73, 3.91, 2.1, 2.89],
    waves: [
      [['naughty', 14, 0.8]], [['coal', 16, 0.6], ['naughty', 8, 0.9]], [['santa', 5, 2.2], ['naughty', 12, 0.7]], [['copter', 12, 0.8], ['coal', 12, 0.6]],
      [['robin', 6, 1.6], ['naughty', 20, 0.55]], [['santa', 8, 1.7], ['coal', 16, 0.5]], [['copter', 16, 0.65], ['robin', 6, 1.6]], [['yeti', 1, 1], ['naughty', 26, 0.45]],
      [['santa', 10, 1.4], ['copter', 12, 0.8]], [['coal', 38, 0.3], ['robin', 6, 1.5]], [['santa', 12, 1.2], ['naughty', 24, 0.45]], [['yeti', 2, 8], ['coal', 26, 0.4], ['copter', 16, 0.65], ['robin', 6, 1.8]]],
    say: { 1: ['robot', "Trains run all day. Please keep arms, legs and elves off the track."], 4: ['badmouthy', "Who parked a TRAIN here?!"], 12: ['yeti', "All aboard the snow express!"] },
    intro: [
      ['mouthy', "There! The presents are on that train! Quick, everybody, look tough!"],
      ['yeti', "Tickets, please! Just kidding. No tickets. Only stomping."],
      ['robot', "Good news. The train does not stop for baddies."],
      ['bowregard', "You mean it'll just run 'em over?"],
      ['robot', "Gently. With several tons."],
      ['brrrnard', "Freeze them on the tracks."],
      ['mouthy', "Brrrnard! That's the most you've ever said! And it's brilliant!"] ],
    outro: [
      ['mouthy', "Presents are safe! And I got to pull the horn. Best day EVER."],
      ['robot', "Cargo log: forty boxes of coal. From the Coal Mine. To: Krampus's Castle."],
      ['bowregard', "The Coal Mine. That's where they took Burnie."] ] },

  { name: 'Coal Mine', tag: 'You can’t hit what’s in the tunnel', money: 380, grow: 0.15, bossMul: 1.2, song: 'three', art: 'l6', ranks: [5, 10],
    tough: [1.15, 1.15, 1.15, 1.15, 1.71, 2.49, 1.78, 3.32, 1.89, 2.32, 1.87, 4.18, 2.38],
    waves: [
      [['coal', 16, 0.75]], [['coal', 14, 0.6], ['naughty', 10, 0.8]], [['coal', 26, 0.42]], [['santa', 6, 2], ['coal', 14, 0.55]], [['copter', 14, 0.75], ['coal', 18, 0.45]],
      [['robin', 7, 1.5], ['coal', 22, 0.42]], [['santa', 9, 1.6], ['naughty', 20, 0.5]], [['coal', 40, 0.28]], [['yeti', 1, 1], ['copter', 16, 0.65], ['coal', 18, 0.45]], [['santa', 11, 1.3], ['coal', 24, 0.4]],
      [['copter', 22, 0.5], ['robin', 9, 1.3]], [['coal', 50, 0.24], ['santa', 6, 2]], [['bigburn', 1, 1], ['coal', 36, 0.35], ['naughty', 20, 0.55]]],
    say: { 1: ['burnie', "Welcome to my house. It's a bit warm."], 8: ['burnie', "Everybody out! And I mean EVERYBODY!"], 13: ['burnie', "Bo? Is that you? ...Doesn't matter. BURN IT ALL!"] },
    intro: [
      ['bowregard', "Burnie! It's me, Bo! We built a treehouse! You burned it down, but we laughed about it!"],
      ['burnie', "I don't know any Bo. I'm on the Naughty List. It says so in ink."],
      ['mouthy', "Ink can be wrong! Ink spelled my name with three U's once!"],
      ['burnie', "This mine is full of tunnels. You can't throw a snowball at what you can't see."],
      ['robot', "He is correct. They are safe in the tunnel. They are not safe when they come out."],
      ['bowregard', "Then we'll be waiting. I'm sorry about this, old friend."] ],
    outro: [
      ['burnie', "Ow. Okay. Okay. ...Did the treehouse have a tire swing?"],
      ['bowregard', "It surely did."],
      ['burnie', "Huh. I remember that. I'm still on the list, Bo. But I'll tell you this: Krampus is building something at the Toy Factory."],
      ['robot', "The Toy Factory is where I was born. I have a bad feeling. I did not know I had those."] ] },

  { name: 'Toy Factory', tag: 'Some belts go fast. Some go backward.', wide: 2, reach: 0.5, money: 400, grow: 0.16, bossMul: 1.2, song: 'jingle', art: 'l7', ranks: [5, 10],
    tough: [0.8, 1.15, 1.15, 1.15, 0.85, 2.23, 1.43, 3.6, 1.51, 2.52, 1.34, 3.96, 1.09],
    waves: [
      [['copter', 10, 1]], [['naughty', 20, 0.6], ['copter', 6, 1.2]], [['coal', 22, 0.45], ['copter', 8, 1]], [['santa', 7, 1.8], ['naughty', 14, 0.65]], [['copter', 20, 0.6]],
      [['robin', 8, 1.4], ['coal', 24, 0.4]], [['santa', 10, 1.4], ['copter', 12, 0.8]], [['naughty', 40, 0.32]], [['yeti', 1, 1], ['copter', 20, 0.55], ['robin', 6, 1.6]], [['santa', 13, 1.15], ['coal', 22, 0.4]],
      [['copter', 32, 0.4], ['naughty', 20, 0.5]], [['santa', 12, 1.2], ['robin', 12, 1.1]], [['mega', 1, 1], ['copter', 24, 0.55], ['naughty', 28, 0.45]]],
    say: { 1: ['robot5001', "I am Elf Robot 5001. That is ONE MORE than you."], 5: ['robot5001', "Can you fly, 5000? No? Sad beep."], 13: ['robot5001', "Behold. Version five thousand and one, POINT TWO."] },
    intro: [
      ['robot', "Home. Workbench. Conveyor belts. The smell of glue."],
      ['robot5001', "Hello, old model."],
      ['robot', "That is my face. Why does it have a propeller?"],
      ['robot5001', "I am 5001. They crossed out the last zero and wrote a one. It makes me better."],
      ['mouthy', "That is NOT how numbers work! I mean, it is. But it's not how FRIENDS work!"],
      ['robot', "Crew. I would like to drop something very heavy on him."],
      ['bowregard', "He flies, partner. Best leave the high ones to me and Mouthy."] ],
    outro: [
      ['robot5001', "System... rebooting. Question. Was I... mean?"],
      ['robot', "Yes. Very."],
      ['robot5001', "Oh. I was only built last Tuesday."],
      ['robot', "It is all right. I will save you a charging spot, little brother."],
      ['mouthy', "I'm not crying, YOU'RE crying! Okay, he says Krampus sent a fake Santa to the North Pole Mall. Let's go!"] ] },

  { name: 'North Pole Mall', tag: 'Three doors, too many Santas', money: 380, grow: 0.16, bossMul: 1.2, song: 'king', art: 'l8', ranks: [6, 11],
    tough: [0.8, 0.98, 0.86, 0.88, 1.31, 3.1, 1.58, 2.97, 2.19, 3.07, 2.79, 4.4, 4.4, 3.39],
    waves: [
      [['santa', 4, 2.4], ['naughty', 9, 0.9]], [['naughty', 24, 0.5]], [['santa', 6, 1.9], ['coal', 12, 0.6]], [['copter', 15, 0.7], ['robin', 6, 1.6]], [['santa', 9, 1.5], ['naughty', 15, 0.6]],
      [['coal', 36, 0.32]], [['santa', 12, 1.2], ['copter', 12, 0.8]], [['robin', 12, 1.1], ['naughty', 24, 0.45]], [['yeti', 1, 1], ['santa', 9, 1.5], ['coal', 18, 0.45]], [['santa', 16, 1]],
      [['copter', 27, 0.45], ['robin', 9, 1.3]], [['naughty', 45, 0.3], ['santa', 9, 1.5]], [['santa', 18, 0.9], ['coal', 24, 0.4]], [['bigsanta', 1, 1], ['santa', 12, 1.4], ['robin', 9, 1.5], ['naughty', 24, 0.5]]],
    say: { 1: ['notsanta', "Ho ho ho! Which one of us is the real Santa? Trick question!"], 10: ['notsanta', "Quick, everybody be Santa! More Santa!"], 14: ['notsanta', "This time there's NINE of us in here!"] },
    intro: [
      ['notsanta', "Ho! Ho! Ho! Who wants to tell Santa a wish?"],
      ['mouthy', "Your belly button is waving at me."],
      ['notsanta', "That is... my watch."],
      ['notsanta', "(Psst! Put your hand in!) (YOU put your hand in!) (I'm the legs, leave me out of it!)"],
      ['brrrnard', "It's three elves in a coat."],
      ['notsanta', "HOW DARE YOU. We are ONE regular Santa. Boys! Every door! Go, go, go!"] ],
    outro: [
      ['notsanta', "Okay, okay! We're three elves! It's really hot in the middle!"],
      ['mouthy', "Where's Krampus?"],
      ['notsanta', "Up past the storm, in the castle. But nobody gets through the Blizzard. It eats sound. You can't even hear yourself talk!"],
      ['mouthy', "...Can't hear myself TALK?"],
      ['brrrnard', "I'm starting to like this plan."] ] },

  { name: 'The Blizzard', tag: 'When the wind howls, elves can’t see far', money: 700, grow: 0.11, bossMul: 0.9, song: 'bells', art: 'l9', ranks: [5, 10], gust: true,
    tough: [1.15, 1.15, 1.15, 0.8, 1.49, 1.43, 0.94, 1.15, 3.6, 1.52, 1.87, 2.3, 3.62, 2.44],
    waves: [
      [['naughty', 18, 0.7]], [['coal', 24, 0.45]], [['santa', 8, 1.6], ['naughty', 14, 0.6]], [['copter', 12, 0.8], ['coal', 14, 0.55]], [['robin', 10, 1.2], ['santa', 6, 1.9]],
      [['yeti', 1, 1], ['naughty', 24, 0.45]], [['copter', 18, 0.6], ['robin', 8, 1.4]], [['santa', 14, 1.05], ['coal', 24, 0.4]], [['naughty', 48, 0.28]], [['yeti', 2, 6], ['copter', 20, 0.55]],
      [['santa', 16, 0.95], ['robin', 12, 1.1]], [['coal', 56, 0.22], ['copter', 18, 0.6]], [['santa', 18, 0.85], ['naughty', 30, 0.4]], [['yeti', 4, 5], ['santa', 10, 1.5], ['coal', 30, 0.4], ['robin', 8, 1.6]]],
    say: { 1: ['brrrnard', "They're coming from both sides."], 6: ['yeti', "Now THIS is weather!"], 14: ['yeti', "Whole family's here! Say hi to Grandma!"] },
    intro: [
      ['mouthy', "............"],
      ['bowregard', "Mouthy? You all right? You ain't said a word in an hour."],
      ['mouthy', "I'm scared. There. I said it. It's dark, and it's loud, and I can't think of one single joke."],
      ['brrrnard', "I'll do one. What do snowmen eat for breakfast?"],
      ['mouthy', "...What?"],
      ['brrrnard', "Snowflakes."],
      ['mouthy', "Brrrnard! You told a JOKE! Okay. Okay! Get the fire going. They're coming from both sides, and I am BACK, baby!"] ],
    outro: [
      ['robot', "Storm passing. Visibility: good. Castle ahead. It is pointy."],
      ['mouthy', "Before we go in... thanks for the joke, Brrrnard."],
      ['brrrnard', "Don't get used to it."],
      ['bowregard', "Checked your arrows? Snowballs? Heavy candy? Then let's go knock on that door."] ] },

  { name: 'Krampus’s Castle', tag: 'Get the list. Check it twice.', wide: 2, reach: 0.5, money: 500, pay: .85, grow: 0.17, bossMul: 1.3, song: 'rest', art: 'l10', ranks: [5, 10], embers: true,
    tough: [1.15, 1.15, 1.15, 1.15, 2.18, 1.3, 3.39, 2.73, 3.93, 1.35, 4, 4.4, 4.4, 4.4, 4],
    waves: [
      [['naughty', 24, 0.55]], [['coal', 30, 0.38], ['copter', 8, 1]], [['santa', 10, 1.4], ['robin', 8, 1.4]], [['copter', 26, 0.45], ['naughty', 20, 0.5]], [['yeti', 2, 6], ['coal', 24, 0.4]],
      [['bigrobin', 1, 1], ['robin', 16, 0.8], ['naughty', 20, 0.5]], [['santa', 16, 0.95], ['coal', 24, 0.4]], [['bigburn', 1, 1], ['coal', 50, 0.25]], [['naughty', 50, 0.26], ['copter', 20, 0.55]], [['mega', 1, 1], ['copter', 30, 0.42], ['robin', 10, 1.2]],
      [['santa', 22, 0.75], ['naughty', 30, 0.4]], [['bigsanta', 1, 1], ['santa', 12, 1.2], ['coal', 30, 0.38]], [['yeti', 4, 4], ['copter', 30, 0.42], ['naughty', 30, 0.4]], [['coal', 60, 0.2], ['santa', 16, 1], ['robin', 14, 1]],
      [['king', 1, 1], ['yeti', 2, 12], ['santa', 14, 1.4], ['naughty', 36, 0.5], ['copter', 20, 0.8]]],
    say: { 1: ['krampus', "You walked through a blizzard for a piece of PAPER?"], 6: ['robin', "I'm back! Did you miss me? Rhetorical!"], 8: ['burnie', "Sorry, Bo. The ink makes me do it!"], 12: ['notsanta', "It is I! A different regular Santa!"], 15: ['krampus', "Then I will cross you off MYSELF!"] },
    intro: [
      ['krampus', "So. The loud one, the cold one, the pointy one and the toaster."],
      ['robot', "I am not a toaster. I have a toaster."],
      ['mouthy', "Give back the Nice List, Krampus! All of our friends are on it!"],
      ['krampus', "Friends. Hmph. I have a pen, a castle, and every naughty elf there is. What do you have?"],
      ['mouthy', "Snowballs. And a really, really big mouth."],
      ['bowregard', "And each other."],
      ['brrrnard', "And soup."] ],
    outro: [
      ['krampus', "Take it. Take your list. I'm tired."],
      ['mouthy', "Hang on. There's a name crossed off at the very top. It's really old. It says... Krampus?"],
      ['krampus', "I was little. I broke one ornament. They crossed me off, and nobody ever checked it twice."],
      ['bowregard', "Well, that ain't right."],
      ['mouthy', "Robot, hand me the pen. K... R... A... how many U's?"],
      ['krampus', "One. ...What are you doing?"],
      ['mouthy', "Checking it twice. There! You're back on. Burnie, 5001, Robin, all three of you Santas, even YOU, Badmouthy. Everybody gets a second chance."],
      ['badmouthy', "Ugh. Fine. But I'm still not sharing my cocoa."],
      ['brrrnard', "There's soup."],
      ['mouthy', "MERRY CHRISTMAS, EVERYBODY! Hey, did I ever tell you about the time I saved Christmas?"],
      ['robot', "Yes. It was today."] ] }
];
// who can speak: name on the box, portrait, side of the screen, colour, voice (pitch, wave shape)
const CAST = {
  mouthy: ['Mouthy', 'l', '#6fe06a', 520, 'square'], robot: ['Elf Robot 5000', 'l', '#9be7c0', 210, 'square'], brrrnard: ['Brrrnard', 'l', '#9fd8ff', 170, 'triangle'], bowregard: ['Bowregard', 'l', '#ff9d8a', 300, 'triangle'],
  badmouthy: ['Badmouthy', 'r', '#c79bff', 440, 'sawtooth'], burnie: ['Burnie', 'r', '#ffae5c', 260, 'sawtooth'], robin: ['Robin Presents', 'r', '#ffd34d', 600, 'triangle'], notsanta: ['Not Santa', 'r', '#ff8d8d', 360, 'square'],
  robot5001: ['Elf Robot 5001', 'r', '#c79bff', 240, 'square'], yeti: ['Yeti Rider', 'r', '#9fd8ff', 480, 'sawtooth'], krampus: ['Krampus', 'r', '#ff7b7b', 90, 'sawtooth']
};
