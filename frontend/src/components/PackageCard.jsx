import { Link } from "react-router-dom";
import { packagePrice, useCurrency, useRates } from "../currency";
import { packageImage, photoFallback } from "./pkgImage";
import Photo from "./Photo";

// Rest: the whole photo, name, length and price. Hover (or keyboard focus): the details unfold under the card.
// On phones, where there is no hover, the details are simply shown.
export default function PackageCard({ pkg, reason, badge }) {
  const code = useCurrency();
  const rates = useRates();
  const timing = pkg.duration_label || (pkg.duration_days ? `${pkg.duration_days} days` : "Duration on request");
  const price = pkg.price_on_request ? "Price on request" : `from ${packagePrice(pkg, code, rates)} per person`;
  const highlights = (pkg.highlights || []).slice(0, 3);
  return (
    <article className="card pcard">
      <Link to={`/packages/${pkg.slug}`} className="card-photo" tabIndex={-1} aria-hidden="true">
        {packageImage(pkg) ? <Photo src={packageImage(pkg)} alt="" loading="lazy" onError={(e) => photoFallback(e, pkg)} /> : <div className="ph" />}
      </Link>
      <div className="pcard-info">
        <Link to={`/packages/${pkg.slug}`} className="card-title">
          {badge && <span className={`badge ${badge.tone}`}>{badge.text}</span>}
          <h3>{pkg.title}</h3>
          <p className="meta">{timing} · {price}</p>
        </Link>
        <div className="card-more">
          {reason && <p className="sum"><b>Why it fits:</b> {reason}</p>}
          {pkg.summary && <p className="sum">{pkg.summary}</p>}
          {highlights.length > 0 && <ul className="card-highlights">{highlights.map((h) => <li key={h}>{h}</li>)}</ul>}
          <Link className="btn btn-gold btn-block" to={`/packages/${pkg.slug}#enquire`}>Enquire now</Link>
        </div>
      </div>
    </article>
  );
}
