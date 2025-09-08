from rest_framework import serializers
from .models import (
    User, Address, Category, Product,
    Order, OrderItem, Payment,
    Cart, CartItem, Review
)


# ------------------------
# Base Serializers
# ------------------------

class TimeStampedSerializer(serializers.ModelSerializer):
    """Abstract serializer with created/updated fields."""
    class Meta:
        fields = ["created_at", "updated_at"]
        abstract = True


class NamedSerializer(TimeStampedSerializer):
    """Base serializer for models with name + description."""
    class Meta(TimeStampedSerializer.Meta):
        fields = TimeStampedSerializer.Meta.fields + \
            ["id", "name", "description"]
        abstract = True


# ------------------------
# Concrete Serializers
# ------------------------


class UserSerializer(TimeStampedSerializer):
    class Meta:
        model = User
        fields = TimeStampedSerializer.Meta.fields + ["id", "name", "email", "password",
                                                      "phone"]
        extra_kwargs = {
            "password": {"write_only": True},  # Hide password from responses
        }


class AddressSerializer(TimeStampedSerializer):
    class Meta(TimeStampedSerializer.Meta):
        model = Address
        fields = TimeStampedSerializer.Meta.fields + [
            "id", "user", "address_line", "city", "state", "postal_code", "country", "is_default"
        ]


class CategorySerializer(NamedSerializer):
    class Meta(NamedSerializer.Meta):
        model = Category
        fields = NamedSerializer.Meta.fields


class ProductSerializer(NamedSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True
    )

    class Meta(NamedSerializer.Meta):
        model = Product
        fields = NamedSerializer.Meta.fields + [
            "price", "stock", "image_url", "category", "category_id"
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product", write_only=True
    )

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_id", "quantity", "price"]


class OrderSerializer(TimeStampedSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="user", write_only=True
    )
    address = AddressSerializer(read_only=True)
    address_id = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all(), source="address", write_only=True, allow_null=True
    )

    class Meta(TimeStampedSerializer.Meta):
        model = Order
        fields = TimeStampedSerializer.Meta.fields + [
            "id", "user", "user_id", "address", "address_id",
            "total_amount", "status", "items"
        ]


class PaymentSerializer(TimeStampedSerializer):
    order = OrderSerializer(read_only=True)
    order_id = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all(), source="order", write_only=True
    )

    class Meta(TimeStampedSerializer.Meta):
        model = Payment
        fields = TimeStampedSerializer.Meta.fields + [
            "id", "order", "order_id", "amount", "method", "status"
        ]


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product", write_only=True
    )

    class Meta:
        model = CartItem
        fields = ["id", "product", "product_id", "quantity"]


class CartSerializer(TimeStampedSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="user", write_only=True
    )

    class Meta(TimeStampedSerializer.Meta):
        model = Cart
        fields = TimeStampedSerializer.Meta.fields + \
            ["id", "user", "user_id", "items"]


class ReviewSerializer(TimeStampedSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="user", write_only=True
    )
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product", write_only=True
    )

    class Meta(TimeStampedSerializer.Meta):
        model = Review
        fields = TimeStampedSerializer.Meta.fields + [
            "id", "user", "user_id", "product", "product_id", "rating", "comment"
        ]
