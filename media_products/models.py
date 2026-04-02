from django.db import models


class MediaProduct(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='media_products/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
