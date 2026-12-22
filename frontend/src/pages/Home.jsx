import { TOOLS, ToolCards } from "./PlanningTools";
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getPackages } from "../api";
import { useDocumentTitle } from "../hooks";
import PackageCard from "../components/PackageCard";
import WhatsAppButton from "../components/WhatsAppButton";
import SearchBox from "../components/SearchBox";
import "./home.css";
import { DESTINATIONS, slugOf } from "../data/destinations";
const pick = (to) => TOOLS.find(([, path]) => path === to);
const HOME_TOOLS = ["/rooms/new", "/quiz", "/find"].map(pick);
const SLIDES = [
  ["switzerland", "Switzerland", "Snow peaks, clear lakes and mountain railways."],
  ["indonesia-bali", "Bali", "Rice terraces, sea temples and slow beach days."],
  ["egypt", "Egypt", "Pyramids, desert skies and the river Nile."],
  ["maldives", "Maldives", "Blue lagoons and quiet island stays."],
  ["japan", "Japan", "Temples, gardens and bright city nights."],
  ["india", "India", "Hills, backwaters, forts and coastlines."],
];
const KINDS = [
  ["International Holidays", "/packages?region=international", "western-europe"],
  ["India Holidays", "/packages?region=india", "india"],
  ["Honeymoon Packages", "/packages?category=honeymoon", "maldives"],
  ["Family & Group Tours", "/packages?category=family,group", "singapore-5"],
];

