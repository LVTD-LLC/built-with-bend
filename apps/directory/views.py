import hashlib
from datetime import timedelta

from django.conf import settings
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_safe

from .categories import CATEGORY_PAGES, listing_url
from .compatibility import (
    BEND_VERSION,
    COMPATIBILITY_UPDATED_AT,
    RESULTS_BY_SLUG,
    compatibility_groups,
    compatibility_result,
)
from .discovery import related_projects as select_related_projects
from .editorial import (
    EDITOR_GUIDE_PROJECTS,
    has_advent_guide,
    has_bendo_first_use,
    has_browser_exercise,
    has_cli_guide,
    has_database_guide,
    has_ezmcp_first_use,
    has_http_server_note,
    has_javascript_guide,
    has_json_guide,
    has_knot_first_use,
    has_mylsm_correction,
    has_neovim_first_use,
    has_package_guide,
    has_tla_guide,
    has_verification_guide,
    pocket_workshop_metadata,
    tested_note_template,
)
from .forms import SubmissionForm
from .models import Category, Project, SourceKind, Sponsorship, SubmissionLimit
from .popularity import UNRECOGNIZED_LICENSE, has_current_facts


def source_filter(kind):
    # Include native project URLs even when ingestion omitted a SourceLink.
    hosts = {
        "github": ("github.com",),
        "x": ("x.com", "twitter.com"),
        "reddit": ("reddit.com", "old.reddit.com"),
        "video": ("youtube.com", "youtu.be", "vimeo.com"),
    }
    result = Q(sources__kind=kind)
    if kind == "website":
        result |= ~Q(website_url="")
    for host in hosts.get(kind, ()):
        for field in ("repository_url", "canonical_url", "website_url"):
            for scheme in ("https", "http"):
                result |= Q(**{f"{field}__istartswith": f"{scheme}://{host}/"})
                result |= Q(**{f"{field}__istartswith": f"{scheme}://www.{host}/"})
    return result


def minimum_count(value):
    try:
        return min(max(int(value), 0), 2147483647)
    except (ValueError, TypeError):
        return None


@require_GET
def category(request, category):
    if category not in CATEGORY_PAGES:
        raise Http404("Unknown project category")
    return catalog(request, category)


@require_GET
def index(request):
    return catalog(request, request.GET.get("category", ""))


