// Shows a whole photo, never cropped. Most destination photos are tall (portrait), so instead of cutting them to fit a
// wide box, the photo is shown in full over a soft, blurred copy of itself that fills the rest of the frame.
export default function Photo({ src, alt = "", className = "", loading, onError }) {
  return (
    <span className={`photo ${className}`.trim()} style={{ "--photo": `url("${src}")` }}>
      <img
        src={src}
        alt={alt}
        loading={loading}
        onError={onError}
        onLoad={(e) => {
          const img = e.currentTarget, box = img.parentNode, r = img.naturalWidth / img.naturalHeight;
          box.style.setProperty("--photo", `url("${img.currentSrc}")`);
          // close to the frame's shape: fill it (trims a sliver at most); otherwise show the whole photo over the blur
          box.dataset.fit = r >= 0.64 && r <= 1.05 ? "fill" : "whole";
        }}
      />
    </span>
  );
}
