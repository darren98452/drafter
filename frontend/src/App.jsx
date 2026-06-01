import { useState } from "react";
import axios from "axios";
import * as webllm from "@mlc-ai/web-llm";

const API = "http://localhost:8000";

export default function App() {
  const [topic, setTopic] = useState("");
  const [venue, setVenue] = useState("");
  const [citationStyle, setCitationStyle] = useState("ieee");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [llmEngine, setLlmEngine] = useState(null);
  const [llmLoading, setLlmLoading] = useState(false);
  const [llmProgress, setLlmProgress] = useState("");
  const [scaffold, setScaffold] = useState(null);
  const [scaffoldLoading, setScaffoldLoading] = useState(false);

  const handleGenerate = async () => {
    if (!topic || !venue) {
      setError("Please enter both a topic and a venue.");
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    setScaffold(null);

    try {
      const res = await axios.post(`${API}/generate`, {
        topic,
        venue,
        citation_style: citationStyle,
        paper_limit: 20,
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const loadLLM = async () => {
    if (llmEngine) return llmEngine;
    setLlmLoading(true);
    setLlmProgress("Downloading AI model (~2GB, one-time only)...");
    const engine = await webllm.CreateMLCEngine(
      "Llama-3.2-3B-Instruct-q4f32_1-MLC",
      {
        initProgressCallback: (p) => {
          setLlmProgress(`Loading model: ${Math.round(p.progress * 100)}%`);
        }
      }
    );
    setLlmEngine(engine);
    setLlmLoading(false);
    setLlmProgress("");
    return engine;
  };

  const generateScaffold = async () => {
    if (!result) return;
    setScaffoldLoading(true);
    setScaffold(null);

    const engine = await loadLLM();

    const topPapers = result.papers.slice(0, 8).map((p, i) =>
      `[${i + 1}] ${p.title} (${p.year}) — ${p.abstract?.slice(0, 150)}`
    ).join("\n");

    const prompt = `You are a research paper writing assistant.

Topic: ${result.topic}
Venue: ${result.venue_profile.name}
Writing conventions at this venue: ${result.conventions.contribution_phrases.join(", ")}
Domain keywords: ${result.conventions.top_keywords.slice(0, 10).join(", ")}
Avg abstract length: ${result.conventions.abstract_structure.avg_sentence_count} sentences

Available papers (cite ONLY these, use [N] format):
${topPapers}

Generate a paper scaffold. Return ONLY valid JSON in this exact format:
{
  "titles": ["title option 1", "title option 2", "title option 3"],
  "abstract": "A 3-5 sentence abstract draft for this topic",
  "sections": [
    {"name": "Introduction", "word_count": 400, "outline": "What to cover in this section"},
    {"name": "Related Work", "word_count": 300, "outline": "What to cover, with suggested citations like [1][2]"},
    {"name": "Methodology", "word_count": 500, "outline": "What to cover in this section"},
    {"name": "Experiments", "word_count": 400, "outline": "What to cover in this section"},
    {"name": "Conclusion", "word_count": 200, "outline": "What to cover in this section"}
  ],
  "related_work": "A short related work paragraph using [N] citations from the provided papers only"
}`;

    try {
      const response = await engine.chat.completions.create({
        messages: [{ role: "user", content: prompt }],
        temperature: 0.7,
        response_format: { type: "json_object" },
      });

      const raw = response.choices[0].message.content;
      const parsed = JSON.parse(raw);
      setScaffold(parsed);
    } catch (err) {
      console.error("LLM error:", err);
      setScaffold({ error: "Failed to generate scaffold. Try again." });
    }

    setScaffoldLoading(false);
  };

  return (
    <div style={styles.container}>
      <h1 style={styles.title}>ScholarDraft</h1>
      <p style={styles.subtitle}>
        Research paper scaffolding — powered by real literature
      </p>

      {/* INPUT FORM */}
      <div style={styles.card}>
        <div style={styles.row}>
          <div style={styles.field}>
            <label style={styles.label}>Research Topic</label>
            <input
              style={styles.input}
              placeholder="e.g. knowledge tracing, climate change, NLP"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
            />
          </div>
          <div style={styles.field}>
            <label style={styles.label}>Target Venue</label>
            <select
              style={styles.input}
              value={venue}
              onChange={(e) => setVenue(e.target.value)}
            >
              <option value="">Select a venue</option>
              <option value="neurips">NeurIPS</option>
              <option value="arxiv">arXiv</option>
              <option value="acm">ACM</option>
              <option value="springer">Springer</option>
              <option value="elsevier">Elsevier</option>
            </select>
          </div>
          <div style={styles.field}>
            <label style={styles.label}>Citation Style</label>
            <select
              style={styles.input}
              value={citationStyle}
              onChange={(e) => setCitationStyle(e.target.value)}
            >
              <option value="ieee">IEEE</option>
              <option value="apa">APA</option>
              <option value="mla">MLA</option>
              <option value="chicago">Chicago</option>
            </select>
          </div>
        </div>
        <button
          style={loading ? styles.buttonDisabled : styles.button}
          onClick={handleGenerate}
          disabled={loading}
        >
          {loading ? "Generating..." : "Generate Scaffold"}
        </button>
        {error && <p style={styles.error}>{error}</p>}
      </div>

      {/* RESULTS */}
      {result && (
        <>
          {/* VENUE PROFILE */}
          <div style={styles.card}>
            <h2 style={styles.sectionTitle}>
              Venue Profile — {result.venue_profile.name?.toUpperCase()}
            </h2>
            {result.venue_profile.page_limit && (
              <p><strong>Page Limit:</strong> {result.venue_profile.page_limit}</p>
            )}
            {result.venue_profile.deadlines?.length > 0 && (
              <>
                <p><strong>Deadlines:</strong></p>
                <ul style={styles.list}>
                  {result.venue_profile.deadlines.slice(0, 3).map((d, i) => (
                    <li key={i} style={styles.listItem}>{d}</li>
                  ))}
                </ul>
              </>
            )}
            {result.venue_profile.format_requirements?.length > 0 && (
              <>
                <p><strong>Format Requirements:</strong></p>
                <ul style={styles.list}>
                  {result.venue_profile.format_requirements.slice(0, 2).map((f, i) => (
                    <li key={i} style={styles.listItem}>{f}</li>
                  ))}
                </ul>
              </>
            )}
          </div>

          {/* AI SCAFFOLD BUTTON */}
          <div style={styles.card}>
            <h2 style={styles.sectionTitle}>AI Paper Scaffold</h2>
            <p style={{ color: "#555", fontSize: 14, marginBottom: 12 }}>
              Generate a paper outline, abstract draft, and section guide using
              a local AI model running entirely in your browser. Your data never
              leaves your machine.
            </p>
            <button
              style={scaffoldLoading || llmLoading ? styles.buttonDisabled : styles.button}
              onClick={generateScaffold}
              disabled={scaffoldLoading || llmLoading}
            >
              {llmLoading
                ? llmProgress
                : scaffoldLoading
                ? "Generating scaffold..."
                : "Generate Paper Scaffold"}
            </button>
            {llmProgress && (
              <p style={{ fontSize: 13, color: "#666", marginTop: 8 }}>{llmProgress}</p>
            )}
          </div>

          {/* SCAFFOLD OUTPUT */}
          {scaffold && !scaffold.error && (
            <div style={styles.card}>
              <h2 style={styles.sectionTitle}>Generated Paper Scaffold</h2>

              <p><strong>Title Options:</strong></p>
              <ol style={styles.list}>
                {scaffold.titles?.map((t, i) => (
                  <li key={i} style={{ ...styles.listItem, fontStyle: "italic" }}>{t}</li>
                ))}
              </ol>

              <p style={{ marginTop: 16 }}><strong>Abstract Draft:</strong></p>
              <p style={{ fontSize: 14, color: "#333", lineHeight: 1.6, background: "#fff", padding: 12, borderRadius: 6, border: "1px solid #ddd" }}>
                {scaffold.abstract}
              </p>

              <p style={{ marginTop: 16 }}><strong>Section Outline:</strong></p>
              {scaffold.sections?.map((s, i) => (
                <div key={i} style={{ marginBottom: 12, padding: 12, background: "#fff", borderRadius: 6, border: "1px solid #ddd" }}>
                  <p style={{ fontWeight: "bold", color: "#0f4c81", marginBottom: 4 }}>
                    {s.name}{" "}
                    <span style={{ fontWeight: "normal", color: "#888", fontSize: 12 }}>
                      ~{s.word_count} words
                    </span>
                  </p>
                  <p style={{ fontSize: 13, color: "#444" }}>{s.outline}</p>
                </div>
              ))}

              <p style={{ marginTop: 16 }}><strong>Related Work Draft:</strong></p>
              <p style={{ fontSize: 14, color: "#333", lineHeight: 1.6, background: "#fff", padding: 12, borderRadius: 6, border: "1px solid #ddd" }}>
                {scaffold.related_work}
              </p>
            </div>
          )}

          {scaffold?.error && (
            <div style={styles.card}>
              <p style={styles.error}>{scaffold.error}</p>
            </div>
          )}

          {/* CONVENTIONS */}
          <div style={styles.card}>
            <h2 style={styles.sectionTitle}>Writing Conventions at This Venue</h2>
            <p><strong>Common contribution phrases:</strong></p>
            <div style={styles.tagRow}>
              {result.conventions.contribution_phrases.map((p, i) => (
                <span key={i} style={styles.tag}>{p}</span>
              ))}
            </div>
            <p style={{ marginTop: 12 }}><strong>Domain keywords:</strong></p>
            <div style={styles.tagRow}>
              {result.conventions.top_keywords.slice(0, 10).map((k, i) => (
                <span key={i} style={styles.tagGray}>{k}</span>
              ))}
            </div>
            <p style={{ marginTop: 12 }}>
              <strong>Avg abstract length:</strong>{" "}
              {result.conventions.abstract_structure.avg_sentence_count} sentences
            </p>
          </div>

          {/* PAPERS */}
          <div style={styles.card}>
            <h2 style={styles.sectionTitle}>
              Top Relevant Papers ({result.papers.length} of {result.total_papers_found} found)
            </h2>
            {result.papers.map((paper, i) => (
              <div key={i} style={styles.paper}>
                <p style={styles.paperTitle}>{i + 1}. {paper.title} ({paper.year})</p>
                <p style={styles.paperMeta}>
                  {paper.authors.slice(0, 3).join(", ")}
                  {paper.authors.length > 3 ? " et al." : ""} · {paper.citations} citations
                </p>
                <p style={styles.paperAbstract}>{paper.abstract?.slice(0, 200)}...</p>
                <p style={styles.citation}>{paper.citation}</p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

const styles = {
  container: { maxWidth: 900, margin: "0 auto", padding: "40px 20px", fontFamily: "Arial, sans-serif", color: "#1a1a1a" },
  title: { fontSize: 32, fontWeight: "bold", color: "#0f4c81", marginBottom: 4 },
  subtitle: { color: "#666", marginBottom: 32 },
  card: { background: "#f9f9f9", border: "1px solid #ddd", borderRadius: 8, padding: 24, marginBottom: 24 },
  row: { display: "flex", gap: 16, flexWrap: "wrap" },
  field: { flex: 1, minWidth: 200 },
  label: { display: "block", fontSize: 13, fontWeight: "bold", marginBottom: 6, color: "#333" },
  input: { width: "100%", padding: "10px 12px", borderRadius: 6, border: "1px solid #ccc", fontSize: 14, boxSizing: "border-box" },
  button: { marginTop: 16, padding: "12px 28px", background: "#0f4c81", color: "white", border: "none", borderRadius: 6, fontSize: 15, cursor: "pointer", fontWeight: "bold" },
  buttonDisabled: { marginTop: 16, padding: "12px 28px", background: "#aaa", color: "white", border: "none", borderRadius: 6, fontSize: 15, cursor: "not-allowed", fontWeight: "bold" },
  error: { color: "red", marginTop: 8 },
  sectionTitle: { fontSize: 18, fontWeight: "bold", color: "#0f4c81", marginBottom: 12 },
  list: { paddingLeft: 20 },
  listItem: { marginBottom: 6, fontSize: 13, color: "#444" },
  tagRow: { display: "flex", flexWrap: "wrap", gap: 8 },
  tag: { background: "#0f4c81", color: "white", padding: "4px 10px", borderRadius: 20, fontSize: 12 },
  tagGray: { background: "#e0e0e0", color: "#333", padding: "4px 10px", borderRadius: 20, fontSize: 12 },
  paper: { borderBottom: "1px solid #eee", paddingBottom: 16, marginBottom: 16 },
  paperTitle: { fontWeight: "bold", fontSize: 14, marginBottom: 4 },
  paperMeta: { fontSize: 12, color: "#666", marginBottom: 4 },
  paperAbstract: { fontSize: 13, color: "#444", marginBottom: 6 },
  citation: { fontSize: 12, color: "#0f4c81", fontStyle: "italic" },
};