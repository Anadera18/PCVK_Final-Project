import { useRef, useState } from "react";
import Icon from "../components/Icon";
import BottomNav from "../components/BottomNav";
import { ACCEPTED_TYPES } from "../config";
import brandLogo from "../assets/brand/batik-lens-logo.svg";
import CameraCapture from "./CameraCapture";

function cameraErrorMessage(error) {
  if (error?.name === "NotAllowedError" || error?.name === "PermissionDeniedError")
    return "Camera access was denied. Allow camera access in your browser settings, or choose a photo from your gallery.";
  if (error?.name === "NotFoundError" || error?.name === "DevicesNotFoundError")
    return "No camera was found on this device. You can choose a photo from your gallery instead.";
  if (error?.name === "NotReadableError" || error?.name === "TrackStartError")
    return "The camera could not start. It may already be in use by another app.";
  return "The camera could not be opened. You can choose a photo from your gallery instead.";
}

export default function ScanPage({ navigate, onSelect, error, motifCatalog }) {
  const motifList = Object.values(motifCatalog);
  const gallery = useRef(null);
  const deviceCamera = useRef(null);
  const cameraRequest = useRef(0);
  const cameraStream = useRef(null);
  const [cameraOpen, setCameraOpen] = useState(false);
  const [stream, setStream] = useState(null);
  const [cameraError, setCameraError] = useState("");

  const openGallery = () => {
    if (!gallery.current) return;
    gallery.current.value = "";
    gallery.current.click();
  };

  const openDeviceCamera = () => {
    if (!deviceCamera.current) return;
    deviceCamera.current.value = "";
    deviceCamera.current.click();
  };

  const change = (event) => onSelect(event.target.files?.[0]);

  async function openCamera() {
    setCameraOpen(true);
    setCameraError("");

    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError(
        "This browser cannot open the camera here. You can choose a photo from your gallery instead.",
      );
      return;
    }

    const requestId = ++cameraRequest.current;
    try {
      const nextStream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } },
        audio: false,
      });
      if (requestId !== cameraRequest.current) {
        nextStream.getTracks().forEach((track) => track.stop());
        return;
      }
      cameraStream.current = nextStream;
      setStream(nextStream);
    } catch (reason) {
      if (requestId === cameraRequest.current)
        setCameraError(cameraErrorMessage(reason));
    }
  }

  function closeCamera() {
    cameraRequest.current += 1;
    cameraStream.current?.getTracks().forEach((track) => track.stop());
    cameraStream.current = null;
    setStream(null);
    setCameraOpen(false);
  }

  function capturePhoto(file) {
    closeCamera();
    onSelect(file);
  }

  if (cameraOpen) {
    return (
      <>
        <input
          ref={gallery}
          className="visually-hidden"
          type="file"
          accept={ACCEPTED_TYPES.join(",")}
          onChange={change}
        />
        <input
          ref={deviceCamera}
          id="device-camera-input"
          className="visually-hidden"
          type="file"
          accept="image/*"
          capture="environment"
          onChange={change}
        />
        <CameraCapture
          stream={stream}
          error={cameraError}
          onClose={closeCamera}
          onChooseGallery={() => {
            closeCamera();
            openGallery();
          }}
          onUseDeviceCamera={() => {
            closeCamera();
            openDeviceCamera();
          }}
          onCapture={capturePhoto}
        />
      </>
    );
  }

  return (
    <>
      <input
        ref={gallery}
        className="visually-hidden"
        type="file"
        accept={ACCEPTED_TYPES.join(",")}
        onChange={change}
      />
      <input
        ref={deviceCamera}
        id="device-camera-input"
        className="visually-hidden"
        type="file"
        accept="image/*"
        capture="environment"
        onChange={change}
      />
      <div className="app-shell scan-shell">
        <main className="scan-main">
          <header className="brand-row">
            <div className="brand">
              <img className="brand-logo" src={brandLogo} alt="Batik Lens" />
            </div>
            <button
              className="info-button"
              type="button"
              aria-label="About Batik Lens"
              title="About Batik Lens"
              onClick={() => navigate("/about")}
            >
              <Icon name="info" />
            </button>
          </header>
          <section className="intro">
            <h1>Which batik is this?</h1>
            <p>
              Photograph a cloth and Batik Lens names its motif.
            </p>
          </section>
          <section className="scan-card">
            <div className="scan-pattern" aria-hidden="true" />
            <div className="scan-card-heading">
              <span>
                <Icon name="camera" size={24} />
              </span>
              <div>
                <strong>Scan a batik</strong>
                <small>Lay the cloth flat in good light</small>
              </div>
            </div>
            <div className="scan-actions">
              {!window.isSecureContext ? (
                <label
                  className="button button-gold"
                  htmlFor="device-camera-input"
                >
                  <Icon name="camera" size={18} />
                  Take photo
                </label>
              ) : (
                <button
                  className="button button-gold"
                  type="button"
                  onClick={openCamera}
                >
                  <Icon name="camera" size={18} />
                  Take photo
                </button>
              )}
              <button
                className="button button-outline"
                type="button"
                onClick={openGallery}
              >
                <Icon name="gallery" size={18} />
                Gallery
              </button>
            </div>
          </section>
          {error && (
            <p className="inline-error" role="alert">
              {error}
            </p>
          )}
          <section className="known-section">
            <div className="section-heading">
              <h2>Motifs it knows</h2>
              <a
                href="/motifs"
                onClick={(event) => {
                  event.preventDefault();
                  navigate("/motifs");
                }}
              >
                See all
              </a>
            </div>
            <div className="motif-strip">
              {motifList.map((motif) => (
                <a
                  className="motif-tile"
                  key={motif.slug}
                  href={`/motifs/${motif.slug}`}
                  onClick={(event) => {
                    event.preventDefault();
                    navigate(`/motifs/${motif.slug}`);
                  }}
                >
                  <img
                    className="motif-tile-image"
                    src={motif.image}
                    alt=""
                    aria-hidden="true"
                  />
                  <span>{motif.name}</span>
                </a>
              ))}
            </div>
          </section>
          <section className="tips-card">
            <strong>For best results</strong>
            <p>
              <Icon name="check" size={18} />
              Lay the cloth flat, facing the camera
            </p>
            <p>
              <Icon name="check" size={18} />
              Use daylight and avoid shadows or glare
            </p>
            <p>
              <Icon name="check" size={18} />
              Fill the frame with the pattern
            </p>
          </section>
        </main>
        <BottomNav active="scan" navigate={navigate} />
      </div>
    </>
  );
}
