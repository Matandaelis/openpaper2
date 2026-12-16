# ![Open Paper](https://raw.githubusercontent.com/sabaimran/openpaper/refs/heads/master/client/src/app/openpaper.svg) Open Paper

**The fastest way to annotate and deeply understand research papers.**

Open Paper is a workspace for reading research. Upload your papers, highlight and annotate them, take notes, and ask questions — with an AI assistant that grounds every answer in verifiable citations you can click to jump straight to the source.

Try it at **[openpaper.ai](https://openpaper.ai)**.

![The Open Paper](./demo.gif)

## Why Open Paper?

Reading papers means constant context switching: looking up unfamiliar terms, chasing references, re-finding that one result you highlighted three papers ago. Open Paper brings all of that into one place, so you can stay in the flow of actually reading.

## Features

### Read with an AI assistant by your side

![ai copilot](https://assets.khoj.dev/op_chat_1.png)

Your paper and the AI assistant sit side by side, so you never leave the document. As soon as you upload a PDF, you get an AI-generated brief and starter questions to ground yourself before diving in. Every response uses contextual citations — click one and you're taken to the exact passage in the paper it came from. Trust, but verify.

> **Curious how we verify our answers?** We built [ResearchQA](https://arxiv.org/abs/2607.11074), a citation-grounded benchmark for scientific QA, to measure exactly that. See the [evaluation suite](./server/evals/README.md) for the methods, metrics, and how to run it yourself.

### Highlight, annotate, and take notes

![annotations](https://assets.khoj.dev/op_annotations_1.jpeg)

Select any text to highlight it, attach a comment, or send it to the AI assistant for a deeper explanation. Notes live in context with your paper, with a markdown view when you want it. Your annotations help you recall insights quickly and jump back to the parts that mattered.

### Organize papers into projects

Group related papers into projects and unlock cross-paper insights. Ask questions that span your whole collection, generate artifacts, and keep verifiable citations throughout. Data tables let you define custom schemas to extract key fields across every paper in a project — each cell grounded in its source — and export to CSV when you're ready to analyze.

### Understand topics across your library

Ask a research question and get a synthesized answer drawing on the papers in your library, so your accumulated reading actually compounds.

### Discover new papers

Search the open-access literature to find relevant papers, and pull them into your library with one click.

### Import from Zotero

Connect your Zotero account to import your existing library and keep it automatically in sync.

### Listen on the go

Generate audio overviews of your papers for when reading isn't an option.

### Write research drafts

Open a project and choose **Research drafts** to generate a cited paper or thesis from the project's paper library. Draft jobs run in the background and produce PDF and DOCX exports. OpenDraft is installed in the server environment and remains MIT-licensed; see [engine/README.md](./engine/README.md) for engine behavior and model settings.

## Self-hosting

Open Paper is open source, and you can run the full stack yourself. Fair warning: it's built primarily as a hosted service and isn't optimized for self-hosting, so expect some assembly (Postgres, S3-compatible storage, LLM API keys, background workers). The setup in [DEVELOPMENT.md](./DEVELOPMENT.md) is the best starting point.

## Contributing

Contributions are welcome! To get a local development environment running:

- **[DEVELOPMENT.md](./DEVELOPMENT.md)** — full setup guide: prerequisites, environment variables, and how to start all three services.
- **[server/README.md](./server/README.md)** — the FastAPI backend.
- **[client/README.md](./client/README.md)** — the Next.js web app.
- **[jobs/README.md](./jobs/README.md)** — the Celery worker for async processing (PDF parsing, Zotero sync, audio).

Found a bug or have a feature idea? [Open an issue](https://github.com/khoj-ai/openpaper/issues).

## License

Open Paper is licensed under the [AGPL-3.0](./LICENSE).
# OpenDraft: open-source research paper and thesis writer with verified citations

**The open-source agent system that writes research papers with verified citations.**

OpenDraft drafts research papers, literature reviews and thesis chapters from one topic, and keeps a citation only if at least two of Crossref, OpenAlex and Semantic Scholar hold its DOI. An open-source alternative to Jenni and ThesisAI: MIT licensed, runs on your own model key.

**Website: [opendraft.xyz](https://opendraft.xyz)** · [Docs](https://opendraft.xyz/docs) · [Sample PDF](examples/Why_Academic_Thesis_AI_Saves_The_World.pdf) · [Hosted version (OpenPaper)](https://openpaper.dev/)

[![PyPI](https://img.shields.io/pypi/v/opendraft?style=for-the-badge&logo=pypi&logoColor=white)](https://pypi.org/project/opendraft/)
[![PyPI downloads](https://img.shields.io/pepy/dt/opendraft?style=for-the-badge&label=PyPI%20downloads)](https://pepy.tech/projects/opendraft)
[![GitHub stars](https://img.shields.io/github/stars/federicodeponte/opendraft?style=for-the-badge&logo=github)](https://github.com/federicodeponte/opendraft)
[![License: MIT](https://img.shields.io/badge/License-MIT-555?style=for-the-badge)](LICENSE)

**Use OpenDraft as a skill in your own agent (Claude, ChatGPT), free → [getedge.cc/skills/autonomous-research](https://getedge.cc/skills/autonomous-research/?utm_source=github&utm_medium=readme&utm_campaign=opendraft)**

<p align="center">
  <a href="examples/Why_Academic_Thesis_AI_Saves_The_World.pdf"><img src="assets/readme/sample-draft.gif" width="900" alt="Pages from a real OpenDraft sample draft: title page, table of contents, introduction, results and a DOI-linked reference list"></a>
  <br><sub>Real output: pages from the <a href="examples/Why_Academic_Thesis_AI_Saves_The_World.pdf">sample draft</a> (60 pages, 40+ citations).</sub>
</p>

## Cited in research

- **Talukder et al. (2026)**, [*Discourse2Draft: an AI-powered structured document writing tool*](https://doi.org/10.3389/frai.2026.1945655), *Frontiers in Artificial Intelligence*. Peer-reviewed NIH paper, next to Stanford's STORM ([comparison](docs/opendraft-vs-storm.md)).
- **Kong et al. (2026)**, [*AI for Auto-Research: Roadmap & User Guide*](https://arxiv.org/abs/2605.18661), arXiv:2605.18661. NUS survey of research agents.

**24k+ downloads:** [20,289 on PyPI](https://pepy.tech/projects/opendraft) (pepy.tech) and [4,200 on npm](https://www.npmjs.com/package/opendraft), as of November 2026.

## Quickstart

Requires Python 3.10+ and a Gemini API key (Claude and OpenAI also work).

```bash
pip install opendraft
opendraft setup                      # enter your Gemini API key
opendraft "Remote work and team productivity"
```

| Command | What it does |
|:---|:---|
| `opendraft` | Interactive mode |
| `opendraft "Topic" --level phd --lang de` | Draft at a level (`research_paper`, `bachelor`, `master`, `phd`) and language |
| `opendraft "Topic" --expose` | Outline and sources only, faster |
| `opendraft revise ./output "make the intro longer"` | Revise a draft |
| `opendraft tldr paper.pdf` | 5-bullet summary of any paper |

## Use it as a skill

In Claude Code, Codex or any agent that reads skills:

```bash
npx skills add federicodeponte/opendraft --skill autonomous-research
```

Then ask: `Write a paper on <topic>`. The skill lives in [`skills/autonomous-research/`](skills/autonomous-research/); it runs inside your agent and does not call this Python engine.

## Run the engine yourself

```bash
git clone https://github.com/federicodeponte/opendraft.git
cd opendraft
pip install -e ./engine
cp .env.example engine/.env          # add your key
opendraft "Your topic"
```

| Variable | Required | Purpose |
|:---|:---|:---|
| `GOOGLE_API_KEY` | One key required | Gemini (default provider) |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` | Optional | Claude or OpenAI, with `AI_PROVIDER=claude` or `openai` |
| `ENABLE_SEMANTIC_SCHOLAR` | Optional | Set `false` if Semantic Scholar rate-limits you |

All settings are listed in [`.env.example`](.env.example).

## How it works

19 agents work in six phases: research, structure, compose, validate, refine, enhance. A source stays only if at least two of Crossref, OpenAlex and Semantic Scholar hold its DOI. That proves the work exists, not that every claim about it is right, so a second check judges whether each source fits its claim. Details: [citation verification](docs/citation-verification.md) · [pipeline](docs/PIPELINE.md) · [methodology](https://opendraft.xyz/methodology).

## FAQ

**What is OpenDraft?**
An open-source agent system that researches and writes papers with verified citations. MIT licensed.

**Is OpenDraft free?**
Yes. You pay only your model provider, about $0.35 to $3 per draft.

**How are citations verified?**
A source stays only if at least two of Crossref, OpenAlex and Semantic Scholar hold its DOI. That proves it exists, not that every claim about it is right.

**How long does a draft take, and in what formats?**
Usually 10 to 20 minutes. Export to PDF, Word and LaTeX.

**Who has cited OpenDraft?**
A peer-reviewed NIH paper (Talukder et al., 2026), next to Stanford's STORM, and the NUS survey *AI for Auto-Research* (Kong et al., 2026).

**Are the drafts ready to submit?**
No. They are starting points: review and edit before use, and follow your institution's policy on disclosure.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), ask in [Discussions](https://github.com/federicodeponte/opendraft/discussions), and read the [changelog](CHANGELOG.md).

## License

MIT, see [LICENSE-MIT](LICENSE-MIT). To cite OpenDraft, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).
