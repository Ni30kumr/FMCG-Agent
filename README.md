# FMCG Deal Intelligence Agent

An automated, multi-stage pipeline that discovers, filters, and summarizes M&A and investment activity in the **Fast-Moving Consumer Goods (FMCG)** sector — and delivers the output as a professionally formatted PDF newsletter.

---

## Approach

The system is built as a **sequential agentic pipeline** where each stage refines the data before passing it to the next. The goal is to go from raw news to a polished, executive-ready newsletter with minimal human intervention.

### Pipeline Stages

```
NewsAPI  →  Ingestion & Scraping  →  Deduplication  →  Relevance Filtering  →  Credibility Scoring  →  Newsletter Generation  →  PDF Export
```

#### 1. News Ingestion (`Agents/ingestion.py`)

- Queries the [NewsAPI](https://newsapi.org/) for recent articles matching FMCG deal-related keywords (acquisition, merger, investment, etc.).
- For each result, uses **Trafilatura** to scrape and extract the full article text from the source URL.
- Outputs `fmcg_full_articles.csv` containing the title, source, date, full text, and URL.

#### 2. Deduplication (`Agents/deduplication.py`)

- Loads the scraped articles and generates semantic embeddings using the **Sentence-Transformers** model (`all-MiniLM-L6-v2`).
- Computes a **cosine similarity matrix** across all article embeddings.
- Removes near-duplicate articles (similarity > 0.85 threshold) to avoid redundant reporting.
- Outputs `deduplicated_news.csv`.

#### 3. Relevance Filtering (`Agents/relevance_filter.py`)

- Uses **Azure OpenAI GPT-4o** to classify each article as `RELEVANT` or `NOT_RELEVANT`.
- The LLM acts as an industry analyst, determining whether an article genuinely describes M&A / investment activity in the FMCG sector.
- Only relevant articles pass through to the next stage.
- Outputs `relevant_fmcg_deals.csv`.

#### 4. Credibility Scoring (`Agents/credibility.py`)

- Assigns a credibility score to each article based on its **source reputation**.
- Trusted tier-1 sources (Reuters, Bloomberg, Financial Times, WSJ) receive the highest scores; lesser-known outlets receive a default baseline score.
- Articles are sorted by credibility, ensuring the most trustworthy deals appear first.
- Outputs `credible_fmcg_deals.csv`.

#### 5. Newsletter Generation (`Agents/newsletter_agent.py`)

- Uses **AutoGen** (`AssistantAgent`) backed by **Azure OpenAI GPT-4o** to generate a structured newsletter section for each deal.
- Each section includes:
  - **Deal title, source, and date**
  - **Summary** (3–4 sentences)
  - **Strategic insight** (why the deal matters in the FMCG landscape)
- All sections are concatenated into a single Markdown document.

#### 6. PDF Export (`tools/pdf_tool.py`)

- Converts the final Markdown newsletter into HTML using the `markdown` library.
- Renders the HTML to a polished **PDF** using **WeasyPrint**.
- The output is saved to `output/fmcg_newsletter.pdf`.

---

## Project Structure

```
fmcg_deal_agent/
├── Agents/
│   ├── ingestion.py            # Stage 1: News fetching & scraping
│   ├── deduplication.py        # Stage 2: Semantic deduplication
│   ├── relevance_filter.py     # Stage 3: LLM-based relevance classification
│   ├── credibility.py          # Stage 4: Source credibility scoring
│   └── newsletter_agent.py     # Stage 5: Agentic newsletter generation
├── tools/
│   └── pdf_tool.py             # Stage 6: Markdown → PDF conversion
├── data/
│   └── credible_fmcg_deals.csv # Final curated dataset
├── output/
│   └── fmcg_newsletter.pdf     # Generated newsletter
├── .env                        # API keys & credentials (not committed)
├── .gitignore
└── README.md
```

---

## Tech Stack

| Component | Technology |
|---|---|
| News API | [NewsAPI](https://newsapi.org/) |
| Web Scraping | [Trafilatura](https://trafilatura.readthedocs.io/) |
| Embeddings / Dedup | [Sentence-Transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`), scikit-learn |
| LLM | Azure OpenAI GPT-4o |
| Agentic Framework | [AutoGen](https://github.com/microsoft/autogen) |
| PDF Generation | [WeasyPrint](https://weasyprint.org/), Python-Markdown |
| Data Handling | Pandas |

---

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd fmcg_deal_agent
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv myenv
source myenv/bin/activate
```

### 3. Install dependencies

```bash
pip install pandas requests trafilatura sentence-transformers scikit-learn \
    openai python-dotenv autogen-agentchat autogen-ext markdown weasyprint
```

### 4. Configure environment variables

Create a `.env` file in the project root with the following keys:

```env
NEWSAPI_KEY=your_newsapi_key

AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=your_deployment_name
AZURE_OPENAI_MODEL=gpt-4o
```

### 5. Run the pipeline

Execute each stage in order:

```bash
cd Agents

# Stage 1 – Ingest news
python ingestion.py

# Stage 2 – Deduplicate
python deduplication.py

# Stage 3 – Filter for relevance
python relevance_filter.py

# Stage 4 – Score credibility
python credibility.py

# Stage 5 & 6 – Generate newsletter & export PDF
python newsletter_agent.py
```

The final newsletter will be saved at `output/fmcg_newsletter.pdf`.

---

## Key Design Decisions

1. **Semantic deduplication over exact matching** — News outlets frequently republish the same story with slight rewording. Embedding-based cosine similarity catches these near-duplicates far more effectively than title or URL matching.

2. **LLM-as-a-judge for relevance** — Rather than keyword heuristics, GPT-4o classifies articles with contextual understanding, drastically reducing false positives (e.g., an article mentioning "Unilever" but not about a deal).

3. **Source-based credibility scoring** — A simple but effective heuristic that prioritises tier-1 financial news sources, ensuring the newsletter leads with the most trustworthy reports.

4. **Agentic newsletter writing** — Using AutoGen's `AssistantAgent` allows the LLM to produce structured, insight-rich summaries with consistent formatting, going beyond simple extractive summarization.

5. **Markdown → PDF pipeline** — Markdown serves as an intermediate representation that is easy to inspect and debug, while WeasyPrint produces a clean, print-ready PDF.

---

## License

This project is for educational and research purposes.
