from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
import os

# Make sure tfidf.so is findable
sys.path.insert(0, os.path.dirname(__file__))

from scraper.venue_scraper import scrape_venue
from papers.paper_search import search_papers
from nlp.convention_extractor import extract_conventions
from citations.citation_formatter import CitationFormatter
import tfidf

app = FastAPI()

# Allow React frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    topic: str
    venue: str
    citation_style: str = "ieee"
    paper_limit: int = 20

@app.get("/")
def root():
    return {"status": "ScholarDraft backend running"}

@app.post("/analyse-venue")
def analyse_venue(venue: str):
    result = scrape_venue(venue)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.post("/generate")
def generate(request: GenerateRequest):
    print(f"\n--- New Request ---")
    print(f"Topic: {request.topic}")
    print(f"Venue: {request.venue}")

    # Step 1 — scrape venue
    print("Step 1: Scraping venue...")
    venue_profile = scrape_venue(request.venue)

    # Step 2 — find papers
    print("Step 2: Finding papers...")
    papers = search_papers(request.topic, limit=request.paper_limit)

    if not papers:
        raise HTTPException(status_code=404, detail="No papers found for this topic")

    # Step 3 — rank papers using C++ TF-IDF
    print("Step 3: Ranking papers...")
    abstracts = [p.get("abstract", "") for p in papers]
    ranked_indices = tfidf.rank_papers(request.topic, abstracts)
    ranked_papers = [papers[i] for i in ranked_indices[:15]]  # top 15

    # Step 4 — extract venue conventions
    print("Step 4: Extracting conventions...")
    conventions = extract_conventions(abstracts)

    # Step 5 — format citations
    print("Step 5: Formatting citations...")
    formatter = CitationFormatter()
    citation_style = venue_profile.get("citation_style", request.citation_style)
    for paper in ranked_papers:
        paper["citation"] = formatter.format(paper, citation_style)

    return {
        "topic": request.topic,
        "venue_profile": venue_profile,
        "conventions": conventions,
        "papers": ranked_papers,
        "citation_style": citation_style,
        "total_papers_found": len(papers)
    }