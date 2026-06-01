import requests
import time

SEMANTIC_SCHOLAR_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
OPENALEX_URL = "https://api.openalex.org/works"

def search_semantic_scholar(query: str, limit: int = 50) -> list:
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,abstract,authors,year,citationCount,venue"
    }
    headers = {
        "User-Agent": "ScholarDraft/1.0 (research tool; contact: your@email.com)"
    }
    time.sleep(1)
    response = requests.get(SEMANTIC_SCHOLAR_URL, params=params, headers=headers)
    if response.status_code == 429:
        print("Semantic Scholar rate limit hit — waiting 5 seconds")
        time.sleep(5)
        response = requests.get(SEMANTIC_SCHOLAR_URL, params=params, headers=headers)
    if response.status_code != 200:
        print(f"Semantic Scholar error: {response.status_code}")
        return []
    data = response.json()
    papers = []
    for paper in data.get("data", []):
        papers.append({
            "title": paper.get("title", ""),
            "abstract": paper.get("abstract", ""),
            "authors": [a["name"] for a in paper.get("authors", [])],
            "year": paper.get("year", ""),
            "citations": paper.get("citationCount", 0),
            "venue": paper.get("venue", ""),
            "source": "semantic_scholar"
        })
    return papers

def search_openalex(query: str, limit: int = 50) -> list:
    params = {
        "search": query,
        "per-page": limit,
        "filter": "is_oa:true"
    }
    response = requests.get(OPENALEX_URL, params=params)
    if response.status_code != 200:
        print(f"OpenAlex error: {response.status_code}")
        return []
    data = response.json()
    papers = []
    for work in data.get("results", []):
        abstract = ""
        if work.get("abstract_inverted_index"):
            words = work["abstract_inverted_index"]
            word_list = [""] * (max(max(v) for v in words.values()) + 1)
            for word, positions in words.items():
                for pos in positions:
                    word_list[pos] = word
            abstract = " ".join(word_list)
        primary = work.get("primary_location") or {}
        source = primary.get("source") or {}
        venue = source.get("display_name", "")
        papers.append({
            "title": work.get("display_name", ""),
            "abstract": abstract,
            "authors": [a["author"]["display_name"] for a in work.get("authorships", [])],
            "year": work.get("publication_year", ""),
            "citations": work.get("cited_by_count", 0),
            "venue": venue,
            "source": "openalex"
        })
    return papers

def search_papers(query: str, limit: int = 50) -> list:
    print(f"Searching Semantic Scholar for: {query}")
    ss_papers = search_semantic_scholar(query, limit)
    print(f"Found {len(ss_papers)} papers from Semantic Scholar")
    print(f"Searching OpenAlex for: {query}")
    oa_papers = search_openalex(query, limit)
    print(f"Found {len(oa_papers)} papers from OpenAlex")
    all_papers = ss_papers + oa_papers
    print(f"Total: {len(all_papers)} papers")
    return all_papers

if __name__ == "__main__":
    results = search_papers("tigers", limit=5)
    for p in results:
        print(f"\n--- {p['source']} ---")
        print(f"Title: {p['title']}")
        print(f"Year: {p['year']} | Citations: {p['citations']}")
        print(f"Abstract: {p['abstract'][:150]}...")
