import logging
from http import HTTPStatus

from django.db import transaction
from ninja import Router,Status
from ninja.errors import HttpError

from apps.devflow_ai.product.models import SlackProductCode
from apps.devflow_ai.product.schema.response import CommonSuccess, CommonError
from apps.devflow_ai.product.schema.schema import AddToCartIn
from apps.devflow_ai.users.models.mypage_cart import MyPageCart, CartItem

logger = logging.getLogger(__name__)
router = Router(tags=["Slack Product Code"])

@router.get(
    "",
    summary="슬랙 상품코드 조회",
    description="슬랙 상품코드 조회",
    response={
        HTTPStatus.OK: CommonSuccess,
        HTTPStatus.NOT_FOUND: CommonError,
    }
)
def get_slack_product_code(request):
    queryset = (
        SlackProductCode.items
        .select_related("slack_product_code")
        .order_by("-created_at")
    )
    items = [
        {
            "slack_product_code": obj.slack_product_code,
            "code":obj.code,
            "product_id": obj.product_id,
            "product_name": obj.product.name,      # 실제 필드명에 맞게 수정
            "cart_id": obj.cart_id,
            "created_at": obj.created_at.isoformat(),
        }
        for obj in queryset
    ]
    if not items:
        raise HttpError(
            HTTPStatus.NOT_FOUND,
            "상품코드를 찾지 못했습니다."
        )
    return Status(
        HTTPStatus.OK,CommonSuccess(
            message="슬랙 상품코드 조회 성공!!!",
            data={
                "slack_product_code": items[0]["slack_product_code"],
                "code": items[0]["code"],
            }
        )
    )

@router.post(
    "",
    summary="",
    description="",
    response={
        HTTPStatus.OK: CommonSuccess,
    }
)
def add_to_cart(request, slack_product_code_id: int, payload: AddToCartIn):
    try:
        slack_code = SlackProductCode.objects.select_related("product").get(
            id=slack_product_code_id
        )
    except SlackProductCode.DoesNotExist:
        raise HttpError(HTTPStatus.NOT_FOUND, "슬랙 상품코드를 찾지 못했습니다.")

    with transaction.atomic():
        cart, _ = MyPageCart.objects.get_or_create(user=request.user)
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart,
            product=slack_code.product,
            defaults={"quantity": payload.quantity},
        )
        if not created:
            item.quantity += payload.quantity
            item.save(update_fields=["quantity"])

    logger.info(
        "slack product code added to cart: user=%s id=%s code=%s",
        request.user.id, slack_product_code_id, slack_code.slack_product_code,
    )

    return Status(
        HTTPStatus.OK,
        CommonSuccess(
            message="장바구니에 담았습니다!!",
            data={
                "slack_product_code_id": slack_code.id,
                "product_id": slack_code.product_id,
                "quantity": item.quantity,
            },
        ),
    )