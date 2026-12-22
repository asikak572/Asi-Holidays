import re

from django.db.models import Q
from django.utils import timezone

from content.faq_matching import best_faq
from content.models import FAQ, PolicyPage, SiteSettings
from growth.models import Offer
from packages.models import Package

WELCOME = "Welcome sir/madam, we are ASI Global Travel. How can I help you plan your trip today?"
THANKS_REPLY = "You're welcome sir/madam. Is there anything else I can help you with?"
BYE_REPLY = "Thank you for choosing ASI Global Travel. Have a wonderful day!"

GREETINGS = {"hi", "hii", "hiii", "hello", "hey", "hai", "hola", "namaste", "vanakkam",
             "good morning", "good afternoon", "good evening"}
THANKS_WORDS = {"thanks", "thank", "thankyou", "thx", "nandri", "dhanyavad"}
BYE_WORDS = {"bye", "goodbye"}

# Anything about seasons, weather, visas etc. goes to the model
GENERAL_PHRASES = ["best time", "best season", "when to go", "which month", "weather", "season",
                   "climate", "visa", "currency", "language", "temperature", "rain"]

# Asking for a real person goes to the model, which saves the enquiry and alerts staff
HANDOFF_VERBS = {"speak", "talk", "connect", "call"}
HANDOFF_TARGETS = {"person", "human", "agent", "executive", "representative", "someone", "team", "staff", "manager"}

CONTACT_WORDS = {"contact", "phone", "email", "address", "office", "reach", "whatsapp", "mail", "location"}
POLICY_WORDS = {"policy", "policies", "terms", "privacy", "cancellation", "cancel", "refund", "refunds",
                "condition", "conditions"}
OFFER_WORDS = {"offer", "offers", "discount", "discounts", "deal", "deals", "sale", "promo", "promotion"}

CATEGORY_WORDS = {"honeymoon": "honeymoon", "family": "family", "group": "group",
                  "custom": "custom", "customised": "custom", "customized": "custom"}
REGION_WORDS = {"india": "india", "indian": "india", "international": "international",
                "abroad": "international", "foreign": "international"}
DIET_WORDS = {"vegetarian": "suits_vegetarian", "jain": "suits_jain", "halal": "suits_halal",
              "kids": "suits_kids", "children": "suits_kids", "seniors": "suits_seniors", "senior": "suits_seniors"}
SUIT_LABELS = {"suits_vegetarian": "Vegetarian food", "suits_jain": "Jain food", "suits_halal": "Halal food",
               "suits_kids": "Good for kids", "suits_seniors": "Good for seniors"}

PACKAGE_WORDS = {"package", "packages", "tour", "tours", "holiday", "holidays", "trip", "trips", "price",
                 "prices", "cost", "itinerary", "details", "detail", "include", "includes", "inclusions",
                 "exclusions", "options", "show", "list", "budget", "destination", "destinations", "places",
                 "highlights", "notes", "summary"} | set(CATEGORY_WORDS) | set(REGION_WORDS) | set(DIET_WORDS)
DETAIL_WORDS = {"itinerary", "details", "detail", "include", "includes", "inclusions", "exclusions",
                "highlights", "notes", "summary", "day"}
BUDGET_WORDS = {"budget", "under", "below", "within", "upto", "max", "maximum", "less"}

STOP = {"the", "and", "for", "with", "what", "which", "your", "you", "have", "any", "are", "tell", "about",
        "can", "please", "give", "some", "want", "need", "who", "how", "much", "all", "our", "me", "is", "of",
        "to", "in", "on", "a", "an", "do", "does", "it", "this", "that", "there", "will", "would", "like",
        "info", "information", "book", "booking", "plan", "best", "good", "nice", "new", "cheap",
        "under", "below", "within", "upto", "max", "maximum", "less", "budget", "days", "day", "nights", "night"}


# ---------- helpers ----------

def _words(text):
    return re.findall(r"[a-z]+", (text or "").lower())


def _published():
    return Package.objects.filter(is_published=True)


def _duration(p):
    return p.duration_label or f"{p.duration_days} days"


def _price(p):
    if p.price_on_request:
        return "price on request"
    return f"{p.price_currency} {p.price_from:,.0f} per person"


def _line(p):
    return f"- {p.title} ({_duration(p)}), {_price(p)}, {p.get_category_display()}"


def _lines(text):
    return [l.strip() for l in (text or "").splitlines() if l.strip()]


def _budget(text):
    cleaned = re.sub(r"\d+\s*(?:days?|nights?)", " ", text.lower())
    values = []
    for num, unit in re.findall(r"(\d+(?:\.\d+)?)\s*(k|lakhs?|l)?\b", cleaned):
        v = float(num)
        if unit == "k":
            v *= 1000
        elif unit in ("lakh", "lakhs", "l"):
            v *= 100000
        values.append(int(v))
    return max(values) if values else None


def _details(p):
    out = [p.title, f"Duration: {_duration(p)}", f"Price: {_price(p)}", f"Trip type: {p.get_category_display()}"]
    if p.departure_cities:
        out.append(f"Departure from: {p.departure_cities}")
    if p.summary:
        out.append(p.summary)
    for label, text in (("Highlights", p.highlights), ("Itinerary", p.itinerary), ("Includes", p.inclusions),
                        ("Excludes", p.exclusions), ("Notes", p.notes)):
        items = _lines(text)
        if items:
            out.append(f"\n{label}:")
            out.extend(f"- {i.replace('||', ': ')}" for i in items)
    suits = [label for field, label in SUIT_LABELS.items() if getattr(p, field)]
    if suits:
        out.append("\nSuitable for: " + ", ".join(suits))
    return "\n".join(out)


