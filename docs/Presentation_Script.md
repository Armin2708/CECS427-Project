# The Telephone Game, but with AI

**Presenter:** Armin Rad | **Course:** CECS 427, Dynamic Networks | **Slides:** `docs/Presentation_Slides.pptx`

Lines in **[brackets]** are cues, don't read them out. You don't have to say this word for word. If you'd say something differently, say it your way. At a normal talking speed it runs about 18 minutes.

## Slide 1 (0:00): The telephone game

**[The video starts by itself. Talk while it plays.]**

Hey, I'm Armin. So, you've probably played the telephone game before, right?

Everybody sits in a line. The first kid whispers something to the kid next to them, and they whisper it to the next kid, and it just keeps going until the end.

So here, the first kid says "meet me at the park after lunch." Okay, pretty simple.

The second kid gets it right. But then the third kid hears it wrong. They think they heard "shark" instead of "park."

And now the next kid has no idea that's wrong. They just pass on what they heard, and it gets a little worse.

And by the end, you've got "the shark ate my lunch."

And nobody was trying to mess it up. One kid heard it wrong, and everybody after that was working with the wrong message.

## Slide 2 (0:56): What if the players were AI?

So now imagine it's not kids. It's a bunch of AI programs passing info to each other. And you're the person at the end of the line who has to trust it.

That's what this project is about.

## Slide 3 (1:13): One misread study can reach the user's screen

Let me give you a real example. I'm working on an app called AuraScan. You scan a product, like a snack or a lotion, and it tells you what's in it and what the research says about it.

It looks like one app, but in the background there are a bunch of steps, and each one has its own job. I'm going to call each one an agent.

So one agent looks up studies. The next one writes a summary. The next one saves it. Then one gives it a grade, and then it shows up on your screen.

So it's basically the telephone game.

Now let's say that first agent reads a study wrong. It says some ingredient is bad for you, and it's actually fine. Well, the next agent doesn't know that. It just writes the summary. Then it gets saved, then it gets graded, and now you're in the store looking at a warning that isn't true.

When AI gets something wrong like that, people call it a hallucination. And here, that one bad answer keeps getting passed along.

## Slide 4 (2:27): One wrong claim. One fact-checker. Where does it go?

So how do you fix that?

You could just check everything at every step. But checking takes time and it costs money.

So let's say you can only check one step. You get one fact-checker, and you can put it on any agent you want. Whatever agent you pick, it won't pass on the wrong info.

Where would you put it?

**[Pause.]**

Think about it for a second, because the first answer I'd go with doesn't work at all.

## Slide 5 (3:01): Three questions

So I'm going to go through three things.

One, how does a mistake like this spread? Two, where should you put the fact-checker? And three, what happens if the mistake starts somewhere else? That last one kind of messes everything up.

## Slide 6 (3:18): AuraScan is the case study. AgentNet is the app.

Real quick, there are two names here. AuraScan is just my example. AgentNet is the actual program for this class.

AgentNet is written in Python. You give it a file that says which agent reads from which. Then you tell it which agent makes the mistake, and how many fact-checkers you have.

Then it runs the whole thing step by step and shows you who ended up with the wrong info.

## Slide 7 (3:48): 12 agents, 29 arrows

Okay, so this is what the example looks like as a network. This is a simple version of my app, not the exact real thing.

Each circle is an agent, and there are 12 of them. Each arrow shows where the info goes, and there are 29 of those. In class we call this a directed graph. That just means the arrows go one way.

**[Point to the left.]** On the left is where info comes in. It scans the label, splits up the ingredients, and then three agents go look stuff up.

**[Point to the middle.]** In the middle, these three send stuff back and forth to each other. That's the saved research, the grade, and what it does to your body.

**[Point to the right.]** And on the right is what people actually see. So the personal advice, the product page, and the articles.

In class we called this shape a bow-tie.

Now here's one thing that's different from the telephone game. In the game, you only hear from one person. But here, one agent might be reading from three or four others. So what happens if one of them is wrong and the rest are right?

## Slide 8 (5:04): Agents believe what enough sources repeat

Think about a group chat. One friend texts, "hey, class is cancelled tomorrow." You're probably like, okay, maybe, I don't know.

But then another friend says the same thing. Now you kind of believe it.

So everybody has a point where they go, okay, fine, I believe it. In this project, that point is a number called q. It's just how hard it is to convince you.

