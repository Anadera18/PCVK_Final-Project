import megamendungImage from "../assets/motifs/megamendung.jpg";
import parangImage from "../assets/motifs/parang.jpg";
import celupImage from "../assets/motifs/celup.jpg";
import lasemImage from "../assets/motifs/lasem.jpg";
import sidomuktiImage from "../assets/motifs/sidomukti.jpg";

export const motifs = {
  megamendung: {
    slug: "megamendung",
    name: "Megamendung",
    origin: "Cirebon, West Java",
    description: "Layered cloud forms create a flowing, continuous pattern.",
    colours: "Often blue; colours vary by design",
    pattern: "Layered curved cloud bands",
    short: "Curved cloud bands",
    image: megamendungImage,
    swatch:
      "repeating-radial-gradient(circle at 50% 120%,#1F3A8A 0 9px,#8FB3E8 9px 14px,#2F5BB8 14px 24px,#DCE8FA 24px 28px)",
  },
  parang: {
    slug: "parang",
    name: "Parang",
    origin: "Yogyakarta, Java",
    description: "A repeating diagonal design built from connected S-like forms.",
    colours: "Varies by design",
    pattern: "Repeating diagonal lines",
    short: "Repeating diagonal lines",
    image: parangImage,
    swatch:
      "repeating-linear-gradient(135deg,#5B341B 0 12px,#E8D2A8 12px 16px,#8A5430 16px 30px,#E8D2A8 30px 33px)",
  },
  celup: {
    slug: "celup",
    name: "Celup",
    origin: "Indonesia; regional styles vary",
    description: "Dye-resist techniques create bold rings and irregular colour fields.",
    colours: "Often high-contrast and multicoloured",
    pattern: "Dye-resist circles and colour fields",
    short: "Dye-resist colour patterns",
    image: celupImage,
    swatch:
      "radial-gradient(circle at 25% 25%,#F4B942 0 12%,transparent 13%),radial-gradient(circle at 70% 60%,#BD2C5A 0 17%,transparent 18%),#1F3A8A",
  },
  lasem: {
    slug: "lasem",
    name: "Lasem",
    origin: "Lasem, Central Java",
    description: "A detailed coastal batik tradition with rich decorative compositions.",
    colours: "Often red, blue, brown, and cream",
    pattern: "Detailed floral and decorative forms",
    short: "Detailed coastal batik",
    image: lasemImage,
    swatch:
      "repeating-radial-gradient(circle at 30% 35%,#B23A32 0 7px,#E8D2A8 8px 12px,#163C77 13px 20px,#7C3A22 21px 28px)",
  },
  sidomukti: {
    slug: "sidomukti",
    name: "Sidomukti",
    origin: "Surakarta and Yogyakarta, Java",
    description: "Ordered geometric panels use symmetrical ornamental forms.",
    colours: "Often brown, cream, and indigo",
    pattern: "Symmetrical geometric ornamental panels",
    short: "Symmetrical ornamental panels",
    image: sidomuktiImage,
    swatch:
      "repeating-conic-gradient(from 45deg,#3F281C 0 25%,#E5D0A5 25% 50%,#213C74 50% 75%,#A55A2A 75% 100%) 0 0/34px 34px",
  },
};

export const motifList = Object.values(motifs);
