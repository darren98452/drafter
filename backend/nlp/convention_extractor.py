import nltk
from collections import Counter
import re

# Download required nltk data on first run
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('punkt_tab', quiet=True)

from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.tag import pos_tag

STOP_WORDS = set(stopwords.words('english'))

# Phrases that signal a contribution claim
CONTRIBUTION_PHRASES = [
    "we propose", "we present", "we introduce", "we develop",
    "we show", "we demonstrate", "we evaluate", "we compare",
    "this paper", "this work", "our approach", "our method",
    "outperforms", "state-of-the-art", "novel", "new approach"
]

def extract_contribution_phrases(abstracts: list) -> list:
    """Find which contribution phrases appear most at this venue."""
    found = Counter()
    for abstract in abstracts:
        lower = abstract.lower()
        for phrase in CONTRIBUTION_PHRASES:
            if phrase in lower:
                found[phrase] += 1
    return [phrase for phrase, count in found.most_common(10)]


def extract_keywords(abstracts: list) -> list:
    """Extract most common meaningful keywords across all abstracts."""
    all_words = []
    for abstract in abstracts:
        tokens = word_tokenize(abstract.lower())
        # keep only nouns and adjectives, remove stopwords
        tagged = pos_tag(tokens)
        meaningful = [
            word for word, tag in tagged
            if tag in ('NN', 'NNS', 'NNP', 'JJ')
            and word not in STOP_WORDS
            and len(word) > 3
        ]
        all_words.extend(meaningful)
    return [word for word, count in Counter(all_words).most_common(20)]


def extract_abstract_structure(abstracts: list) -> dict:
    """Analyse how abstracts are structured at this venue."""
    sentence_counts = []
    first_sentence_patterns = []

    for abstract in abstracts:
        if not abstract.strip():
            continue
        sentences = sent_tokenize(abstract)
        sentence_counts.append(len(sentences))
        if sentences:
            first_sentence_patterns.append(sentences[0][:80])

    avg_sentences = sum(sentence_counts) / len(sentence_counts) if sentence_counts else 0

    return {
        "avg_sentence_count": round(avg_sentences, 1),
        "sample_openings": first_sentence_patterns[:3]
    }


def extract_conventions(abstracts: list) -> dict:
    """
    Main function — takes a list of abstracts from a venue
    and returns writing conventions used at that venue.
    """
    # filter out empty abstracts
    clean = [a for a in abstracts if a and len(a) > 50]

    if not clean:
        return {"error": "No valid abstracts provided"}

    return {
        "contribution_phrases": extract_contribution_phrases(clean),
        "top_keywords": extract_keywords(clean),
        "abstract_structure": extract_abstract_structure(clean),
        "abstract_count_analysed": len(clean)
    }


if __name__ == "__main__":
    # Test with sample abstracts
    test_abstracts = [
        "We propose a novel deep learning approach for knowledge tracing that outperforms state-of-the-art methods on benchmark datasets.",
        "This paper presents a new attention-based model for predicting student performance. We evaluate our approach on ASSISTments dataset.",
        "We introduce a transformer-based knowledge tracing model. Our method demonstrates significant improvements over existing baselines.",
        "This work develops a Bayesian approach to knowledge tracing. We show that our model achieves better accuracy than deep learning methods.",
        "We compare several knowledge tracing models on multiple datasets. Our approach outperforms previous state-of-the-art results."
    ]

    result = extract_conventions(test_abstracts)
    print("\n=== Venue Writing Conventions ===")
    print(f"Abstracts analysed: {result['abstract_count_analysed']}")
    print(f"\nTop contribution phrases:")
    for p in result['contribution_phrases']:
        print(f"  - {p}")
    print(f"\nTop keywords:")
    print(f"  {', '.join(result['top_keywords'])}")
    print(f"\nAbstract structure:")
    print(f"  Avg sentences: {result['abstract_structure']['avg_sentence_count']}")
    print(f"  Sample openings:")
    for s in result['abstract_structure']['sample_openings']:
        print(f"    \"{s}\"")