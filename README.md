# ScholarDraft (drafter)

A research-paper scaffolding tool. Give it a topic, a target venue and a citation style; it finds related papers, ranks them by relevance, learns the venue's writing conventions, and returns a draft outline with formatted references.

## How it works

| Step | Module | What it does |
|---|---|---|
| Venue analysis | `backend/scraper/venue_scraper.py` | Headless Chrome (Selenium) reads the author guidelines of IEEE Access, ACM, Nature, NeurIPS, arXiv, Springer or Elsevier |
| Paper search | `backend/papers/paper_search.py` | Queries Semantic Scholar and OpenAlex |
| Relevance ranking | `backend/ranker/tfidf.cpp` | TF-IDF ranking written in C++ and called from Python through pybind11 |
| Convention extraction | `backend/nlp/convention_extractor.py` | NLTK-based analysis of section structure and phrasing |
| Citations | `backend/citations/citation_formatter.py` | IEEE / other citation styles |

Backend: FastAPI (`backend/main.py`). Frontend: React + Vite (`frontend/`).

## Setup

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Build the C++ ranker (needs CMake and a C++ compiler)
cd ranker && mkdir -p build && cd build
cmake .. -Dpybind11_DIR=$(python -m pybind11 --cmakedir) && make
cp tfidf*.so ../../      # main.py imports tfidf from backend/
cd ../..

uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Chrome must be installed for the venue scraper.
