# Example cases (test split, tuned config)

Candidates picked automatically from `results/eval_testset_test.json`; choose the ones to show in the report. Passages are cut to 60 words.

## A. Good matches (correct thinker ranked #1)
*80 such cases in the test split.*

**“I used to hate going to the gym, but after doing it every day for months it just feels like part of who I am now.”**  
`m_aristotle_0` · source: manual · gold: Aristotle · gold rank: **1**  
Top 5: Aristotle, Epictetus, Friedrich Nietzsche, Michel de Montaigne, John Stuart Mill  
Rewritten query: *Habituation, accustomedness, the tyranny of custom, the ease of habit, the tranquillity of mind that comes from regular exercise, the diminution of aversion, the growth of indifference, the subjugation of the passions, the cultivation of bodily discipline.*

> #1 Aristotle, *Nicomachean Ethics*: of health and strength (since for the illustration of things which cannot be seen we must use those that can), for excessive training impairs the strength as well as deficient: meat and drink, in like manner, in too great or too small quantities, impair the health: while in due proportion they cause, increase, and preserve it. Thus it is therefore …

**“Having a few close friends who push me to be better matters more to me than having a ton of people to hang out with.”**  
`m_aristotle_1` · source: manual · gold: Aristotle · gold rank: **1**  
Top 5: Aristotle, Michel de Montaigne, Ralph Waldo Emerson, Friedrich Nietzsche, Confucius  
Rewritten query: *Intimate companionship, cultivation of virtue, select friendships, the company of the wise, the avoidance of the multitude, the pursuit of excellence, the tranquillity of mind, the cultivation of one's own character, the importance of few but genuine relationships.*

> #1 Aristotle, *Nicomachean Ethics*: excessive Friendship which implies but one object: and all strong emotions must be limited in the number towards whom they are felt. And if we look to facts this seems to be so: for not many at a time become friends in the way of companionship, all the famous Friendships of the kind are between two persons: whereas they who …

**“When I try to explain what time actually is, I realize I have no idea, even though I use the word every day.”**  
`m_augustine_1` · source: manual · gold: Augustine of Hippo · gold rank: **1**  
Top 5: Augustine of Hippo, Arthur Schopenhauer, Baruch Spinoza, Friedrich Nietzsche, Epicurus  
Rewritten query: *The nature of time, the limits of human understanding, the ubiquity of ignorance, the misuse of familiar terms, the impermanence of knowledge, the futility of conceptual grasp, the elusiveness of reality, the darkness of the unknown, the opacity of the human mind.*

> #1 Augustine of Hippo, *Confessions*: Thou beget The Coeternal, to whom Thou saidst, This day have I begotten Thee. Thou hast made all things; and before all times Thou art: neither in any time was time not. At no time then hadst Thou not made any thing, because time itself Thou madest. And no times are coeternal with Thee, because Thou abidest; but if they …

## B. A Stoic and the Buddha come up together
*2 such cases in the test split.*

**“I've learned that holding onto anger and pride only leads to suffering, and that kindness and generosity bring peace.”**  
`g_buddha_4` · source: llm_draft · gold: The Buddha (Siddhartha Gautama) · gold rank: **1**  
Top 5: The Buddha (Siddhartha Gautama), Seneca, Friedrich Nietzsche, Baruch Spinoza, Aristotle  
Rewritten query: *Cherishing resentment, cultivating haughtiness, begets perturbation; embracing benevolence, practicing liberality, procures serenity, tranquillity of mind, and freedom from perturbation.*

> #1 The Buddha (Siddhartha Gautama), *Dhammapada*: 221. Let a man leave anger, let him forsake pride, let him overcome all bondage! No sufferings befall the man who is not attached to name and form, and who calls nothing his own. 222. He who holds back rising anger like a rolling chariot, him I call a real driver; other people are but holding the reins. 223. Let …

**“I've learned that being lazy and idle holds me back from achieving my goals and finding inner peace.”**  
`g_buddha_10` · source: llm_draft · gold: The Buddha (Siddhartha Gautama) · gold rank: **4**  
Top 5: Seneca, Epictetus, Michel de Montaigne, The Buddha (Siddhartha Gautama), Friedrich Nietzsche  
Rewritten query: *Indolence, sloth, hindrance to virtue, tranquillity of mind, self-control, moderation, temperance, cultivation of industry, renunciation of idle desires.*

> #1 Seneca, *Minor Dialogues*: of mind of those who loathe their idleness, complain that they have nothing to do, and view the progress of others with the bitterest jealousy: for an unhappy sloth favours the growth of envy, and men who cannot succeed themselves wish every one else to be ruined. This dislike of other men’s progress and despair of one’s own produces a …

## C. Rewriting bridges old-translation wording
*5 such cases in the test split.*

**“I used to hate going to the gym, but after doing it every day for months it just feels like part of who I am now.”**  
`m_aristotle_0` · source: manual · gold: Aristotle · gold rank: **1**  
Top 5: Aristotle, Epictetus, Friedrich Nietzsche, Michel de Montaigne, John Stuart Mill  
Without rewriting the gold rank was **9** (top 3: Friedrich Nietzsche, Sigmund Freud, Epictetus)  
Rewritten query: *Habituation, accustomedness, the tyranny of custom, the ease of habit, the tranquillity of mind that comes from regular exercise, the diminution of aversion, the growth of indifference, the subjugation of the passions, the cultivation of bodily discipline.*

> #1 Aristotle, *Nicomachean Ethics*: of health and strength (since for the illustration of things which cannot be seen we must use those that can), for excessive training impairs the strength as well as deficient: meat and drink, in like manner, in too great or too small quantities, impair the health: while in due proportion they cause, increase, and preserve it. Thus it is therefore …

