from django.contrib import admin

from .models import (
    ContactSubmission,
    NewsletterSubscriber,
    ReportFraudAttachment,
    ReportFraudSubmission,
)


@admin.register(ContactSubmission)
class ContactSubmissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'message', 'consent', 'created_at')


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)
    readonly_fields = ('email', 'subscribed_at')


class ReportFraudAttachmentInline(admin.TabularInline):
    model = ReportFraudAttachment
    extra = 0
    readonly_fields = ('image', 'uploaded_at')
    can_delete = False


@admin.register(ReportFraudSubmission)
class ReportFraudSubmissionAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'fraud_type', 'amount_lost', 'currency', 'created_at')
    list_filter = ('fraud_type', 'created_at')
    search_fields = ('full_name', 'email', 'phone', 'country', 'description')
    inlines = [ReportFraudAttachmentInline]
    readonly_fields = (
        'full_name', 'email', 'phone', 'country', 'fraud_type', 'platform',
        'amount_lost', 'currency', 'date_start', 'date_end', 'description',
        'consent', 'created_at',
    )
