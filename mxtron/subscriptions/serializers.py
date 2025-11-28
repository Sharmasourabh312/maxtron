from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Plan, UserSubscription


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'password', 'date_joined')
        read_only_fields = ('id', 'date_joined')

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            name=validated_data['name'],
            password=validated_data['password']
        )
        return user


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ('id', 'name', 'price', 'duration_days', 'created_at')
        read_only_fields = ('id', 'created_at')


class UserSubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    plan_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = UserSubscription
        fields = ('id', 'user', 'plan', 'plan_id', 'start_date', 'end_date', 'status', 'created_at')
        read_only_fields = ('id', 'user', 'start_date', 'end_date', 'status', 'created_at')


class UserWithSubscriptionSerializer(serializers.ModelSerializer):
    active_subscription = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'date_joined', 'active_subscription')

    def get_active_subscription(self, obj):
        subscription = obj.subscriptions.filter(status='active').first()
        if subscription:
            subscription.check_and_update_status()
            if subscription.status == 'active':
                return UserSubscriptionSerializer(subscription).data
        return None

