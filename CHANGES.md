# Design update: light/dark themes, inner pages, new home content, corporate removed

## Round 2
- **Light mode is now the default**, with a Light/Dark button in the header (next to WhatsApp, also on phones).
  The choice is remembered in the browser. Theme colours live in `frontend/src/inner.css` (`:root` = light, `:root[data-theme="dark"]` = dark).
  Files: `src/theme.js`, `src/components/ThemeToggle.jsx`, small script in `index.html` (applies the saved theme before the page paints).
- **Popular packages** now sit right after the Welcome / Vision / Mission block, before the category strip.
- **Home button** added as the first item in the menu (the logo still goes home too).
- Small-print text (e.g. "Available from ...") now readable in light mode.
- Header floats over the hero photo only; after scrolling it becomes a solid bar so text never overlaps content.

## Look and feel (presentation only, no logic changed)
- `frontend/src/inner.css` (new, loaded last in `main.jsx`) carries the landing-page look to every other page:
  dark background, gold uppercase headings, rounded cards, gold pill buttons, dark form fields.
- Header is now dark on every page (the logo switches to `logo-light.png`); phone menu collapses behind the menu button.
- No routes, API calls, forms, filters or components were changed.

## Home page
- New section after the hero: Welcome note, Our vision, Our mission.
  - Welcome text comes from Site settings `about_text`, mission from `mission` (both editable in admin).
  - Vision text is `vision` in `frontend/src/site.jsx` (default provided, ready for an admin field later).
- Category strip now has four items: International Holidays, India Holidays, Honeymoon Packages, Family & Group Tours.
  "Family & Group Tours" opens `/packages?category=family,group` (the existing filter already accepts several values).

## Corporate removed
- Frontend: home category, About "What we offer" list, Packages "Trip type" filter, default about text, meta description.
- Backend: `Package.Category.CORPORATE`, AI planner word mapping and trip-type matching, sample corporate package, about-text defaults.
- Migrations added: `packages/0007_remove_corporate_category` (existing corporate packages become Group tours)
  and `content/0005_remove_corporate_wording` (cleans the stored about text). Run `python manage.py migrate`.

## Round 3: photos no longer cut off
- Cause: most of the 177 destination photos are tall (portrait), but cards and banners are wide, and `object-fit: cover` crops away the top and bottom.
- Package cards, package detail, Destinations and Room cards now use `components/Photo.jsx`: the whole photo is shown over a soft blurred copy of itself (styles in `inner.css`, section "photos").
- 3D gallery on destination pages shows tall, uncropped frames.
- Where a full-width banner must crop (home hero, hero thumbnails, category tiles, collage), the crop now keeps the upper part of the photo (monument tops).
- For a perfect hero, use landscape photos for the hero slides.

## Round 4: picture cards with hover details
- Package cards (Packages page, Home "Popular packages") and Destination cards are now tall picture cards: the photo fills the card, with the name and price on it. On hover or keyboard focus, the details (short description, 3 highlights, "Enquire now" / "View details") rise over the lower part of the photo. Nothing hangs outside the card and nothing shifts.
- Photos close to the card's shape fill it; very tall or very wide ones are shown whole over a soft blur, so nothing important is cut off.
- Packages list shows 3 cards across (2 on tablets, 1 on phones).
- On touch screens (no hover) the details are shown under the photo.
- Backend: the package list endpoint now also returns the first 3 highlights (additive).
- Room cards are unchanged.
- Run `python manage.py migrate` for the corporate-removal migrations.

## Round 16: landing page restyle (presentation only)
- New `frontend/src/landing.css` (loaded last in `main.jsx`): menu floats directly on the hero photo with no bar (it becomes the solid bar again once you scroll),
  pill Light/Dark and WhatsApp buttons, new hero text and button styles, destination cards with labels, glass quote bar, light and dark variants.
- `frontend/src/pages/Home.jsx`: only markup for display: a destination name label on each card and "/ 06" next to the slide number.
- No routes, links, forms, API calls, slider logic or other pages were changed.
- Dark mode accents are yellow (same as the "Get a quote" button): welcome underline, "Travel Better.", WhatsApp button and the three hero icons.
- "Get a Free Quote" button removed from the hero (both modes).
