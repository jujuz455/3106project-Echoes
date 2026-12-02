"""Primary texts per thinker (Project Gutenberg IDs, verified against pg_catalog.csv).

`start` / `end` are optional regexes. If given, only the text between the first
match of `start` and the first later match of `end` is kept. They are used to cut
off translator introductions/notes (which are NOT the thinker's own words) or to
pick one section out of a larger book (e.g. Epicurus in Diogenes Laertius, Book X).
They are filled in after inspecting each downloaded file (see scripts/inspect_books.py).
"""

BOOKS = [
    # ---- Classical Greek & Roman ----
    {"thinker": "socrates_plato", "pg": 1656, "title": "Apology", "year": "c. 399 BCE", "start": r"^How you, O Athenians"},
    {"thinker": "socrates_plato", "pg": 1657, "title": "Crito", "year": "c. 399 BCE", "start": r"^PERSONS OF THE DIALOGUE"},
    {"thinker": "socrates_plato", "pg": 1658, "title": "Phaedo", "year": "c. 380 BCE", "start": r"^PERSONS OF THE DIALOGUE"},
    {"thinker": "socrates_plato", "pg": 1600, "title": "Symposium", "year": "c. 385 BCE", "start": r"^PERSONS OF THE DIALOGUE"},
    {"thinker": "socrates_plato", "pg": 1672, "title": "Gorgias", "year": "c. 380 BCE", "start": r"^PERSONS OF THE DIALOGUE"},
    {"thinker": "socrates_plato", "pg": 1497, "title": "The Republic", "year": "c. 375 BCE", "start": r"PERSONS OF THE DIALOGUE\.\s+Socrates, who is the narrator"},
    {"thinker": "aristotle", "pg": 8438, "title": "Nicomachean Ethics", "year": "c. 340 BCE", "start": r"^BOOK I\s*$", "end": r"^NOTES\s*$"},
    {"thinker": "epicurus", "pg": 57342, "title": "Lives of Eminent Philosophers, Book X (Epicurus)", "year": "c. 300 BCE (letters); DL c. 230 CE", "start": r"^LIFE OF EPICURUS", "end": r"^\s*INDEX\."},
    {"thinker": "lucretius", "pg": 785, "title": "On the Nature of Things", "year": "c. 55 BCE"},
    {"thinker": "seneca", "pg": 64576, "title": "Minor Dialogues", "year": "c. 40-65 CE", "end": r"^INDEX\."},
    {"thinker": "seneca", "pg": 3794, "title": "On Benefits", "year": "c. 56-64 CE"},
    {"thinker": "epictetus", "pg": 10661, "title": "Discourses (selection) and Enchiridion", "year": "c. 108-125 CE", "start": r"^OF THE THINGS WHICH ARE IN OUR POWER AND NOT"},
    {"thinker": "marcus_aurelius", "pg": 15877, "title": "Meditations (Thoughts)", "year": "c. 170-180 CE", "start": r"^THE THOUGHTS\s+OF\s+MARCUS AURELIUS ANTONIUS", "end": r"^INDEXES"},
    # ---- Chinese & Buddhist ----
    {"thinker": "confucius", "pg": 3330, "title": "Analects", "year": "c. 475-221 BCE", "start": r"^CONFUCIAN ANALECTS\.\s*\nBOOK I"},
    {"thinker": "laozi", "pg": 216, "title": "Tao Te Ching", "year": "c. 4th c. BCE", "start": r"^Ch\. 1\. 1\."},
    {"thinker": "zhuangzi", "pg": 59709, "title": "Chuang Tzu", "year": "c. 3rd c. BCE", "start": r"^CHAPTER I\.\s*\n\s*\n\s*TRANSCENDENTAL", "end": r"^_INDEX_"},
    {"thinker": "buddha", "pg": 2017, "title": "Dhammapada", "year": "c. 3rd c. BCE", "start": r"^Chapter I\. The Twin-Verses"},
    # ---- Late antique / Renaissance / early modern ----
    {"thinker": "augustine", "pg": 3296, "title": "Confessions", "year": "c. 397-400 CE"},
    {"thinker": "boethius", "pg": 14328, "title": "The Consolation of Philosophy", "year": "c. 524 CE", "start": r"^SONG I\.\s*\n\s*\n\s*BOETHIUS' COMPLAINT"},
    {"thinker": "montaigne", "pg": 3600, "title": "Essays", "year": "1580-1588", "start": r"^\s*CHAPTER I\s*\n\s*\n\s*THAT MEN BY VARIOUS", "drop_line_lists": True},
    {"thinker": "pascal", "pg": 18269, "title": "Pensées", "year": "1670", "start": r"^SECTION I\s*$", "end": r"^NOTES\s*$"},
    {"thinker": "spinoza", "pg": 3800, "title": "Ethics", "year": "1677"},
    {"thinker": "hume", "pg": 9662, "title": "An Enquiry Concerning Human Understanding", "year": "1748", "start": r"^SECTION I\.", "end": r"^INDEX"},
    {"thinker": "hume", "pg": 4320, "title": "An Enquiry Concerning the Principles of Morals", "year": "1751", "start": r"^SECTION I\. OF THE GENERAL"},
    {"thinker": "rousseau", "pg": 46333, "title": "The Social Contract and Discourses", "year": "1750-1762", "start": r"^THE SOCIAL CONTRACT\s+OR\s+PRINCIPLES"},
    {"thinker": "kant", "pg": 5682, "title": "Fundamental Principles of the Metaphysic of Morals", "year": "1785"},
    # ---- 19th century ----
    {"thinker": "schopenhauer", "pg": 10741, "title": "The Wisdom of Life", "year": "1851"},
    {"thinker": "schopenhauer", "pg": 10715, "title": "Counsels and Maxims", "year": "1851"},
    {"thinker": "schopenhauer", "pg": 10732, "title": "Studies in Pessimism", "year": "1851"},
    {"thinker": "kierkegaard", "pg": 60333, "title": "Selections from the Writings of Kierkegaard", "year": "1843-1849", "start": r"^DIAPSALMATA\[1\]"},
    {"thinker": "emerson", "pg": 2944, "title": "Essays, First Series", "year": "1841"},
    {"thinker": "emerson", "pg": 2945, "title": "Essays, Second Series", "year": "1844"},
    {"thinker": "thoreau", "pg": 205, "title": "Walden, and On the Duty of Civil Disobedience", "year": "1849-1854"},
    {"thinker": "mill", "pg": 34901, "title": "On Liberty", "year": "1859"},
    {"thinker": "mill", "pg": 11224, "title": "Utilitarianism", "year": "1863"},
    {"thinker": "mill", "pg": 10378, "title": "Autobiography", "year": "1873", "end": r"^NOTES:"},
    {"thinker": "nietzsche", "pg": 1998, "title": "Thus Spake Zarathustra", "year": "1883-1885", "start": r"^ZARATHUSTRA’S PROLOGUE\.", "end": r"^APPENDIX\."},
    {"thinker": "nietzsche", "pg": 4363, "title": "Beyond Good and Evil", "year": "1886"},
    {"thinker": "nietzsche", "pg": 52881, "title": "The Joyful Wisdom", "year": "1882"},
    # ---- Psychology ----
    {"thinker": "william_james", "pg": 621, "title": "The Varieties of Religious Experience", "year": "1902", "end": r"^INDEX\."},
    {"thinker": "william_james", "pg": 26659, "title": "The Will to Believe, and Other Essays", "year": "1897", "end": r"^INDEX\."},
    {"thinker": "freud", "pg": 38219, "title": "A General Introduction to Psychoanalysis", "year": "1917 (Eng. 1920)", "start": r"^FIRST LECTURE", "end": r"^INDEX\s*$"},
    {"thinker": "freud", "pg": 35875, "title": "Reflections on War and Death", "year": "1915 (Brill 1918)", "start": r"^I\s*\n\s*\n\s*THE DISAPPOINTMENTS"},
    {"thinker": "freud", "pg": 78221, "title": "Civilization and Its Discontents", "year": "1930", "start": r"^I\s*$"},
    {"thinker": "jung", "pg": 65903, "title": "Psychology of the Unconscious", "year": "1912 (Eng. 1916)", "start": r"^\s*Any one who can read Freud", "end": r"^\s*NOTES\s*$"},
    {"thinker": "jung", "pg": 48225, "title": "Collected Papers on Analytical Psychology", "year": "1916", "start": r"^CHAPTER I\s*\n\s*\n\s*ON THE PSYCHOLOGY AND PATHOLOGY"},
]

# Thinkers whose main works are still under copyright: profile only, no passages.
PROFILE_ONLY = ["adler", "frankl", "maslow", "rogers", "sartre", "camus", "de_beauvoir"]

MIRROR = "https://gutenberg.pglaf.org/cache/epub/{id}/pg{id}.txt"
