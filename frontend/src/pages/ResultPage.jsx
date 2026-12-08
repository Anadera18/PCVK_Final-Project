import AppHeader from "../components/AppHeader";
import BottomNav from "../components/BottomNav";
import Icon from "../components/Icon";

function leadingSentences(text = "") {
  const sentences = text.match(/[^.!?]+[.!?]+/g);
  return (sentences || [text]).slice(0, 2).join(" ").trim();
}

export default function ResultPage({ navigate, result, photoUrl, motifCatalog }) {
  const best = result?.predictions?.[0];
  if (!best)
    return (
      <div className="app-shell empty-result">
        <p>No prediction is available.</p>
        <button onClick={() => navigate("/")}>Back to scan</button>
      </div>
    );
  const motif = {
    slug: best.label.toLowerCase(),
    name: best.label,
    short: "Batik motif",
    swatch: "linear-gradient(135deg,#1B2370,#E9B44C)",
    ...(motifCatalog[best.label.toLowerCase()] || {}),
    ...(best.motif || {}),
  };
  const image = photoUrl || result.images?.input;
  return (
    <div className="app-shell result-shell">
      <AppHeader title="Result" onBack={() => navigate("/")} />
      <main className="result-layout">
        <div className="result-photo-wrap">
          <div
            className="result-photo"
            style={
              image
                ? { backgroundImage: "url(" + image + ")" }
                : { background: motif.swatch }
            }
          >
            <span>Your photo</span>
          </div>
        </div>
        <div className="result-details">
          <section className="best-match">
            <span className="eyebrow">Detected motif</span>
            <h1>{motif.name}</h1>
            <div className="chips">
              <span>{motif.short}</span>
              <span>
                {motif.slug === "megamendung" ? "Mostly blue" : "Batik motif"}
              </span>
            </div>
          </section>
          <p className="result-description">
            {leadingSentences(motif.description)}
          </p>
          <div className="result-origin">
            <Icon name="pin" size={17} />
            {motif.origin}
          </div>
          <div className="result-actions">
            <button
              className="button button-indigo"
              onClick={() => navigate("/motifs/" + motif.slug)}
            >
              Learn about {motif.name}
              <Icon name="arrow" size={18} />
            </button>
            <button className="text-button" onClick={() => navigate("/")}>
              Scan another
            </button>
          </div>
        </div>
      </main>
      <BottomNav navigate={navigate} />
    </div>
  );
}
