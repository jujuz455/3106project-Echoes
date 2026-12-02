import json, sys, collections

src, out = sys.argv[1], sys.argv[2]

DROP = {
 "g_boethius_9", "g_confucius_1", "g_confucius_3", "g_confucius_7",
 "g_emerson_1", "g_emerson_7", "g_emerson_9", "g_epictetus_10",
 "g_freud_8", "g_freud_9", "g_freud_10", "g_hume_1", "g_hume_4", "g_hume_9",
 "g_jung_2", "g_jung_4", "g_jung_8", "g_jung_9", "g_kant_2",
 "g_kierkegaard_1", "g_kierkegaard_2", "g_kierkegaard_3", "g_laozi_5",
 "g_lucretius_0", "g_lucretius_5", "g_mill_3", "g_mill_9", "g_montaigne_4",
 "g_pascal_0", "g_rousseau_5", "g_rousseau_7", "g_rousseau_10",
 "g_schopenhauer_9", "g_seneca_7", "g_socrates_plato_1", "g_socrates_plato_3",
 "g_socrates_plato_8", "g_spinoza_5", "g_spinoza_9", "g_william_james_6",
}

REWRITE = {
 "g_aristotle_3": "Being generous means giving the right amount to the right people, not being stingy but not throwing money around either.",
 "g_aristotle_4": "Real friendships take a long time to build, because you have to actually see someone's character over time.",
 "g_aristotle_6": "Anyone can get angry, but being angry at the right person, for the right reason, and to the right degree is really hard.",
 "g_augustine_0": "When we both see that something is true, it's not my truth or yours, it's just there for both of us.",
 "g_augustine_2": "The past is gone and the future isn't here yet, so I honestly don't know in what sense time exists at all.",
 "g_augustine_4": "Asking what God was doing before he made the world doesn't make sense to me, since there was no 'before' without time.",
 "g_boethius_0": "Even when bad things happen, I trust there's a bigger plan and it all works toward something good in the end.",
 "g_boethius_1": "It's a mistake to assume God knows things the same way we do; our way of understanding is just more limited.",
 "g_boethius_2": "The more I stay grounded in my own mind, the less I feel pushed around by luck and circumstance.",
 "g_boethius_4": "Sometimes it feels like no matter what I decide, it was always going to turn out that way.",
 "g_confucius_4": "I talk a lot about doing the right thing, but honestly I'm not sure I actually live up to it.",
 "g_epictetus_4": "Before I commit to something big like a marathon, I should be honest about what it really takes and whether I'm up for it.",
 "g_epictetus_6": "When someone criticizes me, I don't get defensive; I just think, well, they don't even know half my flaws.",
 "g_epictetus_7": "Someone can be totally free on paper and still be a slave to their cravings and fears.",
 "g_epicurus_0": "I'd rather make a smart decision that turns out badly than get lucky with a dumb one.",
 "g_epicurus_7": "I don't think feelings can exist without a body; once the body is gone there's nothing left to feel anything.",
 "g_epicurus_10": "Physical pain only lasts so long, but worry and fear in my head can drag on forever.",
 "g_freud_5": "It feels like everyone is torn between wanting to connect with others and some darker urge to destroy.",
 "g_hume_5": "When I call something wrong, I don't think I'm seeing a fact out there; it's really about how it makes me feel.",
 "g_kant_1": "When I'm tempted to make an exception for myself, I ask what would happen if everyone did the same thing.",
 "g_kant_10": "You don't need a philosophy degree to know what's right; deep down most people already know what they owe others.",
 "g_laozi_9": "Everyone around me seems so busy and sure of what they want, and I'm just kind of drifting, and honestly I'm okay with that.",
 "g_lucretius_1": "Why be scared of death? Once I'm dead there's no 'me' left to experience anything bad.",
 "g_mill_5": "It's unfair to punish someone for something that only hurts themselves.",
 "g_nietzsche_3": "Deciding something isn't just a thought; it's like I'm giving myself an order and then obeying it.",
 "g_pascal_2": "If there's even a small chance of something infinitely good, it seems crazy not to bet on it.",
 "g_pascal_5": "Faith isn't against reason, but there are things reason alone just can't get me to.",
 "g_schopenhauer_2": "I'd rather have a quiet life with no big pains than chase big highs that always come with big lows.",
 "g_spinoza_1": "I don't think God made the world for any purpose; things just follow from the way reality is.",
}

