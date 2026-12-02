from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from . import content
from .models import (
    ContactSubmission,
    NewsletterSubscriber,
    ReportFraudAttachment,
    ReportFraudSubmission,
)
from .news_feed import get_fraud_news_alerts


# ============================================
# HOME
# ============================================

def home(request):
    return render(request, 'pages/home.html', {
        'title': 'Vaultreck — Trace. Recover. Restore.',
        'how_it_works': content.HOW_IT_WORKS,
        'stats': content.STATS,
        'services': content.SERVICES,
        'industries': content.INDUSTRIES,
        'news_alerts': get_fraud_news_alerts(limit=4),
    })


# ============================================
# SERVICES
# ============================================

def services(request):
    return render(request, 'pages/services.html', {
        'title': 'Services · Vaultreck',
        'services': content.SERVICES,
        'breadcrumbs': [{'label': 'Services'}],
    })


def service_detail(request, slug):
    service = content.SERVICES_BY_SLUG.get(slug)
    if not service:
        raise Http404('Service not found')
    related = [s for s in content.SERVICES if s['slug'] != slug][:3]
    return render(request, 'pages/service_detail.html', {
        'title': f"{service['name']} · Vaultreck",
        'service': service,
        'related_services': related,
        'breadcrumbs': [
            {'label': 'Services', 'url': reverse('services')},
            {'label': service['name']},
        ],
    })


# ============================================
# INDUSTRIES
# ============================================

def industries(request):
    return render(request, 'pages/industries.html', {
        'title': 'Industries · Vaultreck',
        'industries': content.INDUSTRIES,
        'breadcrumbs': [{'label': 'Industries'}],
    })


def industry_detail(request, slug):
    industry = content.INDUSTRIES_BY_SLUG.get(slug)
    if not industry:
        raise Http404('Industry not found')
    return render(request, 'pages/industry_detail.html', {
        'title': f"{industry['name']} · Vaultreck",
        'industry': industry,
        'related_services': content.SERVICES[:4],
        'breadcrumbs': [
            {'label': 'Industries', 'url': reverse('industries')},
            {'label': industry['name']},
        ],
    })


# ============================================
# INSIGHTS
# ============================================

def insights(request):
    return render(request, 'pages/insights.html', {
        'title': 'Insights · Vaultreck',
        'news_alerts': get_fraud_news_alerts(limit=20),
        'breadcrumbs': [{'label': 'Insights'}],
    })


# ============================================
# ABOUT / CAREERS / CONTACT / FAQ
# ============================================

def about(request):
    return render(request, 'pages/about.html', {
        'title': 'About Us · Vaultreck',
        'team': content.LEADERSHIP_TEAM,
        'breadcrumbs': [{'label': 'About'}],
    })


def team(request):
    return render(request, 'pages/team.html', {
        'title': 'Our Team · Vaultreck',
        'team': content.LEADERSHIP_TEAM,
        'stats': content.STATS,
        'breadcrumbs': [{'label': 'Team'}],
    })


def careers(request):
    return render(request, 'pages/careers.html', {
        'title': 'Careers · Vaultreck',
        'roles': content.OPEN_ROLES,
        'breadcrumbs': [{'label': 'Careers'}],
    })


def contact(request):
    submitted = False
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        consent = bool(request.POST.get('consent'))
        if name and email and subject and message and consent:
            ContactSubmission.objects.create(
                name=name, email=email, subject=subject, message=message, consent=consent,
            )
            submitted = True
        else:
            messages.error(request, 'Please fill in every field and accept the privacy consent before sending.')
    return render(request, 'pages/contact.html', {
        'title': 'Contact Us · Vaultreck',
        'breadcrumbs': [{'label': 'Contact'}],
        'submitted': submitted,
    })


def faq(request):
    return render(request, 'pages/faq.html', {
        'title': 'Frequently Asked Questions · Vaultreck',
        'faqs': content.SITE_FAQS,
        'breadcrumbs': [{'label': 'FAQ'}],
    })


def report_fraud(request):
    submitted = False
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        country = request.POST.get('country', '').strip()
        fraud_type = request.POST.get('fraud_type', '').strip()
        platform = request.POST.get('platform', '').strip()
        amount_lost = request.POST.get('amount_lost', '').strip()
        currency = request.POST.get('currency', '').strip()
        date_start = request.POST.get('date_start', '').strip()
        date_end = request.POST.get('date_end', '').strip()
        description = request.POST.get('description', '').strip()
        consent = bool(request.POST.get('consent'))

        required_ok = all([
            full_name, email, phone, country, fraud_type,
            amount_lost, currency, date_start, date_end, description, consent,
        ])
        if required_ok:
            case = ReportFraudSubmission.objects.create(
                full_name=full_name, email=email, phone=phone, country=country,
                fraud_type=fraud_type, platform=platform, amount_lost=amount_lost,
                currency=currency, date_start=date_start, date_end=date_end,
                description=description, consent=consent,
            )
            for f in request.FILES.getlist('files')[:10]:
                ReportFraudAttachment.objects.create(submission=case, image=f)
            submitted = True
        else:
            messages.error(request, 'Please complete every required field before submitting.')

    return render(request, 'pages/report_fraud.html', {
        'title': 'Report a Fraud · Free Case Review · Vaultreck',
        'breadcrumbs': [{'label': 'Report a Fraud'}],
        'submitted': submitted,
    })


# ============================================
# NEWSLETTER (footer form, posts from any page)
# ============================================

@require_POST
def newsletter_subscribe(request):
    email = request.POST.get('email', '').strip()
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or reverse('home')
    if email:
        NewsletterSubscriber.objects.get_or_create(email=email)
        messages.success(request, "You're subscribed — thanks for signing up.")
    else:
        messages.error(request, 'Please enter a valid email address.')
    return redirect(next_url)


# ============================================
# LEGAL
# ============================================

def legal_page(request, slug):
    page = content.LEGAL_PAGES_BY_SLUG.get(slug)
    if not page:
        raise Http404('Page not found')
    return render(request, 'pages/legal/legal_detail.html', {
        'title': f"{page['title']} · Vaultreck",
        'page': page,
        'breadcrumbs': [{'label': page['title']}],
    })


# ============================================
# SEO: robots.txt / sitemap.xml
# ============================================

@require_GET
def robots_txt(request):
    lines = [
        'User-agent: *',
        'Allow: /',
        f"Sitemap: {request.scheme}://{request.get_host()}{reverse('sitemap_xml')}",
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


@require_GET
def sitemap_xml(request):
    base = f"{request.scheme}://{request.get_host()}"
    static_paths = [
        reverse('home'), reverse('services'), reverse('industries'),
        reverse('insights'), reverse('about'), reverse('team'), reverse('careers'),
        reverse('contact'), reverse('faq'), reverse('report_fraud'),
    ]
    paths = list(static_paths)
    paths += [reverse('service_detail', args=[s['slug']]) for s in content.SERVICES]
    paths += [reverse('industry_detail', args=[i['slug']]) for i in content.INDUSTRIES]
    paths += [reverse('legal_page', args=[p['slug']]) for p in content.LEGAL_PAGES]

    urls = ''.join(f'<url><loc>{base}{p}</loc></url>' for p in paths)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    return HttpResponse(xml, content_type='application/xml')


# ============================================
# ERROR HANDLERS
# ============================================

def handler404(request, exception=None):
    return render(request, '404.html', {'title': 'Page Not Found · Vaultreck'}, status=404)
