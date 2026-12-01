import AppHeader from "../components/AppHeader";
import BottomNav from "../components/BottomNav";
import Icon from "../components/Icon";
import MatchList from "../components/MatchList";

export default function ResultPage({
  navigate,
  result,
  photoUrl,
  uncertain = false,
  motifCatalog,
}) {
  const predictions = result?.predictions || [];
  const best = predictions[0];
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
  const percent = Math.round(best.probability * 100);
  const image = photoUrl || result.images?.input;
  return (
    <div className="app-shell result-shell">
      <AppHeader title="Result" onBack={() => navigate("/")} />
      <main className={"result-layout" + (uncertain ? " is-uncertain" : "")}>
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
          {uncertain && (
            <aside className="uncertain-note">
              <Icon name="info" />
              <div>
                <strong>We found a possible match</strong>
                <p>
                  The closest pattern is shown below. A flat, well-lit photo may
                  help Batik Lens find a clearer match.
                </p>
              </div>
            </aside>
          )}
          <section className="best-match">
            <span className="eyebrow">
              {uncertain ? "Closest match" : "Best match"}
            </span>
            <h1>
              {uncertain ? "Possibly " : ""}
              {motif.name}
            </h1>
            {!uncertain && (
              <div className="chips">
                <span>{motif.short}</span>
                <span>
                  {motif.slug === "megamendung" ? "Mostly blue" : "Batik motif"}
                </span>
              </div>
            )}
          </section>
          <section className={"confidence" + (uncertain ? " low" : "")}>
            <div>
              <span>Confidence</span>
              <strong>{percent}%</strong>
            </div>
            <div className="confidence-track">
              <span style={{ width: percent + "%" }} />
            </div>
          </section>
          <MatchList
            predictions={predictions}
            uncertain={uncertain}
            motifCatalog={motifCatalog}
          />
          <div className="result-actions">
            <button
              className="button button-indigo"
              onClick={() => navigate("/motifs/" + motif.slug)}
            >
              {uncertain
                ? "See " + motif.name + " anyway"
                : "Learn about " + motif.name}
              <Icon name="arrow" size={18} />
            </button>
            <button className="text-button" onClick={() => navigate("/")}>
              {uncertain ? "Retake photo" : "Scan another"}
            </button>
          </div>
        </div>
      </main>
      <BottomNav navigate={navigate} />
    </div>
  );
}
