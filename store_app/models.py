from telnetlib import STATUS

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
from rest_framework.templatetags.rest_framework import items


class UserProfile(AbstractUser):
    STATUS_CHOICES = (
    ('gold', 'gold'),
    ('silver', 'silver'),
    ('bronze', 'bronze'),
    ('simple','simple'),
    )
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='simple')
    age = models.PositiveIntegerField(validators = [MinValueValidator(16),
                                                    MaxValueValidator(70)],
                                                    null=True, blank=True )
    phone_number =PhoneNumberField()
    date_register = models.DateField(auto_now_add=True)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Category(models.Model):
   category_name = models.CharField(max_length=32, unique=True)
   category_image = models.ImageField(upload_to = 'category/')
   def __str__(self):
       return self.category_name

class SubCategory(models.Model):
  subcategory_name = models.CharField(max_length=32, unique=True)
  category = models.ForeignKey(Category, on_delete=models.CASCADE,related_name='category_sub')

  def __str__(self):
      return self.subcategory_name

class Product(models.Model):
    product_name = models.CharField(max_length=100)
    price = models.PositiveSmallIntegerField()
    description = models.TextField()
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE,related_name='subcategory_product')
    product_type = models.BooleanField(default=False,null=True,blank=True)
    article = models.PositiveIntegerField(unique=True)
    product_video = models.FileField(upload_to='product_video/',null=True,blank=True)
    created_date = models.DateField(auto_now_add=True)


    def get_average_rating(self):
        rating = self.product_review.all()
        if rating.exists():
            return sum(i.rating for i in rating) / rating.count()
        return 0

    def get_count_people (self):
        rating = self.product_review.all()
        if rating.exists():
            return rating.count()
        return 0


    def __str__(self):
        return f'{self.product_name} {self.price}'

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,related_name='photo_product')
    product_image = models.ImageField(upload_to = 'image_product/')

    def __str__(self):
        return self.product.product_name

class Review(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE,related_name='product_review')
    rating = models.PositiveSmallIntegerField(choices=[(i, str (i)) for i in range(1,6)], null=True, blank=True)
    text = models.TextField(null=True, blank=True)
    created_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f'{self.product.product_name} — {self.rating}⭐'

class Cart(models.Model):
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

    def get_total_price(self):
        return sum([i.get_total_price() for i in self.items.all()])



class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.product_name} x{self.quantity}"

    def get_total_price(self):
        return self.quantity * self.product.price










