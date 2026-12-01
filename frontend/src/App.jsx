import { useEffect, useRef, useState } from "react";
import { getMotifs, predictImage } from "./api";
import {
  ACCEPTED_TYPES,
  LOW_CONFIDENCE_THRESHOLD,
  MAX_FILE_SIZE,
} from "./config";
import ScanPage from "./pages/ScanPage";
import AnalysingPage from "./pages/AnalysingPage";
import ResultPage from "./pages/ResultPage";

import MotifPage from "./pages/MotifPage";
import MotifGalleryPage from "./pages/MotifGalleryPage";
import AboutPage from "./pages/AboutPage";
import { motifs as fallbackMotifs } from "./data/motifs";
export default function App() {
  const [route, setRoute] = useState(location.pathname);
  const [file, setFile] = useState(null);
  const [photoUrl, setPhotoUrl] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [stage, setStage] = useState(0);
  const [requestId, setRequestId] = useState(0);
  const [motifCatalog, setMotifCatalog] = useState(fallbackMotifs);
  const request = useRef(null);
  const navigate = (path) => {
    if (location.pathname !== path) history.pushState({}, "", path);
    setRoute(path);
  };
  useEffect(() => {
    const onPop = () => setRoute(location.pathname);
    addEventListener("popstate", onPop);
    return () => removeEventListener("popstate", onPop);
  }, []);
  useEffect(() => {
    let active = true;
    getMotifs()
      .then(({ motifs: remoteMotifs = [] }) => {
        if (!active) return;
        setMotifCatalog(
          Object.fromEntries(
            remoteMotifs.map((motif) => [
              motif.slug,
              { ...fallbackMotifs[motif.slug], ...motif },
            ]),
          ),
        );
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    if (route !== "/analysing" || !file || error) return;
    let active = true;
    const timer = setInterval(
      () => setStage((value) => Math.min(value + 1, 3)),
      650,
    );
    let pending = request.current;
    if (!pending || pending.id !== requestId) {
      pending = { id: requestId, promise: predictImage(file) };
      request.current = pending;
    }
    pending.promise
      .then((data) => {
        if (!active) return;
        setResult(data);
        const confidence = data.predictions?.[0]?.probability || 0;
        navigate(
          confidence < LOW_CONFIDENCE_THRESHOLD
            ? "/result/uncertain"
            : "/result",
        );
      })
      .catch((reason) => {
        if (active)
          setError(
            reason.message || "Could not analyse this image. Please try again.",
          );
      });
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [route, file, error, requestId]);
  useEffect(
    () => () => {
      if (photoUrl) URL.revokeObjectURL(photoUrl);
    },
    [photoUrl],
  );
  function selectImage(selected) {
    if (!selected) return;
    setError("");
    if (!ACCEPTED_TYPES.includes(selected.type)) {
      setError(
        "Unsupported file type. Please choose a JPG, PNG, BMP, or WEBP image.",
      );
      return;
    }
    if (selected.size > MAX_FILE_SIZE) {
      setError("File is too large (max 5 MB).");
      return;
    }
    setPhotoUrl(URL.createObjectURL(selected));
    setFile(selected);
    setResult(null);
    setStage(0);
    setRequestId((value) => value + 1);
    request.current = null;
    navigate("/analysing");
  }
  function retry() {
    setError("");
    setStage(0);
    setRequestId((value) => value + 1);
    request.current = null;
  }
  if (route === "/analysing")
    return (
      <AnalysingPage
        navigate={navigate}
        stage={stage}
        error={error}
        onRetry={retry}
        photoUrl={photoUrl}
      />
    );
  if (route === "/result" || route === "/result/uncertain")
    return (
      <ResultPage
        navigate={navigate}
        result={result}
        photoUrl={photoUrl}
        uncertain={route === "/result/uncertain"}
        motifCatalog={motifCatalog}
      />
    );
  if (route === "/motifs" || route === "/motifs/")
    return <MotifGalleryPage navigate={navigate} motifCatalog={motifCatalog} />;
  if (route === "/about" || route === "/about/")
    return <AboutPage navigate={navigate} />;
  if (route.startsWith("/motifs/"))
    return (
      <MotifPage
        navigate={navigate}
        slug={route.split("/")[2]}
        motifCatalog={motifCatalog}
      />
    );
  return (
    <ScanPage
      navigate={navigate}
      onSelect={selectImage}
      error={error}
      motifCatalog={motifCatalog}
    />
  );
}