def catalog(request, category):
    from .newsletter import NewsletterForm, enabled

    published = Project.objects.filter(status=Project.Status.PUBLISHED)
    total = published.count()
    projects = published.prefetch_related("sources")
    query = request.GET.get("q", "").strip()[:200]
    source = request.GET.get("source", "")
    category = category if category in Category.values else ""
    source = source if source in SourceKind.values else ""
    stars = minimum_count(request.GET.get("min_stars"))
    likes = minimum_count(request.GET.get("min_likes"))
    sort = request.GET.get("sort", "newest")
    sort = sort if sort in ("newest", "stars", "likes") else "newest"
    if query:
        projects = projects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(author__icontains=query)
        )
    if stars is not None:
        projects = projects.filter(github_stars__gte=stars)
    if likes is not None:
        projects = projects.filter(x_likes__gte=likes)
    active = {
        "category": category,
        "source": source,
        "q": query,
        "min_stars": stars,
        "min_likes": likes,
        "sort": sort,
    }
    # Each facet counts the current search and the other facet, not itself.
    category_base = projects.filter(source_filter(source)).distinct() if source else projects
    source_base = projects.filter(category=category) if category else projects
    categories = [
        (
            value,
            label,
            category_base.filter(category=value).distinct().count(),
            listing_url(**{**active, "category": value}),
        )
        for value, label in Category.choices
    ]
    sources = [
        (
            value,
            label,
            source_base.filter(source_filter(value)).distinct().count(),
            listing_url(**{**active, "source": value}),
        )
        for value, label in SourceKind.choices
    ]
    all_categories = category_base.distinct().count()
    all_sources = source_base.distinct().count()
    if category:
        projects = projects.filter(category=category)
    if source:
        projects = projects.filter(source_filter(source)).distinct()
    ordering = ["-featured", "-published_at", "-created_at", "pk"]
    if sort in ("stars", "likes"):
        field = "github_stars" if sort == "stars" else "x_likes"
        ordering = [F(field).desc(nulls_last=True), "-published_at", "pk"]
    page = Paginator(projects.order_by(*ordering), 24).get_page(request.GET.get("page"))
    # Category pages and the plain directory own their pagination. Every narrower view
    # points at the nearest of those two instead of competing with it.
    narrowed = bool(query or source or stars is not None or likes is not None or sort != "newest")
    own_url = category in CATEGORY_PAGES or not category
    canonical_page = page.number if own_url and not narrowed else 1
    canonical_category = category if category in CATEGORY_PAGES else ""
    canonical_url = settings.SITE_URL.rstrip("/") + listing_url(
        category=canonical_category, page=canonical_page
    )
    return render(
        request,
        "directory/index.html",
        {
            "page": page,
            "bend_version": BEND_VERSION,
            "newsletter_enabled": enabled(),
            "newsletter_form": NewsletterForm(),
            "total": total,
            "paid_sponsors": Sponsorship.active(),
            "q": query,
            "category": category,
            "source": source,
            "categories": categories,
            "sources": sources,
            "canonical_url": canonical_url,
            "category_page": None if source else CATEGORY_PAGES.get(category),
            "all_categories_url": listing_url(**{**active, "category": ""}),
            "all_sources_url": listing_url(**{**active, "source": ""}),
            "clear_search_url": listing_url(**{**active, "q": ""}),
            "previous_url": listing_url(**active, page=page.number - 1),
            "next_url": listing_url(**active, page=page.number + 1),
            "all_categories": all_categories,
            "all_sources": all_sources,
            "min_stars": stars,
            "min_likes": likes,
            "sort": sort,
            "is_filtered": bool(
                query or category or source or stars is not None or likes is not None
            ),
            "heading": dict(SourceKind.choices).get(source, ""),
        },
    )


@require_GET
def compatibility(request):
    projects = Project.objects.filter(
        status=Project.Status.PUBLISHED, slug__in=RESULTS_BY_SLUG
    ).only("title", "slug", "repository_url")
    groups = compatibility_groups(projects)
    return render(
        request,
        "directory/compatibility.html",
        {
            "groups": groups,
            "total": sum(len(rows) for _, rows in groups),
            "bend_version": BEND_VERSION,
            "updated_at": COMPATIBILITY_UPDATED_AT,
        },
    )


@require_GET
def detail(request, slug):
    from .newsletter import NewsletterForm, enabled

    project = get_object_or_404(
        Project.objects.prefetch_related("sources"),
        slug=slug,
        status=Project.Status.PUBLISHED,
    )
    siblings = (
        Project.objects.filter(status=Project.Status.PUBLISHED, category=project.category)
        .exclude(pk=project.pk)
        .only("title", "slug", "description", "repository_url")
        .order_by("slug")
    )
    related_projects = select_related_projects(project, siblings)
    return render(
        request,
        "directory/detail.html",
        {
            "project": project,
            "bend_version": BEND_VERSION,
            "compatibility": compatibility_result(project),
            "show_repository_facts": has_current_facts(project),
            "unrecognized_license": UNRECOGNIZED_LICENSE,
            "related_projects": related_projects,
            "category_page": CATEGORY_PAGES.get(project.category),
            "pocket_workshop_metadata": pocket_workshop_metadata(project, settings.SITE_URL),
            "show_editor_guide": project.slug in EDITOR_GUIDE_PROJECTS,
            "show_package_guide": has_package_guide(project),
            "tested_note_template": tested_note_template(project),
            "show_tla_guide": has_tla_guide(project),
            "show_verification_guide": has_verification_guide(project),
            "show_javascript_guide": has_javascript_guide(project),
            "show_advent_guide": has_advent_guide(project),
            "show_json_guide": has_json_guide(project),
            "show_cli_guide": has_cli_guide(project),
            "show_database_guide": has_database_guide(project),
            "show_browser_exercise": has_browser_exercise(project),
            "show_neovim_first_use": has_neovim_first_use(project),
            "show_ezmcp_first_use": has_ezmcp_first_use(project),
            "show_knot_first_use": has_knot_first_use(project),
            "show_bendo_first_use": has_bendo_first_use(project),
            "show_mylsm_source_path": has_mylsm_correction(project),
            "show_http_server_note": has_http_server_note(project),
            "newsletter_enabled": enabled(),
            "newsletter_form": NewsletterForm(),
            "posthog_public_content_path": project.get_absolute_url(),
            "posthog_public_content_type": "project",
        },
    )


