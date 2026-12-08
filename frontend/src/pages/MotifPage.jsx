import Icon from "../components/Icon";
import BottomNav from "../components/BottomNav";

export default function MotifPage({ navigate, slug, motifCatalog }) {
  const motif = motifCatalog[slug] || motifCatalog.megamendung;
  return (
    <div className="app-shell motif-shell">
      <div className="motif-hero" style={{ background: motif.swatch }}>
        <img
          className="motif-hero-image"
          src={motif.image}
          alt=""
          aria-hidden="true"
        />
        <button
          className="hero-back"
          type="button"
          onClick={() => navigate("/result")}
          aria-label="Back to result"
        >
          <Icon name="back" />
        </button>
      </div>
      <main className="motif-detail">
        <section className="motif-heading">
          <h1>{motif.name}</h1>
          <div>
            <Icon name="pin" size={17} />
            {motif.origin}
          </div>
        </section>
        <p className="motif-description">{motif.description}</p>
        <section className="facts-card">
          {[
            ["Origin", motif.origin],
            ["Typical colours", motif.colours],
            ["Pattern", motif.pattern],
          ].map(([label, value], index) => (
            <div
              className={"fact-row" + (index < 2 ? " has-border" : "")}
              key={label}
            >
              <span>{label}</span>
              <strong>{value}</strong>
            </div>
          ))}
        </section>
        <section className="motif-note">
          <Icon name="star" />
          <div>
            <strong>How Batik Lens spots it</strong>
            <span>{motif.clue || "Details to be verified."}</span>
          </div>
        </section>
        {motif.sources?.length > 0 && (
          <section className="motif-sources" aria-label="Sources">
            <strong>Learn more</strong>
            {motif.sources.map((source) => (
              <a key={source.url} href={source.url}>
                {source.title}
              </a>
            ))}
          </section>
        )}
      </main>
      <BottomNav active="motifs" navigate={navigate} />
    </div>
  );
}