If q is 0.5, you need half your sources to say it. If q is 0.25, you only need one out of four.

The formula up here is from the coordination games we did in class. The a is what you get for going along with the claim, and the b is what you get for not going along. But all you really need is this: low q means you believe stuff easily, high q means you don't.

## Slide 9 (6:03): One agent decides

**[The video starts by itself. Something changes about every four seconds.]**

So let's watch one agent do this. This is the one that writes the summary. It reads from four other agents, and q is 0.5, so it needs half of them.

Right now, everybody's fine.

Okay, now one of them is wrong. That's one out of four. That's not enough, so nothing happens.

Now a second one is wrong. That's two out of four, so that's half. And it flips.

So now this agent is wrong too, and it's going to pass that on to whoever reads from it.

The other two don't really matter. It already flipped.

## Slide 10 (6:43): The whole simulation is one loop

And that's pretty much the whole program. It just does that over and over.

It looks at every agent that's still right. It counts how many of its sources are wrong. If that's enough to reach q, that agent becomes wrong too. And then it does it again, until nothing changes anymore.

In class this is called a linear threshold cascade. A cascade is basically a chain reaction, like dominoes.

So that's how it works. Let's actually run it.

## Slide 11 (7:16): Demo 1, no fact-checker

**[The terminal video starts by itself.]**

Okay, so this is the program running. I'm giving it the AuraScan file. The agent that reads the studies is called LitRetriever, and I'm saying that's the one that got it wrong. I set q to 0.25, so everybody here believes stuff pretty easily. And there's no fact-checker yet.

Each line here is one step. So first it's just that one agent. Then one more. Then one more. It doesn't look that bad so far.

But then look at step four. Three of them go wrong at the same time.

And at the end, 8 out of 12 agents have the wrong info. And that's from one mistake.

## Slide 12 (8:01): Watching it spread

**[The video starts by itself.]**

Here's the same thing, but you can actually see it. The dark red one is where the mistake starts.

So first it goes to the summary. That one reads from four agents, and since q is 0.25, one bad one is enough.

Then it gets saved. Then the grade is wrong. And look at how many arrows are coming out of the grade.

**[Wait for the three to turn red.]**

Yeah, so there it goes. The body effects, the personal advice, and the product page, all at once.

And then the articles.

So that took five steps. And the shortest path from the first agent to the last one is also five arrows.

Also, look at these four on the left. They're totally fine. That's because they don't read from anybody who's wrong. The mistake can only go the way the arrows go. That's about to matter.

## Slide 13 (8:59): The sensible guess

Okay, so back to the question. We get one fact-checker. Where do we put it?

I think the normal guess is, put it on the agent that the most other agents read from. That's called a hub. It's like the popular kid at school. If the popular kid doesn't spread the rumor, then the rumor probably dies, right?

In our network, that's IngredientParser. It has six arrows coming out, which is the most out of anybody. In class we'd say it has the highest out-degree.

So take a guess. We had 8 agents go wrong before. If we protect this one, how many do we save?

**[Pause for two seconds.]**

## Slide 14 (9:44): Demo 2, guard the hub

**[The terminal video starts by itself.]**

So it's the same mistake and the same network. The only thing I changed is I told it to protect the biggest hub. And you can see right here, it picked IngredientParser.

And this is looking kind of familiar.

And it's 8 out of 12 again.

**[Pause.]**

So we didn't save anybody. We used our one fact-checker and nothing changed.

## Slide 15 (10:11): Why the hub did nothing

**[The video starts by itself.]**

Here they are next to each other. On the left there's no fact-checker. On the right, the blue one is protected. See if you can spot a difference.

There isn't one. The mistake starts here, and the blue one is back here, before it. So the wrong info never even goes through it.

It's like if there's a fire in the kitchen, and you put the firefighter outside by the mailbox. There's nothing wrong with the firefighter. They're just in the wrong spot.

## Slide 16 (10:45): Demo 3, guard the middle

**[The terminal video starts by itself.]**

So let's try something else. Instead of asking who has the most connections, let's ask who's in the middle of everything.

Think about a bridge in a city. Maybe it's not the biggest road, but everybody has to drive over it to get to the other side. In class that's called betweenness. It's how often you're on the shortest path between other people.

So I tell the program to use that, and now it picks a different agent. It picks GradeEngine, the one that does the grade.

And look, this time it stops. It's only 3 out of 12.

