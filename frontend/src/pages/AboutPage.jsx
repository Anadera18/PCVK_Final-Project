import AppHeader from "../components/AppHeader";
import BottomNav from "../components/BottomNav";
import { motifList } from "../data/motifs";

const features = [
  {
    number: "01",
    title: "Texture",
    detail: "GLCM and LBP describe repeating shapes, edges, and fine detail.",
  },
  {
    number: "02",
    title: "Colour",
    detail: "An HSV histogram summarizes the colours across the cloth.",
  },
  {
    number: "03",
    title: "Prediction",
    detail: "A Random Forest compares those signals with learned examples.",
  },
];

export default function AboutPage({ navigate }) {
  return (
    <div className="app-shell about-shell">
      <AppHeader title="About Batik Lens" onBack={() => navigate("/")} />
      <main className="about-main">
        <section className="about-intro">
          <span className="about-kicker">A computer vision course project</span>
          <h1>Helping you recognize batik patterns.</h1>
          <p>
            Batik Lens looks at a photo of cloth and suggests which Indonesian
            batik motif it most resembles.
          </p>
        </section>

        <section className="about-section" aria-labelledby="about-process-title">
          <div className="about-section-heading">
            <span>HOW IT WORKS</span>
            <h2 id="about-process-title">From photo to pattern</h2>
          </div>
          <div className="about-feature-list">
            {features.map((feature) => (
              <article className="about-feature" key={feature.number}>
                <span className="about-feature-number">{feature.number}</span>
                <div>
                  <h3>{feature.title}</h3>
                  <p>{feature.detail}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="about-section" aria-labelledby="about-motifs-title">
          <div className="about-section-heading">
            <span>FIVE MOTIFS</span>
            <h2 id="about-motifs-title">What it recognizes</h2>
          </div>
          <div className="about-motif-links">
            {motifList.map((motif) => (
              <a
                href={`/motifs/${motif.slug}`}
                key={motif.slug}
                onClick={(event) => {
                  event.preventDefault();
                  navigate(`/motifs/${motif.slug}`);
                }}
              >
                <img
                  className="about-motif-swatch"
                  src={motif.image}
                  alt=""
                  aria-hidden="true"
                />
                {motif.name}
              </a>
            ))}
          </div>
        </section>

        <aside className="about-limitations">
          <strong>About these results</strong>
          <p>
            The project uses 238 usable images across five classes. Similar
            geometric motifs can be difficult to distinguish, and a pattern
            outside these five classes may still receive a prediction. Treat
            predictions as a guide, not as authentication.
          </p>
        </aside>
      </main>
      <BottomNav active="about" navigate={navigate} />
    </div>
  );
}
