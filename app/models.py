from django.db import models


class ContactSubmission(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    consent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} — {self.subject}'


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email


class ReportFraudSubmission(models.Model):
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    country = models.CharField(max_length=100)
    fraud_type = models.CharField(max_length=40)
    platform = models.CharField(max_length=150, blank=True)
    amount_lost = models.CharField(max_length=40)
    currency = models.CharField(max_length=20)
    date_start = models.DateField()
    date_end = models.DateField()
    description = models.TextField()
    consent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} — {self.fraud_type} ({self.created_at:%Y-%m-%d})'


class ReportFraudAttachment(models.Model):
    submission = models.ForeignKey(ReportFraudSubmission, on_delete=models.CASCADE, related_name='attachments')
    image = models.ImageField(upload_to='fraud-reports/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Attachment for {self.submission_id}'
