"""Step 5: grounded answer generation (+ the LLM-only baseline used in the hallucination check).

The LLM only sees numbered evidence: passages [P1]..[Pn] and profile facts [T1.era], [T1.problem]...
It must cite an ID for every claim and may only quote text that appears verbatim in a passage.
`check_quotes` verifies the second rule automatically.
"""
import re

SYSTEM = (
    "You connect a person's own idea to historical thinkers. You are strictly grounded: "
    "every factual claim must be supported by the numbered evidence you are given, and you "
    "cite the evidence ID in square brackets right after the claim. If the evidence does not "
    "support something, leave it out. Quotes must be copied word-for-word from a passage."
)

ANSWER_PROMPT = """The person wrote: "{query}"

Evidence:
{evidence}

For each thinker below (in this order: {order}), write a short section:
### <Thinker name>
- **Similar idea:** one or two sentences linking the person's sentence to the thinker's idea, with one short verbatim quote (in double quotes) from that thinker's passages and its [P#] ID.
- **Era and school:** [T#.era] [T#.school]
- **Problem they faced:** [T#.problem]
- **What they did about it:** [T#.response]

Cite IDs after every claim. Do not add facts, dates or quotes that are not in the evidence. Keep each section under 120 words."""

BASELINE_SYSTEM = "You are a knowledgeable guide to the history of philosophy and psychology."
BASELINE_PROMPT = """The person wrote: "{query}"

Name the {n} historical philosophers or psychologists whose ideas are most similar. For each, give:
### <Thinker name>
- **Similar idea:** link to the person's sentence, with one short direct quote from the thinker's own writing (title of the work).
- **Era and school:**
- **Problem they faced:** what problem in their life led them to this idea.
- **What they did about it:**
Keep each section under 120 words."""


def build_evidence(ranked, passages, profiles, n_thinkers=3, n_passages=2):
    lines, order, pid = [], [], 0
    for ti, ts in enumerate(ranked[:n_thinkers], start=1):
        prof = profiles.get(ts.thinker, {})
        name = prof.get("name", ts.thinker)
        order.append(name)
        lines.append(f"\n== Thinker T{ti}: {name} ==")
        if prof:
            lines.append(f"[T{ti}.era] {prof['era']['text']}")
            lines.append(f"[T{ti}.school] {prof['school']['text']}")
            lines.append(f"[T{ti}.problem] {prof['life_problem']['text']}")
            lines.append(f"[T{ti}.response] {prof['response']['text']}")
        for idx, _ in ts.passages[:n_passages]:
            pid += 1
            p = passages[idx]
            lines.append(f"[P{pid}] ({p['book']}, {p['year']}) \"{p['text']}\"")
    return "\n".join(lines), order


def grounded_answer(llm, query, ranked, passages, profiles, n_thinkers=3):
    evidence, order = build_evidence(ranked, passages, profiles, n_thinkers)
    prompt = ANSWER_PROMPT.format(query=query, evidence=evidence, order=", ".join(order))
    return llm.complete(SYSTEM, prompt, max_tokens=4000), evidence


def template_answer(query, ranked, passages, profiles, n_thinkers=3):
    """No-LLM answer: purely extractive, so trivially grounded."""
    out = []
    for ts in ranked[:n_thinkers]:
        prof = profiles.get(ts.thinker)
        name = prof["name"] if prof else ts.thinker
        out.append(f"### {name}  (score {ts.score:.2f})")
        if ts.passages:
            p = passages[ts.passages[0][0]]
            words = p["text"].split()
            snippet = " ".join(words[:90]) + (" …" if len(words) > 90 else "")
            out.append(f"> {snippet}\n>\n> — *{p['book']}* ({p['year']}){', ' + p['chapter'] if p['chapter'] else ''}")
        if prof:
            out.append(f"- **Era and school:** {prof['era']['text']} · {prof['school']['text']}")
            out.append(f"- **Problem they faced:** {prof['life_problem']['text']}")
            out.append(f"- **What they did about it:** {prof['response']['text']}")
            out.append(f"- *Sources:* {prof['life_problem']['source']}")
        out.append("")
    return "\n".join(out)


def baseline_answer(llm, query, n_thinkers=3):
    return llm.complete(BASELINE_SYSTEM, BASELINE_PROMPT.format(query=query, n=n_thinkers), max_tokens=4000)


# ---------- automatic grounding checks ----------
def _norm(s):
    """lowercase, punctuation -> space, collapse whitespace (so '--', curly quotes etc. don't matter)."""
    s = s.lower().replace("\u2019", "'").replace("'", "")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]", " ", s)).strip()


def extract_quotes(answer, min_words=4):
    qs = re.findall(r"[\"“]([^\"”]{10,400})[\"”]", answer)
    return [q for q in qs if len(q.split()) >= min_words]


def quote_found(quote, norm_corpus):
    """A quote counts as verbatim if every piece of it (split at '...') of 3+ words is a
    substring of the normalised corpus string. Shorter pieces are ignored."""
    parts = [_norm(x) for x in re.split(r"\.\.\.|…", quote)]
    parts = [x for x in parts if len(x.split()) >= 3]
    return bool(parts) and all(x in norm_corpus for x in parts)


def check_quotes(answer, passage_texts):
    """Return [(quote, found_verbatim_bool)] against the given passages."""
    corpus = "\n".join(_norm(t) for t in passage_texts)
    return [(q, quote_found(q, corpus)) for q in extract_quotes(answer)]
