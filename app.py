"""Gradio demo:  python app.py   (set ECHOES_LLM=ollama for rewriting + grounded answers)

User test (proposal §4.4): after each answer, testers rate relevance and interest 1-5;
ratings are appended to results/user_test.csv (summarise with scripts/user_test_summary.py).
"""
import csv
from dataclasses import replace
from datetime import datetime

import gradio as gr

from echoes.config import RESULTS_DIR
from echoes.pipeline import Echoes, PipelineConfig, load_tuned_config

echoes = Echoes()
BASE = load_tuned_config() or PipelineConfig()   # tuned on the tune split by scripts/tune.py


RATINGS = RESULTS_DIR / "user_test.csv"
FIELDS = ["time", "tester", "query", "thinkers_shown", "relevance", "interest", "comment", "config"]


def run(query, retriever, rewrite, rerank, profiles, n_thinkers):
    if not query.strip():
        return "", "", "", None
    cfg = replace(BASE, retriever=retriever, rewrite=rewrite, rerank=rerank, profiles=profiles)
    text, ranked, trace = echoes.answer(query, cfg, n_thinkers=int(n_thinkers))
    table = "| # | Thinker | Score | Best passage | Top-3 avg | Profile |\n|---|---|---|---|---|---|\n"
    for i, t in enumerate(ranked[:10], 1):
        name = echoes.profiles.get(t.thinker, {}).get("name", t.thinker)
        table += f"| {i} | {name} | {t.score:.3f} | {t.passage_max:.2f} | {t.passage_avg:.2f} | {t.profile_sim:.2f} |\n"
    passages = "\n\n".join(
        f"**[{echoes.passages[i]['id']}]** *{echoes.passages[i]['book']}* — score {s:.2f}\n\n> {echoes.passages[i]['text']}"
        for i, s in trace["hits"][:8])
    rewritten = f"**Query sent to retriever:** {trace['rewritten']}\n\n{table}"
    shown = {"query": query, "thinkers": [t.thinker for t in ranked[:int(n_thinkers)]],
             "config": f"{retriever} rewrite={rewrite} rerank={rerank} profiles={profiles}"}
    return text, rewritten, passages, shown


def save_rating(shown, tester, relevance, interest, comment):
    if not shown:
        return "Run a search first, then rate the answer."
    if relevance is None or interest is None:
        return "Please pick both ratings (1-5)."
    RESULTS_DIR.mkdir(exist_ok=True)
    new = not RATINGS.exists()
    with open(RATINGS, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"time": datetime.now().isoformat(timespec="seconds"), "tester": tester.strip(),
                    "query": shown["query"], "thinkers_shown": ";".join(shown["thinkers"]),
                    "relevance": relevance, "interest": interest, "comment": comment.strip(),
                    "config": shown["config"]})
    return f"Thanks! Rating saved for: “{shown['query'][:60]}”"


with gr.Blocks(title="Echoes") as demo:
    gr.Markdown("# Echoes\nType one of your own ideas about life. Echoes finds the philosophers and psychologists who said something similar, using their own writing.")
    q = gr.Textbox(label="Your idea", placeholder="No matter how hard I try, the outcome is mostly luck.", lines=2)
    with gr.Row():
        retriever = gr.Radio(["hybrid", "dense", "bm25"], value=BASE.retriever, label="Retriever")
        rewrite = gr.Checkbox(value=BASE.rewrite, label="Query rewriting (needs LLM)")
        rerank = gr.Checkbox(value=BASE.rerank, label="Cross-encoder re-ranking")
        profiles = gr.Checkbox(value=BASE.profiles, label="Use thinker profiles")
        n = gr.Slider(1, 5, value=3, step=1, label="Thinkers to show")
    btn = gr.Button("Find echoes", variant="primary")
    out = gr.Markdown()
    shown = gr.State(None)
    with gr.Accordion("Rate this answer (user test)", open=True):
        with gr.Row():
            tester = gr.Textbox(label="Your name or initials", scale=1)
            rel = gr.Radio([1, 2, 3, 4, 5], label="How relevant is it to your idea? (1 = not at all, 5 = very)", scale=2)
            intr = gr.Radio([1, 2, 3, 4, 5], label="How interesting is it? (1 = not at all, 5 = very)", scale=2)
        comment = gr.Textbox(label="Comment (optional)", lines=1)
        rate_btn = gr.Button("Submit rating")
        rate_msg = gr.Markdown()
    with gr.Accordion("How it ranked them", open=False):
        dbg = gr.Markdown()
    with gr.Accordion("Retrieved passages", open=False):
        psg = gr.Markdown()
    gr.Examples(["No matter how hard I try, the outcome is mostly luck.",
                 "I keep scrolling my phone because I can't stand being alone with my thoughts.",
                 "Hard times are what make me stronger."], inputs=q)
    inputs, outputs = [q, retriever, rewrite, rerank, profiles, n], [out, dbg, psg, shown]
    btn.click(run, inputs, outputs).then(lambda: (None, None, "", ""), None, [rel, intr, comment, rate_msg])
    q.submit(run, inputs, outputs).then(lambda: (None, None, "", ""), None, [rel, intr, comment, rate_msg])
    rate_btn.click(save_rating, [shown, tester, rel, intr, comment], rate_msg)

if __name__ == "__main__":
    demo.launch()
