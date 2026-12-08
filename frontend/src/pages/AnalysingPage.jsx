import AppHeader from "../components/AppHeader";

import Icon from "../components/Icon";
const steps = [
  ["Prepare image", "Resize, reduce noise, even out contrast"],
  ["Texture features", "GLCM and LBP"],
  ["Colour features", "HSV colour histogram"],
  ["Match the motif", "Random Forest classifier"],
];
export default function AnalysingPage({
  navigate,
  stage,
  error,
  onRetry,
  photoUrl,
}) {
  return (
    <div className="app-shell analysing-shell">
      <AppHeader
        title={"Step " + Math.min(stage + 1, 4) + " of 4"}
        onBack={() => navigate("/")}
        dark
      />
      <div
        className="analysis-photo"
        style={photoUrl ? { backgroundImage: "url(" + photoUrl + ")" } : {}}
      >
        <span className="scan-line" aria-hidden="true" />
        <i className="frame-corner corner-tl" />
        <i className="frame-corner corner-tr" />
        <i className="frame-corner corner-bl" />
        <i className="frame-corner corner-br" />
      </div>
      <section className="analysis-intro">
        <h1>Reading the pattern</h1>
        <p>
          Batik Lens looks at texture and colour, then matches the motif. This
          takes a few seconds.
        </p>
      </section>
      <section className="steps-card" aria-label="Analysis progress">
        {steps.map(([title, detail], index) => (
          <div
            className={
              "step-row " +
              (index < stage ? "done" : index === stage ? "current" : "")
            }
            key={title}
          >
            <span className="step-dot">
              {index < stage ? (
                <Icon name="check" size={15} />
              ) : index === stage ? (
                <i />
              ) : null}
            </span>
            <div>
              <strong>{title}</strong>
              <span>{detail}</span>
            </div>
          </div>
        ))}
      </section>
      {error ? (
        <div className="analysis-error" role="alert">
          <p>{error}</p>
          <button className="button button-gold" onClick={onRetry}>
            Try again
          </button>
        </div>
      ) : (
        <button className="cancel-link" onClick={() => navigate("/")}>
          Cancel
        </button>
      )}
    </div>
  );
}