ADD_GOLD = {
 "g_augustine_5": ["william_james"], "g_augustine_10": ["boethius"],
 "g_boethius_0": ["marcus_aurelius"], "g_boethius_10": ["socrates_plato"],
 "g_buddha_7": ["epicurus"], "g_buddha_9": ["schopenhauer"],
 "g_emerson_10": ["william_james"],
 "g_epictetus_0": ["marcus_aurelius"], "g_epictetus_1": ["marcus_aurelius"],
 "g_epictetus_2": ["marcus_aurelius"],
 "g_epicurus_2": ["lucretius"], "g_epicurus_4": ["lucretius"],
 "g_epicurus_7": ["lucretius"], "g_epicurus_9": ["lucretius"],
 "g_freud_6": ["jung"], "g_jung_6": ["emerson"],
 "g_kierkegaard_0": ["pascal"], "g_kierkegaard_4": ["schopenhauer"],
 "g_laozi_0": ["zhuangzi"], "g_laozi_10": ["epicurus"],
 "g_lucretius_1": ["epicurus"], "g_lucretius_4": ["epicurus"],
 "g_lucretius_8": ["epicurus"], "g_lucretius_10": ["epicurus"],
 "g_marcus_aurelius_0": ["epictetus"], "g_marcus_aurelius_4": ["epictetus"],
 "g_mill_4": ["epicurus"], "g_montaigne_0": ["lucretius"],
 "g_pascal_10": ["zhuangzi"], "g_schopenhauer_2": ["epicurus"],
 "g_seneca_8": ["epictetus"], "g_seneca_10": ["epictetus"],
 "g_william_james_10": ["boethius"],
 "g_zhuangzi_0": ["laozi"], "g_zhuangzi_6": ["marcus_aurelius"],
 "g_zhuangzi_9": ["pascal"],
}

MANUAL = [
 ("aristotle", "I used to hate going to the gym, but after doing it every day for months it just feels like part of who I am now."),
 ("aristotle", "Having a few close friends who push me to be better matters more to me than having a ton of people to hang out with."),
 ("augustine", "I keep saying I'll stop procrastinating tomorrow, and then tomorrow comes and I say it again."),
 ("augustine", "When I try to explain what time actually is, I realize I have no idea, even though I use the word every day."),
 ("boethius", "I lost the internship I really wanted, and I'm trying to remember that luck was never really mine to begin with."),
 ("boethius", "Money and status come and go so fast that it seems dumb to build my happiness on them."),
 ("buddha", "Every time I get the thing I wanted, the excitement fades in a week and I'm already wanting the next thing."),
 ("buddha", "Holding a grudge against my roommate is like drinking poison and expecting her to get sick."),
 ("confucius", "I try to treat my parents with real respect, not just do what they say while rolling my eyes."),
 ("confucius", "When I'm in a group project, I think the best way to lead is to just do my own part well and set an example."),
 ("emerson", "I'm tired of picking my courses based on what everyone else thinks looks good on a resume."),
 ("emerson", "A walk in the woods clears my head better than any self-help book I've read."),
 ("epictetus", "I can't control whether the recruiter calls back, so I'm just going to focus on doing my best in the interview."),
 ("epictetus", "Traffic made me late again, and getting mad at it is pointless since I can only control how I react."),
 ("epicurus", "Honestly, a good dinner with friends and no stress is all I really need to be happy."),
 ("epicurus", "I stopped chasing expensive stuff once I realized most of what I wanted wasn't actually necessary."),
 ("freud", "I keep dreaming about failing exams, and I wonder if it's my brain working through some stress I won't admit to."),
 ("freud", "I said my ex's name instead of my friend's by accident, and now I'm wondering what that slip really meant."),
 ("hume", "Just because the sun has risen every day doesn't actually prove it will rise tomorrow, we're just used to it."),
 ("hume", "I don't think logic alone ever makes me do anything; it's what I want or care about that actually moves me."),
 ("jung", "The things that annoy me most in other people are probably things I don't want to see in myself."),
 ("jung", "I keep having the same kind of dream over and over, and it feels like it's trying to tell me something."),
 ("kant", "Even if lying would get me out of trouble, I can't do it, because then I'd be treating the other person like a tool."),
 ("kant", "I don't think helping someone counts as much if I only did it to look good."),
 ("kierkegaard", "Choosing my major felt terrifying because no amount of research could make the choice for me; I just had to jump."),
 ("kierkegaard", "Going along with the crowd is easy, but I feel like I lose myself when I don't make my own choices."),
 ("laozi", "The harder I try to force a solution to a bug, the worse it gets; when I step back, the answer usually shows up."),
 ("laozi", "Water seems weak, but it can wear down stone, and I think being soft can be strong like that too."),
 ("lucretius", "Everything is just atoms coming together and falling apart, so there's no reason to fear the gods or death."),
 ("lucretius", "I think a lot of religious fear comes from people not understanding how nature actually works."),
 ("marcus_aurelius", "When I wake up and don't want to get out of bed, I remind myself I have work to do like everyone else."),
 ("marcus_aurelius", "People are going to be rude today, and I should expect it instead of letting it ruin my mood."),
 ("mill", "I think the right choice is usually the one that makes the most people happy overall."),
 ("mill", "Even if an opinion seems totally wrong to me, banning it is a bad idea because we might learn something from arguing with it."),
 ("montaigne", "The more I learn about myself, the more I realize how inconsistent I am from one day to the next."),
 ("montaigne", "I can't really say I know anything for sure, and I'm kind of fine with that."),
 ("nietzsche", "What doesn't kill me really does make me stronger, at least that's how I got through last semester."),
 ("nietzsche", "I don't want to just follow the morals I was raised with; I want to figure out my own values."),
 ("pascal", "I scroll on my phone for hours just so I don't have to sit alone with my own thoughts."),
 ("pascal", "Sometimes my heart is sure about something that my head can't explain."),
 ("rousseau", "I feel like people were happier and more honest before everyone started comparing themselves online."),
 ("rousseau", "Laws only feel legitimate to me when the people living under them actually had a say."),
 ("schopenhauer", "Life just swings between wanting things and being bored once I get them."),
 ("schopenhauer", "I enjoy my own company more than most parties, and I think that's actually a strength."),
 ("seneca", "I waste so much time scrolling and then complain that life is short, but really I'm just not using it well."),
 ("seneca", "I try to imagine losing what I have now and then, so I appreciate it more and fear it less."),
 ("socrates_plato", "The more I learn in university, the more I realize how little I actually know."),
 ("socrates_plato", "I'd rather be treated unfairly than be the one who treats someone else unfairly."),
 ("spinoza", "Once I understand why someone acted the way they did, it's hard to stay angry at them."),
 ("spinoza", "I think God and nature are basically the same thing, not some person watching from the clouds."),
 ("william_james", "I decided to believe I could pass the course, and that belief actually helped me study hard enough to pass."),
 ("william_james", "If an idea makes a real difference in how I live, that's what makes it true for me."),
 ("zhuangzi", "A tree that's useless for timber gets left alone to grow old, so maybe being 'useless' isn't so bad."),
 ("zhuangzi", "Who's to say my way of seeing things is right and yours is wrong? Maybe we're both just looking from different spots."),
 # multi-gold
 ("epictetus", "I only stress about what I can actually change and let the rest go."),
 ("buddha", "Wanting things to stay the same forever is what makes losing them hurt so much."),
]
MULTI = {  # extra gold for some manual items, by index
 54: ["marcus_aurelius", "seneca"],
 55: ["schopenhauer"],
 7: ["seneca"],
 14: ["lucretius"],
 28: ["epicurus"],
 39: ["kierkegaard"],
 45: ["epictetus", "marcus_aurelius"],
}

