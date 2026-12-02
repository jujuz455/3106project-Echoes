"""Gradio demo:  python app.py   (set ECHOES_LLM=anthropic|ollama for rewriting + grounded answers)"""
import gradio as gr

from echoes.pipeline import Echoes, PipelineConfig

echoes = Echoes()


def run(query, retriever, rewrite, rerank, profiles, n_thinkers):
    if not query.strip():
        return "", "", ""
    cfg = PipelineConfig(retriever=retriever, rewrite=rewrite, rerank=rerank, profiles=profiles)
    text, ranked, trace = echoes.answer(query, cfg, n_thinkers=int(n_thinkers))
    table = "| # | Thinker | Score | Best passage | Top-3 avg | Profile |\n|---|---|---|---|---|---|\n"
    for i, t in enumerate(ranked[:10], 1):
        name = echoes.profiles.get(t.thinker, {}).get("name", t.thinker)
        table += f"| {i} | {name} | {t.score:.3f} | {t.passage_max:.2f} | {t.passage_avg:.2f} | {t.profile_sim:.2f} |\n"
    passages = "\n\n".join(
        f"**[{echoes.passages[i]['id']}]** *{echoes.passages[i]['book']}* — score {s:.2f}\n\n> {echoes.passages[i]['text']}"
        for i, s in trace["hits"][:8])
    rewritten = f"**Query sent to retriever:** {trace['rewritten']}\n\n{table}"
    return text, rewritten, passages


with gr.Blocks(title="Echoes") as demo:
    gr.Markdown("# Echoes\nType one of your own ideas about life. Echoes finds the philosophers and psychologists who said something similar, using their own writing.")
    q = gr.Textbox(label="Your idea", placeholder="No matter how hard I try, the outcome is mostly luck.", lines=2)
    with gr.Row():
        retriever = gr.Radio(["hybrid", "dense", "bm25"], value="hybrid", label="Retriever")
        rewrite = gr.Checkbox(value=True, label="Query rewriting (needs LLM)")
        rerank = gr.Checkbox(value=True, label="Cross-encoder re-ranking")
        profiles = gr.Checkbox(value=True, label="Use thinker profiles")
        n = gr.Slider(1, 5, value=3, step=1, label="Thinkers to show")
    btn = gr.Button("Find echoes", variant="primary")
    out = gr.Markdown()
    with gr.Accordion("How it ranked them", open=False):
        dbg = gr.Markdown()
    with gr.Accordion("Retrieved passages", open=False):
        psg = gr.Markdown()
    gr.Examples(["No matter how hard I try, the outcome is mostly luck.",
                 "I keep scrolling my phone because I can't stand being alone with my thoughts.",
                 "Hard times are what make me stronger."], inputs=q)
    btn.click(run, [q, retriever, rewrite, rerank, profiles, n], [out, dbg, psg])
    q.submit(run, [q, retriever, rewrite, rerank, profiles, n], [out, dbg, psg])

if __name__ == "__main__":
    demo.launch()
