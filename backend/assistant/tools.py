from django.db.models import Q

from enquiries.models import Enquiry
from enquiries.notifications import notify_team
from packages.models import Package


def _package_summary(p):
    price = "Price on request" if p.price_on_request else f"{p.price_currency} {p.price_from:,.0f} per person"
    return {
        "title": p.title,
        "slug": p.slug,
        "destination": p.destination,
        "duration": p.duration_label or f"{p.duration_days} days",
        "price": price,
        "summary": p.summary,
        "category": p.get_category_display(),
        "departure_cities": p.departure_cities,
    }


def search_packages(query="", min_days=None, max_days=None, max_budget_inr=None, category=None, limit=5):
    qs = Package.objects.filter(is_published=True)
    if query:
        qs = qs.filter(
            Q(title__icontains=query) | Q(destination__icontains=query)
            | Q(summary__icontains=query) | Q(moods__icontains=query)
        )
    if category:
        qs = qs.filter(category=category)
    if min_days:
        qs = qs.filter(duration_days__gte=int(min_days))
    if max_days:
        qs = qs.filter(duration_days__lte=int(max_days))
    if max_budget_inr:
        qs = qs.filter(price_currency="INR", price_on_request=False, price_from__lte=int(max_budget_inr))
    limit = min(int(limit or 5), 10)
    return {"packages": [_package_summary(p) for p in qs[:limit]]}


def get_package(slug="", query=""):
    qs = Package.objects.filter(is_published=True)
    p = qs.filter(slug=slug).first() if slug else None
    if p is None and query:
        p = qs.filter(Q(title__icontains=query) | Q(destination__icontains=query)).first()
    if p is None:
        return {"error": "No matching package found."}
    data = _package_summary(p)
    data.update({
        "itinerary": [line for line in p.itinerary.splitlines() if line.strip()],
        "inclusions": [line for line in p.inclusions.splitlines() if line.strip()],
        "exclusions": [line for line in p.exclusions.splitlines() if line.strip()],
        "notes": [line for line in p.notes.splitlines() if line.strip()],
        "highlights": [line for line in p.highlights.splitlines() if line.strip()],
        "suits": {
            "vegetarian": p.suits_vegetarian, "jain": p.suits_jain, "halal": p.suits_halal,
            "kids": p.suits_kids, "seniors": p.suits_seniors,
        },
    })
    return data


def handoff_to_staff(name, whatsapp_number, summary, package_slug=""):
    name = (name or "").strip()
    digits = "".join(c for c in str(whatsapp_number or "") if c.isdigit())
    if not name or len(digits) < 10:
        return {"error": "Ask the customer for their name and a valid WhatsApp number first."}
    package = Package.objects.filter(slug=package_slug).first() if package_slug else None
    enquiry = Enquiry.objects.create(
        name=name[:120],
        whatsapp_number=str(whatsapp_number)[:20],
        message=str(summary)[:2000],
        package=package,
        source="assistant",
        consent_followup=True,
    )
    notify_team(enquiry)
    return {"ok": True, "message": "The team has been notified and will contact the customer on WhatsApp."}


TOOL_FUNCTIONS = {
    "search_packages": search_packages,
    "get_package": get_package,
    "handoff_to_staff": handoff_to_staff,
}

TOOL_SPECS = [
    {
        "name": "search_packages",
        "description": "Search published tours by place, trip type, number of days, or budget in INR.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Place, theme or mood, e.g. Japan, honeymoon"},
                "min_days": {"type": "integer"},
                "max_days": {"type": "integer"},
                "max_budget_inr": {"type": "integer"},
                "category": {"type": "string", "description": "Trip type value, e.g. honeymoon, family, group"},
                "limit": {"type": "integer"},
            },
        },
    },
    {
        "name": "get_package",
        "description": "Get full details of one tour: itinerary, inclusions, exclusions, notes, price, suitability.",
        "parameters": {
            "type": "object",
            "properties": {
                "slug": {"type": "string"},
                "query": {"type": "string", "description": "Tour or place name if the slug is unknown"},
            },
        },
    },
    {
        "name": "handoff_to_staff",
        "description": "Connect the customer to a real person. Saves an enquiry and alerts the team.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "whatsapp_number": {"type": "string"},
                "summary": {"type": "string", "description": "Short summary of what the customer wants"},
                "package_slug": {"type": "string"},
            },
            "required": ["name", "whatsapp_number", "summary"],
        },
    },
]


def run_tool(name, arguments):
    fn = TOOL_FUNCTIONS.get(name)
    if fn is None:
        return {"error": f"Unknown tool {name}"}
    try:
        return fn(**(arguments or {}))
    except (TypeError, ValueError) as exc:
        return {"error": f"Bad arguments for {name}: {exc}"}