rows = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
outrows, stats = [], collections.Counter()
for r in rows:
    rid = r["id"]
    if rid in DROP:
        stats["dropped"] += 1
        continue
    changes = []
    if rid in REWRITE:
        r["orig_query"] = r["query"]
        r["query"] = REWRITE[rid]
        r["word_overlap"] = None  # stale after rewrite
        changes.append("rewritten")
        stats["rewritten"] += 1
    if rid in ADD_GOLD:
        r["gold"] = r["gold"] + [g for g in ADD_GOLD[rid] if g not in r["gold"]]
        changes.append("gold_expanded")
        stats["gold_expanded"] += 1
    r["reviewed"] = True
    r["review"] = changes or ["kept"]
    outrows.append(r)

counter = collections.Counter()
for i, (t, q) in enumerate(MANUAL):
    gold = [t] + MULTI.get(i, [])
    rid = f"m_{t}_{counter[t]}"
    counter[t] += 1
    outrows.append({"id": rid, "query": q, "gold": gold, "source": "manual",
                    "passage_id": None, "word_overlap": None,
                    "reviewed": True, "review": ["manual"]})
    stats["manual"] += 1

# sanity
ids = [r["id"] for r in outrows]
assert len(ids) == len(set(ids))
assert set(DROP) | set(REWRITE) | set(ADD_GOLD) <= {r["id"] for r in rows}
assert not (set(DROP) & (set(REWRITE) | set(ADD_GOLD)))
labels = {g for r in rows for g in r["gold"]}
assert all(g in labels for r in outrows for g in r["gold"])

with open(out, "w", encoding="utf-8") as f:
    for r in outrows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

per = collections.Counter(r["gold"][0] for r in outrows)
print(dict(stats), "total", len(outrows), "multi-gold", sum(len(r["gold"]) > 1 for r in outrows))
print("per-thinker min/max", min(per.values()), max(per.values()))