export default function Home() {
  useDocumentTitle("", "Personal holiday planning across India and abroad for families, couples and groups.");
  const navigate = useNavigate();
  const [popular, setPopular] = useState([]);
  const [q, setQ] = useState({ destination: "", month: "", travellers: "" });

  useEffect(() => {
    getPackages({ featured: "1" })
      .then((f) => (f.length ? setPopular(f.slice(0, 3)) : getPackages().then((a) => setPopular(a.slice(0, 3)))))
      .catch(() => {});
  }, []);

  const [slide, setSlide] = useState(0);
  const move = (n) => setSlide((i) => (i + n + SLIDES.length) % SLIDES.length);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const t = setTimeout(() => move(1), 6000);
    return () => clearTimeout(t);
  }, [slide]);
  const [file, title, text] = SLIDES[slide];
  const found = DESTINATIONS.find((d) => slugOf(d.name) === file);

  const onSearch = (e) => {
    e.preventDefault();
    const p = new URLSearchParams();
    if (q.destination) p.set("destination", q.destination);
    if (q.month) p.set("month", q.month);
    if (q.travellers) p.set("travellers", q.travellers);
    navigate(`/contact?${p}`);
  };

  return (
    <>
      <section className="hero-x">
        <img key={file} className="hero-bg" src={`/destinations/${file}.jpg`} alt="" />
        <div className="hero-copy hc">
          <p className="hc-hi">Welcome to <b>ASI Holidays</b></p>
          <h1>Discover More.<span>Travel Better.</span></h1>
          <p className="hc-sub">Where every journey begins with your dreams.</p>
          <ul><li><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M21 16v-2l-8-5V3.500a1.500 1.500 0 0 0-3 0V9l-8 5v2l8-2.500V19l-2 1.500V22l3.500-1 3.500 1v-1.500L13 19v-5.500z"/></svg><em>Personalised<br/>Holidays</em></li><li><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M12 2 4 5v6c0 5 3.500 9.500 8 11 4.500-1.500 8-6 8-11V5zm-1 14-4-4 1.500-1.500L11 13l5-5 1.500 1.500z"/></svg><em>Trusted<br/>Service</em></li><li><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zm7.500 0a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM9 13c-3 0-7 1.500-7 4.500V20h14v-2.500C16 14.500 12 13 9 13zm8 0h-1c1.500 1 2 2.500 2 4.500V20h4v-2.500c0-3-3-4.500-5-4.500z"/></svg><em>For Individuals,<br/>Families &amp; Groups</em></li></ul>
          <div className="hc-btns"><Link className="round" to="/about">About Us ›</Link><Link className="round" to={found ? `/destinations/${file}` : "/destinations"}>Discover {title} ›</Link></div>
        </div>
        <div className="hero-side">
          <div className="thumbs">
            {[1, 2, 3, 4].map((n) => {
              const i = (slide + n) % SLIDES.length;
              return <button key={SLIDES[i][0]} onClick={() => setSlide(i)} aria-label={`Show ${SLIDES[i][1]}`}><img src={`/destinations/${SLIDES[i][0]}.jpg`} alt="" /><span className="lab"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.500a2.500 2.500 0 1 1 0-5 2.500 2.500 0 0 1 0 5z"/></svg>{SLIDES[i][1]}</span></button>;
            })}
          </div>
          <div className="controls">
            <button onClick={() => move(-1)} aria-label="Previous destination">‹</button>
            <button onClick={() => move(1)} aria-label="Next destination">›</button>
            <span className="bar"><i style={{ width: `${((slide + 1) / SLIDES.length) * 100}%` }} /></span>
            <b>{String(slide + 1).padStart(2, "0")}<small> / {String(SLIDES.length).padStart(2, "0")}</small></b>
          </div>
        </div>
            <form className="pill quote" onSubmit={onSearch}>
              <label>Destination<input value={q.destination} onChange={(e) => setQ({ ...q, destination: e.target.value })} placeholder="e.g. Kerala" /></label>
              <label>Month<input value={q.month} onChange={(e) => setQ({ ...q, month: e.target.value })} placeholder="e.g. December" /></label>
              <label>Travellers<input type="number" min="1" value={q.travellers} onChange={(e) => setQ({ ...q, travellers: e.target.value })} placeholder="e.g. 4" /></label>
              <button className="btn btn-gold">Get a quote</button>
            </form>
      </section>

      <section className="popular" aria-labelledby="popular-h">
        <h2 id="popular-h">Popular packages</h2>
        {popular.length ? <div className="grid">{popular.map((p) => <PackageCard key={p.id} pkg={p} />)}</div> : <p>Packages coming soon.</p>}
        <p><Link to="/packages" className="link">Browse all packages</Link></p>
      </section>

      <section className="wonder">
        <h2>Find your kind of holiday</h2>
        <p>India and abroad, for couples, families and groups.</p>
        <div className="kinds">
          {KINDS.map(([label, to, photo]) => (
            <Link key={label} to={to} className="kind"><img className="kind-img" src={`/destinations/${photo}.jpg`} alt="" loading="lazy" /><h3>{label}</h3></Link>
          ))}
        </div>
      </section>

      <section className="perfect">
        <div>
          <h2>Here’s a holiday made perfect for you</h2>
        <WhatsAppButton variant="ghost" label="Chat on WhatsApp" message="Hi ASI Global Travel, I'd like to plan a trip." />
      <div className="chooser">
        <label htmlFor="pick">Holiday anywhere →</label>
        <select id="pick" value="" onChange={(e) => navigate(`/destinations/${slugOf(e.target.value)}`)}>
          <option value="" disabled>Choose a destination</option>
          {DESTINATIONS.map((x) => <option key={x.name}>{x.name}</option>)}
        </select>
      </div>

        </div>
        <div className="collage" aria-hidden="true">
          {["kenya", "greece", "italy"].map((f) => <img key={f} src={`/destinations/${f}.jpg`} alt="" loading="lazy" />)}
        </div>
      </section>

      <section className="offer-x">
        <h2>What we offer</h2>
        <div>
          {[["✦", "Personal service", "Your holiday planned for you, not picked from a list."], ["☏", "Any-language support", "Message us on WhatsApp in your own language."], ["✓", "Every quote checked", "A consultant reviews each quote before it reaches you."], ["✈", "India and abroad", "Vegetarian, Jain and Halal food needs welcome."]].map(([icon, h, t]) => <article key={h}><span aria-hidden="true">{icon}</span><h3>{h}</h3><p>{t}</p></article>)}
        </div>
      </section>

      <div className="lower">
      <section className="section"><div className="wrap"><h2>Search holidays</h2><SearchBox /></div></section>
      <section className="section">
        <div className="wrap">
          <h2>Plan your trip</h2>
          <ToolCards tools={HOME_TOOLS} />
          <p><Link className="link" to="/planning-tools">See all planning tools</Link></p>
        </div>
      </section>

      </div>

      <section className="band">
        <div className="wrap band-row">
          <div>
            <h2>Plan your trip on WhatsApp</h2>
            <p>Message us in your own language. A consultant checks every quote before it reaches you.</p>
          </div>
          <WhatsAppButton variant="gold" label="Chat on WhatsApp" message="Hi ASI Global Travel, I'd like to plan a trip." />
        </div>
      </section>
    </>
  );
}