# ---------- answers ----------

def popular_packages():
    qs = _published().order_by("-is_featured", "price_from")[:5]
    lines = "\n".join(_line(p) for p in qs) or "Our tours are being updated. Please ask to speak to our team."
    return ("Here are some of our popular tours:\n" + lines +
            "\n\nTell me a place, a budget or the number of days, and I'll find matching tours.")


def _contact():
    s = SiteSettings.objects.first()
    if s is None:
        return "Please send us an enquiry on our contact page and we will reply on WhatsApp."
    lines = []
    if s.whatsapp_number:
        lines.append(f"WhatsApp: +{s.whatsapp_number}")
    if s.phone_display:
        lines.append(f"Phone: {s.phone_display}")
    if s.email:
        lines.append(f"Email: {s.email}")
    if s.address:
        lines.append(f"Address: {s.address}")
    if s.opening_hours:
        lines.append(f"Hours: {s.opening_hours}")
    if s.response_time:
        lines.append(f"We reply within {s.response_time}.")
    return "\n".join(lines) or "Please send us an enquiry on our contact page."


def _policy(words):
    pages = list(PolicyPage.objects.all())
    matched = [p for p in pages if any(w in p.slug or w in p.get_slug_display().lower() for w in words)]
    if not matched:
        names = ", ".join(p.get_slug_display() for p in pages) or "none yet"
        return f"Our policy pages: {names}. Which one would you like to read?"
    return "\n\n".join(f"{p.get_slug_display()}:\n{p.body.strip()}" for p in matched if p.body.strip()) or \
        "That policy is being updated. Please ask our team."


def _offers():
    today = timezone.localdate()
    active = [o for o in Offer.objects.filter(is_active=True) if not o.valid_until or o.valid_until >= today]
    if not active:
        return "We don't have any active offers right now. Tell me your trip and I'll find the best tours for you."
    lines = []
    for o in active:
        text = f"- {o.title}"
        if o.discount_text:
            text += f": {o.discount_text}"
        if o.valid_until:
            text += f" (valid until {o.valid_until:%d %b %Y})"
        lines.append(text)
    return "Current offers:\n" + "\n".join(lines)


def _faq(text):
    faq = best_faq(text, FAQ.objects.filter(is_approved=True).order_by("order"))
    return faq.answer.strip() if faq else None


def _package_answer(text, words):
    qs = _published()
    filtered = False

    cats = {v for k, v in CATEGORY_WORDS.items() if k in words}
    if cats:
        qs, filtered = qs.filter(category__in=cats), True

    regions = {v for k, v in REGION_WORDS.items() if k in words}
    if regions:
        qs, filtered = qs.filter(region__in=regions), True

    for word, field in DIET_WORDS.items():
        if word in words:
            qs, filtered = qs.filter(**{field: True}), True

    days = re.search(r"(\d+)\s*(?:days?|nights?)", text.lower())
    if days:
        qs, filtered = qs.filter(duration_days=int(days.group(1))), True

    if set(words) & BUDGET_WORDS:
        budget = _budget(text)
        if budget:
            qs, filtered = qs.filter(price_currency="INR", price_on_request=False, price_from__lte=budget), True

    terms = [w for w in words if len(w) > 2 and w not in STOP and w not in PACKAGE_WORDS
             and w not in CATEGORY_WORDS and w not in REGION_WORDS and w not in DIET_WORDS]
    if terms:
        q = Q()
        for w in terms:
            q |= (Q(title__icontains=w) | Q(destination__icontains=w) | Q(summary__icontains=w)
                  | Q(moods__icontains=w) | Q(itinerary__icontains=w))
        matched_terms = qs.filter(q)
        if not matched_terms.exists() and not filtered and not (set(words) & PACKAGE_WORDS):
            return None
        qs = matched_terms

    if not terms and not filtered:
        if set(words) & {"destination", "destinations", "places"}:
            names = sorted(set(_published().values_list("destination", flat=True)))
            return "We run tours to: " + ", ".join(names) + ".\n\nAsk me about any of these."
        if not (set(words) & PACKAGE_WORDS):
            return None
        return popular_packages()

    results = list(qs.order_by("price_from")[:6])
    if not results:
        return "I couldn't find a tour matching that.\n\n" + popular_packages()
    if len(results) == 1 and set(words) & DETAIL_WORDS:
        return _details(results[0])
    if len(results) == 1:
        return _line(results[0]) + "\n\nAsk for the itinerary, inclusions or notes for the full details."
    return ("Here's what we have:\n" + "\n".join(_line(p) for p in results) +
            "\n\nAsk for the itinerary, inclusions or notes of any of these.")


def quick_answer(text):
    """Instant reply from the database, or None to let the model answer."""
    words = _words(text)
    if not words:
        return None
    phrase = " ".join(words)
    lower = (text or "").lower()

    if phrase in GREETINGS:
        return WELCOME
    if set(words) & THANKS_WORDS:
        return THANKS_REPLY
    if set(words) & BYE_WORDS:
        return BYE_REPLY
    if any(p in lower for p in GENERAL_PHRASES):
        return None
    if (set(words) & HANDOFF_VERBS) and (set(words) & HANDOFF_TARGETS):
        return None
    if set(words) & CONTACT_WORDS and not re.search(r"\d{6,}", lower):
        return _contact()
    if set(words) & POLICY_WORDS:
        return _policy(set(words) & POLICY_WORDS)
    if set(words) & OFFER_WORDS:
        return _offers()
    faq = _faq(text)
    if faq:
        return faq
    return _package_answer(text, words)
