import { useEffect, useRef, useState } from "react";
import AppHeader from "../components/AppHeader";
import Icon from "../components/Icon";

export default function CameraCapture({
  stream,
  error,
  onClose,
  onChooseGallery,
  onUseDeviceCamera,
  onCapture,
}) {
  const video = useRef(null);
  const [captureError, setCaptureError] = useState("");

  useEffect(() => {
    if (!video.current || !stream) return undefined;
    video.current.srcObject = stream;
    video.current.play().catch(() => {});
    return () => {
      if (video.current) video.current.srcObject = null;
    };
  }, [stream]);

  function capture() {
    const element = video.current;
    if (!element?.videoWidth || !element?.videoHeight) {
      setCaptureError("The camera is still starting. Please try again in a moment.");
      return;
    }

    const scale = Math.min(1, 1600 / Math.max(element.videoWidth, element.videoHeight));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(element.videoWidth * scale);
    canvas.height = Math.round(element.videoHeight * scale);
    canvas.getContext("2d").drawImage(element, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (!blob) {
          setCaptureError("The photo could not be saved. Please try again.");
          return;
        }
        onCapture(new File([blob], "batik-photo.jpg", { type: "image/jpeg" }));
      },
      "image/jpeg",
      0.9,
    );
  }

  return (
    <div className="app-shell camera-shell">
      <AppHeader title="Take a photo" onBack={onClose} />
      <main className="camera-main">
        <section className="camera-intro">
          <h1>Photograph the batik</h1>
          <p>Place the fabric in the frame, then take a clear, well-lit photo.</p>
        </section>
        <div className="camera-preview" aria-label="Live camera preview">
          {stream ? (
            <video ref={video} autoPlay playsInline muted />
          ) : (
            <div className="camera-placeholder">
              <Icon name="camera" size={34} />
              <span>{error ? "Camera unavailable" : "Starting camera…"}</span>
            </div>
          )}
          <span className="frame-corner corner-tl" />
          <span className="frame-corner corner-tr" />
          <span className="frame-corner corner-bl" />
          <span className="frame-corner corner-br" />
        </div>
        {(error || captureError) && (
          <p className="camera-error" role="alert">{captureError || error}</p>
        )}
        {error && (
          <button
            className="button button-gold"
            type="button"
            onClick={onUseDeviceCamera}
          >
            <Icon name="camera" size={18} />
            Open device camera
          </button>
        )}
        <div className="camera-actions">
          <button
            className="button button-gold"
            type="button"
            onClick={capture}
            disabled={!stream}
          >
            <Icon name="camera" size={18} />
            Capture photo
          </button>
          <button className="button button-outline" type="button" onClick={onChooseGallery}>
            <Icon name="gallery" size={18} />
            Choose from gallery
          </button>
        </div>
      </main>
    </div>
  );
}
