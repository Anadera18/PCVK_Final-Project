export const motifs = {
  parang: {
    slug: "parang",
    name: "Parang",
    origin: "Details to be verified",
    description: "Details to be verified.",
    colours: "Details to be verified",
    pattern: "Details to be verified",
    short: "Repeating diagonal lines",
    swatch:
      "repeating-linear-gradient(135deg,#5B341B 0 12px,#E8D2A8 12px 16px,#8A5430 16px 30px,#E8D2A8 30px 33px)",
  }, // TODO: verify copy

  kawung: {
    slug: "kawung",
    name: "Kawung",
    origin: "Details to be verified",
    description: "Details to be verified.",
    colours: "Details to be verified",
    pattern: "Details to be verified",
    short: "Symmetric oval forms",
    swatch:
      "radial-gradient(circle at center,#F0DFC0 0 26%,#6B3F22 27% 52%,#E8D2A8 53% 100%) 0 0/30px 30px",
  }, // TODO: verify copy

  megamendung: {
    slug: "megamendung",
    name: "Megamendung",
    origin: "Cirebon, West Java",
    description: [
      "Mega mendung means rain cloud in Indonesian.",
      "The motif layers curving cloud bands, usually shaded from light to dark",
      "in one colour. It is commonly read as a symbol of calm and patience.",
    ].join(" "),
    colours: "Blue, sometimes red",
    pattern: "Curved, flowing bands",
    short: "Curved cloud bands",
    clue: "A wavy, curved texture together with a strong blue colour.",
    swatch:
      "repeating-radial-gradient(circle at 50% 120%,#1F3A8A 0 9px,#8FB3E8 9px 14px,#2F5BB8 14px 24px,#DCE8FA 24px 28px)",
  },

  cendrawasih: {
    slug: "cendrawasih",
    name: "Cendrawasih",
    origin: "Details to be verified",
    description: "Details to be verified.",
    colours: "Details to be verified",
    pattern: "Details to be verified",
    short: "Floral and fauna shapes",
    swatch: [
      "radial-gradient(circle at 30% 30%,#E9B44C 0 18%,transparent 19%),",
      "radial-gradient(circle at 70% 60%,#D6452B 0 20%,transparent 21%),",
      "radial-gradient(circle at 40% 85%,#1F7A6B 0 16%,transparent 17%),",
      "#1B2370",
    ].join(""),
  }, // TODO: verify copy

  ceplok: {
    slug: "ceplok",
    name: "Ceplok",
    origin: "Details to be verified",
    description: "Details to be verified.",
    colours: "Details to be verified",
    pattern: "Details to be verified",
    short: "Geometric rosette",
    swatch:
      "repeating-conic-gradient(from 22.5deg at 50% 50%,#5B341B 0 22.5deg,#E8D2A8 22.5deg 45deg) 0 0/36px 36px",
  }, // TODO: verify copy
};

export const motifList = Object.values(motifs);
