import { useTheme } from "../theme";

export default function ThemeToggle() {
  const [theme, toggle] = useTheme();
  const toDark = theme === "light";
  return (
    <button type="button" className="theme-toggle" onClick={() => toggle()} aria-label={toDark ? "Switch to dark mode" : "Switch to light mode"} title={toDark ? "Switch to dark mode" : "Switch to light mode"}>
      <span aria-hidden="true">{toDark ? "☾" : "☀"}</span> {toDark ? "Dark" : "Light"}
    </button>
  );
}