@require_GET
def legacy_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, status=Project.Status.PUBLISHED)
    return redirect(project.get_absolute_url(), permanent=True)


def submission_allowed(request, *, scope=""):
    now = timezone.now()
    # REMOTE_ADDR is supplied by the reverse proxy; do not trust client-supplied X-Forwarded-For.
    identity = request.META.get("REMOTE_ADDR", "")
    if settings.TRUST_CAPROVER_PROXY:
        identity = request.META.get("HTTP_X_REAL_IP", identity)
    bucket = now.strftime("%Y%m%d%H")
    # Keep the original submission bucket; independent flows append their own namespace.
    key = hashlib.sha256(f"{settings.SECRET_KEY}:{identity}:{bucket}{scope}".encode()).hexdigest()
    with transaction.atomic():
        limit, _ = SubmissionLimit.objects.select_for_update().get_or_create(
            key=key, defaults={"expires_at": now + timedelta(hours=2)}
        )
        if limit.count >= 10:
            return False
        limit.count += 1
        limit.save(update_fields=["count"])
    SubmissionLimit.objects.filter(expires_at__lt=now).delete()
    return True


@require_http_methods(["GET", "POST"])
def submit(request):
    form = SubmissionForm(request.POST or None)
    if request.method == "POST":
        if not submission_allowed(request):
            response = render(
                request,
                "directory/submit.html",
                {"form": form, "rate_limited": True},
                status=429,
            )
            response["Retry-After"] = "3600"
            return response
        if form.is_valid():
            form.save()
            return redirect("directory:submitted")
    return render(request, "directory/submit.html", {"form": form})


@require_GET
def submitted(request):
    return render(request, "directory/submitted.html")


@require_GET
def health(request):
    from django.core.cache import cache
    from django.db import connection

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        cache.set("bend:health", True, timeout=10)
        if cache.get("bend:health") is not True:
            return JsonResponse({"status": "unavailable"}, status=503)
        return JsonResponse({"status": "ok", "revision": settings.DEPLOYMENT_REVISION})
    except Exception:
        return JsonResponse({"status": "unavailable"}, status=503)


@require_GET
def worker_health(request):
    from django.core.cache import cache

    try:
        healthy = cache.get(f"bend:worker:{settings.DEPLOYMENT_REVISION}") is True
    except Exception:
        healthy = False
    return JsonResponse(
        {"status": "ok" if healthy else "unavailable", "revision": settings.DEPLOYMENT_REVISION},
        status=200 if healthy else 503,
    )


@require_GET
def robots(request):
    return HttpResponse(
        "User-agent: *\nDisallow: /admin/\nDisallow: /api/\nSitemap: https://builtwithbend.com/sitemap.xml\n",
        content_type="text/plain",
    )


@require_safe
def llms_txt(request):
    from .llms import render_llms_txt

    response = HttpResponse(render_llms_txt(), content_type="text/plain; charset=utf-8")
    response["Cache-Control"] = "public, max-age=3600"
    return response


@require_safe
def project_image(request, slug):
    from django.utils.http import parse_etags

    from .social import project_card_content, project_card_version, render_project_card

    # Check publication on every request, including conditional/cache hits.
    project = get_object_or_404(Project, slug=slug, status=Project.Status.PUBLISHED)
    content = project_card_content(project)
    etag = f'"{project_card_version(content)}"'
    etags = parse_etags(request.headers.get("If-None-Match", ""))
    if "*" in etags or etag in [value.removeprefix("W/") for value in etags]:
        response = HttpResponse(status=304)
    else:
        response = HttpResponse(render_project_card(content), content_type="image/png")
    response["ETag"] = etag
    response["Cache-Control"] = "public, max-age=0, must-revalidate"
    response["X-Content-Type-Options"] = "nosniff"
    return response
