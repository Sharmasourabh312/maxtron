from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from datetime import timedelta
from .models import User, Plan, UserSubscription
from .serializers import (
    UserSerializer, PlanSerializer, UserSubscriptionSerializer,
    UserWithSubscriptionSerializer
)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def signup(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:
        return Response(
            {'error': 'Email and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(email=email)
        if user.check_password(password):
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    except User.DoesNotExist:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )


class PlanListAPIView(generics.ListAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]


class PlanDetailAPIView(generics.RetrieveAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_subscription(request):
    plan_id = request.data.get('plan_id')
    
    if not plan_id:
        return Response(
            {'error': 'plan_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        plan = Plan.objects.get(id=plan_id)
    except Plan.DoesNotExist:
        return Response(
            {'error': 'Plan not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    start_date = timezone.now()
    end_date = start_date + timedelta(days=plan.duration_days)

    subscription = UserSubscription.objects.create(
        user=request.user,
        plan=plan,
        start_date=start_date,
        end_date=end_date,
        status='active'
    )

    serializer = UserSubscriptionSerializer(subscription)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_subscription(request):
    subscription = UserSubscription.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if subscription:
        subscription.check_and_update_status()
        if subscription.status == 'active':
            serializer = UserSubscriptionSerializer(subscription)
            return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(
        {'message': 'No active subscription found'},
        status=status.HTTP_404_NOT_FOUND
    )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def payment_webhook(request):
    user_id = request.data.get('user_id')
    plan_id = request.data.get('plan_id')

    if not user_id or not plan_id:
        return Response(
            {'error': 'user_id and plan_id are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(id=user_id)
        plan = Plan.objects.get(id=plan_id)
    except (User.DoesNotExist, Plan.DoesNotExist):
        return Response(
            {'error': 'User or Plan not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    start_date = timezone.now()
    end_date = start_date + timedelta(days=plan.duration_days)

    subscription = UserSubscription.objects.create(
        user=user,
        plan=plan,
        start_date=start_date,
        end_date=end_date,
        status='active'
    )

    serializer = UserSubscriptionSerializer(subscription)
    return Response({
        'message': 'Subscription activated successfully',
        'subscription': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_users_list(request):
    users = User.objects.all()
    serializer = UserWithSubscriptionSerializer(users, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, permissions.IsAdminUser])
def admin_expired_subscriptions(request):
    subscriptions = UserSubscription.objects.filter(status='expired')
    serializer = UserSubscriptionSerializer(subscriptions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