## Slide 17 (11:26): The shield works

**[The video starts by itself.]**

Here's that one next to the first one. At the start they look the same.

But now watch the blue one.

**[Wait for the left side to spread.]**

On the left, it goes everywhere. On the right, it gets to the blue one and it just stops. So the product page is fine, the personal advice is fine, and the articles are fine.

And we still only used one fact-checker. All we did was move it, and we went from 8 down to 3.

So that's the answer, right? Put it in the middle.

**[Pause.]**

## Slide 18 (12:05): What if a different source is wrong?

Well, not really.

Because every time I ran this, the mistake started in the same place. And in real life you don't get to pick who messes up.

So let's leave the fact-checker where it is, since that worked, and just start the mistake somewhere else.

## Slide 19 (12:24): Demo 4, same guard, different mistake

**[The terminal video starts by itself.]**

So now the one that's wrong is RegRetriever. That's the agent that looks up what the government regulators say. It's pretty similar to the last one, it just looks in a different place.

And GradeEngine is still protected, you can see it right there.

And we get 7 out of 12. And it only took two steps this time.

So the thing that just worked doesn't work anymore.

## Slide 20 (12:53): Going around the shield

**[The video starts by itself.]**

Let's look at it. This one goes fast.

First step, three of them go wrong right away. Second step, three more.

And look at the blue one. It's still fine. The fact-checker did its job. The wrong info just went around it.

**[Let the last picture sit.]**

## Slide 21 (13:14): The side door

So here's how that happened. Look at the red arrows.

RegRetriever doesn't only send its info to the grade. It also sends it straight to the body effects, and straight to the articles. And from the body effects, it gets to the personal advice and the product page.

So it's like we locked the front door, but the side door was open.

And the first agent, the one that reads studies, only has one arrow coming out. It didn't have a side door. That's why it looked like we had it all figured out before.

## Slide 22 (13:53): The best guard depends on where the error starts

So here's everything together. Lower is better.

The red bars are the first mistake. With no fact-checker it's 8. With the hub it's still 8. PageRank, which is what Google started with, picks the very last agent, so it only saves that one. And betweenness gets it down to 3.

The gray bars are the second mistake. And nothing really works. You can put the one fact-checker on any of the other 11 agents, and you still get at least 7.

I also ran it 24 times with the mistake starting in random spots. Betweenness still did better than the hub, but not by a lot. It was about 43 percent of the agents going wrong, compared to 49.

So putting it in the middle is a good choice. It just doesn't work every time.

## Slide 23 (14:49): Two guards

So what if we get two fact-checkers? Then we can cover the side door too.

If we protect GradeEngine, and also OrganMapper, which is the body effects one, it goes from 7 down to 4. So now the product page is fine, and the personal advice is fine.

The articles are still wrong, because they read straight from RegRetriever. So it's not perfect, but at least we can see exactly why.

## Slide 24 (15:18): Two wider tests

Here are two more tests, really quick.

On the left, these are random networks with 200 agents. I kept raising q, so they get harder and harder to convince. And around 0.3, it just drops. It goes from a lot of agents being wrong to almost none.

On the right, I tried 20 reviewers instead of one. If they can see what everybody else said, they start copying each other. It's like when you pick a restaurant because there's a line outside. In class that's called an information cascade. That group got it right 70 percent of the time. But when they couldn't see each other's answers, they got it right 81 percent of the time. And it's the same reviewers.

## Slide 25 (16:08): What I tested, and what's missing

So how much should you trust this? The program has 22 tests and they all pass. Some of those are examples straight from lecture.

But it's still a simple model. An agent is either totally right or totally wrong, and real AI can be somewhere in between. Also, nobody ever catches their own mistake and fixes it. And the network is a simpler version of my real app.

If I kept working on this, I'd make some sources count more than others, because a government agency should probably count more than one random study. I'd let agents fix their mistakes, and I'd use real data to pick q.

## Slide 26 (16:52): Check which way the arrows point

So, going back to the telephone game. If you could put one really good listener in that line, it wouldn't matter if they're the most popular kid. If they're sitting before the kid who messes up, they can't help. You want them after that kid, and before the end of the line.

And it's the same thing with these AI agents. When something goes wrong, it's easy to just look at the biggest one and protect that. But first, look at which way the arrows go, and check if there's a way around.

That's my project. Thanks for watching.
