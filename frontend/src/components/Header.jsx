import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import Brand from "./Brand";
import CurrencySelect from "./CurrencySelect";
import DestinationsMenu from "./DestinationsMenu";
import ThemeToggle from "./ThemeToggle";
import WhatsAppButton from "./WhatsAppButton";
import { useTheme } from "../theme";

const LINKS = [["India holidays", "/packages?region=india"], ["International", "/packages?region=international"], ["Plan with AI", "#ask-asi"], ["Contact", "/contact"]];
const MORE = [["All planning tools", "/planning-tools"], ["Honeymoon", "/packages?category=honeymoon"], ["Group tours", "/packages?category=group"], ["My account", "/account"]];

export default function Header() {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  const home = pathname === "/";
  const [theme] = useTheme();
  // On the home page the header floats over the hero photo; everywhere else it is a solid bar.
  const [overHero, setOverHero] = useState(home);
  useEffect(() => {
    if (!home) return setOverHero(false);
    const check = () => {
      const el = document.querySelector(".hero-x");
      if (!el) return setOverHero(false);
      const r = el.getBoundingClientRect();
      setOverHero(r.top <= 40 && r.bottom > 40);
    };
    check();
    window.addEventListener("scroll", check, { passive: true });
    return () => window.removeEventListener("scroll", check);
  }, [home]);
  const tone = overHero || theme === "dark" ? "dark" : "light";
  return (
    <header className={`header tone-${tone}${home ? " on-home" : ""}${overHero ? " over-hero" : ""}`}>
      <div className="wrap header-row">
        <nav className={open ? "nav open" : "nav"} aria-label="Main">
          <Link to="/" className={home ? "active" : ""} aria-current={home ? "page" : undefined} onClick={() => setOpen(false)}>Home</Link>
          <DestinationsMenu onNavigate={() => setOpen(false)} />
          {LINKS.map(([label, to]) => (
            <Link key={label} to={to} onClick={() => setOpen(false)}>{label}</Link>
          ))}
          <details className="more" onClick={(e) => { if (e.target.closest("a")) { e.currentTarget.open = false; setOpen(false); } }}>
            <summary>More</summary>
            <div>{MORE.map(([label, to]) => <Link key={to} to={to}>{label}</Link>)}<CurrencySelect /></div>
          </details>
        </nav>
        <Brand />
        <div className="header-actions">
          <ThemeToggle />
          <WhatsAppButton className="header-wa" message="Hi ASI Global Travel, I'd like help planning a holiday." />
        </div>
        <button className="burger" aria-label="Menu" aria-expanded={open} onClick={() => setOpen(!open)}>≡</button>
      </div>
    </header>
  );
}