**“When I'm in a group project, I think the best way to lead is to just do my own part well and set an example.”**  
`m_confucius_1` · source: manual · gold: Confucius · gold rank: **1**  
Top 5: Confucius, Aristotle, Seneca, Epictetus, Michel de Montaigne  
Without rewriting the gold rank was **22** (top 3: Epictetus, William James, John Stuart Mill)  
Rewritten query: *Excellence in one's station, modest leadership, avoiding vainglory, contentment with one's own duties, setting a virtuous example, humility in authority, the efficacy of quiet industry, avoiding the tumult of others.*

> #1 Confucius, *Analects*: CHAP. I. The Master said, 'It is virtuous manners which constitute the excellence of a neighborhood. If a man in selecting a residence, do not fix on one where such prevail, how can he be wise?' CHAP. II. The Master said, 'Those who are without virtue cannot abide long either in a condition of poverty and hardship, or in a …

**“Even when bad things happen, I trust there's a bigger plan and it all works toward something good in the end.”**  
`g_boethius_0` · source: llm_draft · gold: Boethius, Marcus Aurelius · gold rank: **1**  
Top 5: Boethius, Friedrich Nietzsche, Ralph Waldo Emerson, William James, Immanuel Kant  
Without rewriting the gold rank was **6** (top 3: Arthur Schopenhauer, Aristotle, Ralph Waldo Emerson)  
Rewritten query: *Divine providence, the unfolding of fate, the harmony of opposites, the balance of fortune, the tranquillity of mind, the acceptance of what is not in our power, the trust in a higher order, the conviction of ultimate good.*

> #1 Boethius, *The Consolation of Philosophy*: that, by the will of Him of whose realm we are speaking, the good are always strong, the bad always weak and impotent; that vices never go unpunished, nor virtues unrewarded; that good fortune ever befalls the good, and ill fortune the bad, and much more of the sort, which shall hush thy murmurings, and stablish thee in the strong …

## D. Misses (gold thinker not in the top 5)
*20 such cases in the test split.*

**“I lost the internship I really wanted, and I'm trying to remember that luck was never really mine to begin with.”**  
`m_boethius_0` · source: manual · gold: Boethius · gold rank: **7**  
Top 5: Arthur Schopenhauer, Seneca, Blaise Pascal, Michel de Montaigne, Ralph Waldo Emerson  
Rewritten query: *Fortune's fleeting nature, things beyond our control, the vicissitudes of life, the transience of earthly success, the impermanence of human endeavors, the illusion of possession, the capriciousness of fate, the tranquillity of mind that comes from detachment, the recognition of our own powerlessness.*

> #1 Arthur Schopenhauer, *Counsels and Maxims*: and despondency of the present by speculating upon our chances of success in the future; a process which leads us to invent a great many chimerical hopes. Every one of them contains the germ of illusion, and disappointment is inevitable when our hopes are shattered by the hard facts of life. It is less hurtful to take the chances of …

> Best gold passage (position 10 of 50 retrieved), *The Consolation of Philosophy*: adversity. And ye who have taken your stand on virtue's steep ascent, it is not for you to be dissolved in delights or enfeebled by pleasure; ye close in conflict--yea, in conflict most sharp--with all fortune's vicissitudes, lest ye suffer foul fortune to overwhelm or fair fortune to corrupt you. Hold the mean with all your strength. Whatever falls short …

**“Every time I get the thing I wanted, the excitement fades in a week and I'm already wanting the next thing.”**  
`m_buddha_0` · source: manual · gold: The Buddha (Siddhartha Gautama) · gold rank: **33**  
Top 5: Arthur Schopenhauer, Søren Kierkegaard, David Hume, John Stuart Mill, Aristotle  
Rewritten query: *Ephemeral satisfaction, fleeting pleasure, insatiable desires, the transience of worldly delights, the tyranny of novelty, the inconstancy of human fancy, the instability of the passions, the pursuit of transitory felicity.*

> #1 Arthur Schopenhauer, *Counsels and Maxims*: more mistaken path to happiness than worldliness, revelry, high life: for the whole object of it is to transform our miserable existence into a succession of joys, delights and pleasures,--a process which cannot fail to result in disappointment and delusion; on a par, in this respect, with its obligato accompaniment, the interchange of lies. All society necessarily involves, as the …

> No passage by The Buddha (Siddhartha Gautama) in the 50 retrieved passages.

**“I'm tired of picking my courses based on what everyone else thinks looks good on a resume.”**  
`m_emerson_0` · source: manual · gold: Ralph Waldo Emerson · gold rank: **7**  
Top 5: John Stuart Mill, Arthur Schopenhauer, David Hume, William James, Carl Jung  
Rewritten query: *External validation, conformity to societal expectations, the tyranny of appearances, the pursuit of external approbation, the fleeting nature of worldly esteem, the tranquillity of mind untroubled by the opinions of others, the cultivation of inner virtue, the distinction between things in our power and those beyond our control.*

> #1 John Stuart Mill, *Utilitarianism*: not opposing himself to what they really wish for, namely, their own good, but is, on the contrary, promoting it. This feeling in most individuals is much inferior in strength to their selfish feelings, and is often wanting altogether. But to those who have it, it possesses all the characters of a natural feeling. It does not present itself to …

> Best gold passage (position 21 of 50 retrieved), *Essays, First Series*: is a solvent that destroys personality, and gives us leave to be great and universal. Every man’s progress is through a succession of teachers, each of whom seems at the time to have a superlative influence, but it at last gives place to a new. Frankly let him accept it all. Jesus says, Leave father, mother, house and lands, and …

## Counts

{"good": 80, "stoic+buddha": 2, "rewrite_fix": 5, "misses": 67}
