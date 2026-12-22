import { useEffect, useState } from "react";

// Light is the default. The choice is remembered in the browser. The same value is set on <html data-theme="...">
// by a small script in index.html before the page paints, so there is no flash.
const KEY = "asi-theme";
const listeners = new Set();

export function getTheme() {
  return document.documentElement.dataset.theme === "dark" ? "dark" : "light";
}

export function setTheme(next) {
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem(KEY, next); } catch (e) { /* private mode: the choice just lasts for this visit */ }
  listeners.forEach((f) => f(next));
}

export function useTheme() {
  const [theme, set] = useState(getTheme);
  useEffect(() => {
    listeners.add(set);
    return () => listeners.delete(set);
  }, []);
  return [theme, (t) => setTheme(t || (getTheme() === "dark" ? "light" : "dark"))];
}
