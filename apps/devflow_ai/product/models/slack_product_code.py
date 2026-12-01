from django.core.validators import MinValueValidator, MinLengthValidator
from django.db import models
from apps.devflow_ai.product.models.product import Product

class SlackProductCode(models.Model):
    class Months(models.IntegerChoices):
        THREE = 3, "3개월"
        SIX = 6, "6개월"
        TWELVE = 12, "12개월"

    Product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='slack_product_codes')
    month = models.PositiveSmallIntegerField(choices=Months.choices,validators=[MinValueValidator(1)],
        help_text="이용 기간(개월 수)",
    )
    slack_product_code = models.CharField(
        max_length=6,
        validators=[MinLengthValidator(6)],
        db_index=True,
    )
    is_trainee = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "슬랙 상품코드"
        verbose_name_plural ="슬랙 상품코드"
        constraints = [
            models.UniqueConstraint(
                fields=["product", "slack_product_code"],
                name="uniq_product_slack_code",
            ),
        ]

    def __str__(self):
        return f"{self.slack_product_code} ({self.months}개월)"