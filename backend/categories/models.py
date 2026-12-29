from django.db import models
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=250, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name
