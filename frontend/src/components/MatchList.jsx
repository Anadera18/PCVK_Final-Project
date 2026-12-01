export default function MatchList({ predictions, uncertain, motifCatalog }) {
  return (
    <section className="match-card" aria-label="Top 3 matches">
      <span className="match-heading">Top 3 matches</span>
      {predictions.slice(0, 3).map((x, i) => {
        const motif = {
          ...(motifCatalog[x.label.toLowerCase()] || {}),
          ...(x.motif || {}),
        };
        if (!motif.name) {
          motif.name = x.label;
          motif.swatch = "linear-gradient(135deg,#1B2370,#E9B44C)";
        }
        const value = Math.round(x.probability * 100);
        return (
          <div className="match-row" key={x.label}>
            <span
              className="match-thumb"
              style={{ background: motif.swatch }}
              aria-hidden="true"
            />
            <div className="match-content">
              <strong>{motif.name}</strong>
              <div className="mini-track">
                <span
                  className={i === 0 ? (uncertain ? "low" : "high") : "muted"}
                  style={{ width: value + "%" }}
                />
              </div>
            </div>
            <span className={"match-value" + (i ? " muted-text" : "")}>
              {value}%
            </span>
          </div>
        );
      })}
    </section>
  );
}
