import AppHeader from "../components/AppHeader";
import BottomNav from "../components/BottomNav";
export default function MotifGalleryPage({ navigate, motifCatalog }) {
  const motifList = Object.values(motifCatalog);
  return (
    <div className="app-shell motif-gallery-shell">
      <AppHeader title="Motifs" onBack={() => navigate("/")} />
      <main className="gallery-main">
        <div className="gallery-intro">
          <h1>Explore batik motifs</h1>
          <p>Browse the patterns Batik Lens can recognize.</p>
        </div>
        <div className="motif-grid" aria-label="Recognized batik motifs">
          {motifList.map((motif) => (
            <a
              className="motif-card"
              href={`/motifs/${motif.slug}`}
              key={motif.slug}
              onClick={(event) => {
                event.preventDefault();
                navigate(`/motifs/${motif.slug}`);
              }}
            >
              <img
                className="motif-card-image"
                src={motif.image}
                alt=""
                aria-hidden="true"
              />
              <span className="motif-card-copy">
                <strong>{motif.name}</strong>
                <span>{motif.short}</span>
              </span>
            </a>
          ))}
        </div>
      </main>
      <BottomNav active="motifs" navigate={navigate} />
    </div>
  );
}
