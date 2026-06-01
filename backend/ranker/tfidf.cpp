#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <vector>
#include <string>
#include <map>
#include <cmath>
#include <sstream>
#include <algorithm>

namespace py = pybind11;

// Split string into words
std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::stringstream ss(text);
    std::string word;
    while (ss >> word) {
        // lowercase
        std::transform(word.begin(), word.end(), word.begin(), ::tolower);
        // remove punctuation
        word.erase(std::remove_if(word.begin(), word.end(), ::ispunct), word.end());
        if (!word.empty()) tokens.push_back(word);
    }
    return tokens;
}

// Compute TF for a single document
std::map<std::string, double> compute_tf(const std::vector<std::string>& tokens) {
    std::map<std::string, double> tf;
    for (const auto& t : tokens) tf[t]++;
    for (auto& p : tf) p.second /= tokens.size();
    return tf;
}

// Compute IDF across all documents
std::map<std::string, double> compute_idf(const std::vector<std::string>& docs) {
    std::map<std::string, int> doc_freq;
    int n = docs.size();
    for (const auto& doc : docs) {
        auto tokens = tokenize(doc);
        std::map<std::string, bool> seen;
        for (const auto& t : tokens) {
            if (!seen[t]) {
                doc_freq[t]++;
                seen[t] = true;
            }
        }
    }
    std::map<std::string, double> idf;
    for (const auto& p : doc_freq) {
        idf[p.first] = std::log((double)n / (1.0 + p.second));
    }
    return idf;
}

// Cosine similarity between two TF-IDF vectors
double cosine_similarity(
    const std::map<std::string, double>& vec1,
    const std::map<std::string, double>& vec2
) {
    double dot = 0.0, norm1 = 0.0, norm2 = 0.0;
    for (const auto& p : vec1) {
        norm1 += p.second * p.second;
        auto it = vec2.find(p.first);
        if (it != vec2.end()) dot += p.second * it->second;
    }
    for (const auto& p : vec2) norm2 += p.second * p.second;
    if (norm1 == 0 || norm2 == 0) return 0.0;
    return dot / (std::sqrt(norm1) * std::sqrt(norm2));
}

// Main ranking function
// Takes query string + list of abstract strings
// Returns indices sorted by relevance (most relevant first)
std::vector<int> rank_papers(
    const std::string& query,
    const std::vector<std::string>& abstracts
) {
    // Build corpus: query + all abstracts
    std::vector<std::string> corpus;
    corpus.push_back(query);
    for (const auto& a : abstracts) corpus.push_back(a);

    // Compute IDF over entire corpus
    auto idf = compute_idf(corpus);

    // Compute TF-IDF for query
    auto query_tokens = tokenize(query);
    auto query_tf = compute_tf(query_tokens);
    std::map<std::string, double> query_tfidf;
    for (const auto& p : query_tf) {
        query_tfidf[p.first] = p.second * idf[p.first];
    }

    // Compute similarity scores for each abstract
    std::vector<std::pair<int, double>> scores;
    for (int i = 0; i < (int)abstracts.size(); i++) {
        auto tokens = tokenize(abstracts[i]);
        auto tf = compute_tf(tokens);
        std::map<std::string, double> tfidf;
        for (const auto& p : tf) {
            tfidf[p.first] = p.second * idf[p.first];
        }
        double sim = cosine_similarity(query_tfidf, tfidf);
        scores.push_back({i, sim});
    }

    // Sort by score descending
    std::sort(scores.begin(), scores.end(),
        [](const auto& a, const auto& b) { return a.second > b.second; });

    // Return sorted indices
    std::vector<int> ranked;
    for (const auto& p : scores) ranked.push_back(p.first);
    return ranked;
}

PYBIND11_MODULE(tfidf, m) {
    m.doc() = "TF-IDF relevance ranker";
    m.def("rank_papers", &rank_papers, "Rank abstracts by relevance to query");
}