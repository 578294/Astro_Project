# horoscope/views.py - УПРОЩЕННАЯ ВЕРСИЯ
import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import HoroscopeRequest, UserProfile
from .utils import horoscope_service


def index(request):
    """Главная страница"""
    zodiac_data = [
        {'value': 'aries', 'name': 'Овен', 'emoji': '♈', 'dates': '21 марта - 19 апреля'},
        {'value': 'taurus', 'name': 'Телец', 'emoji': '♉', 'dates': '20 апреля - 20 мая'},
        {'value': 'gemini', 'name': 'Близнецы', 'emoji': '♊', 'dates': '21 мая - 20 июня'},
        {'value': 'cancer', 'name': 'Рак', 'emoji': '♋', 'dates': '21 июня - 22 июля'},
        {'value': 'leo', 'name': 'Лев', 'emoji': '♌', 'dates': '23 июля - 22 августа'},
        {'value': 'virgo', 'name': 'Дева', 'emoji': '♍', 'dates': '23 августа - 22 сентября'},
        {'value': 'libra', 'name': 'Весы', 'emoji': '♎', 'dates': '23 сентября - 22 октября'},
        {'value': 'scorpio', 'name': 'Скорпион', 'emoji': '♏', 'dates': '23 октября - 21 ноября'},
        {'value': 'sagittarius', 'name': 'Стрелец', 'emoji': '♐', 'dates': '22 ноября - 21 декабря'},
        {'value': 'capricorn', 'name': 'Козерог', 'emoji': '♑', 'dates': '22 декабря - 19 января'},
        {'value': 'aquarius', 'name': 'Водолей', 'emoji': '♒', 'dates': '20 января - 18 февраля'},
        {'value': 'pisces', 'name': 'Рыбы', 'emoji': '♓', 'dates': '19 февраля - 20 марта'}
    ]

    context = {'zodiac_data': zodiac_data}
    return render(request, 'horoscope/index.html', context)


def register(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Заполните все поля')
            return render(request, 'horoscope/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Пользователь с таким именем уже существует')
            return render(request, 'horoscope/register.html')

        # Создаем пользователя
        user = User.objects.create_user(
            username=username,
            password=password
        )

        # Автоматический вход
        login(request, user)
        messages.success(request, 'Регистрация успешна!')
        return redirect('index')

    return render(request, 'horoscope/register.html')


def login_view(request):
    """Авторизация пользователя"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Заполните все поля')
            return render(request, 'horoscope/login.html')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')

    return render(request, 'horoscope/login.html')


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы')
    return redirect('index')


@login_required
def profile(request):
    """Профиль пользователя"""
    # Убедимся, что профиль существует
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # Обработка обновления профиля
        first_name = request.POST.get('first_name')
        birth_date = request.POST.get('birth_date')
        birth_place = request.POST.get('birth_place')

        if first_name:
            request.user.first_name = first_name
            request.user.save()

        if birth_date or birth_place:
            if birth_date:
                profile.birth_date = birth_date
            if birth_place:
                profile.birth_place = birth_place
            profile.save()

            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('profile')

    # История запросов гороскопов
    horoscope_history = HoroscopeRequest.objects.filter(user=request.user).order_by('-created_at')[:10]

    # Добавляем эмодзи для отображения в шаблоне
    emoji_map = {
        'aries': '♈', 'taurus': '♉', 'gemini': '♊', 'cancer': '♋',
        'leo': '♌', 'virgo': '♍', 'libra': '♎', 'scorpio': '♏',
        'sagittarius': '♐', 'capricorn': '♑', 'aquarius': '♒', 'pisces': '♓'
    }

    for horoscope in horoscope_history:
        horoscope.zodiac_emoji = emoji_map.get(horoscope.zodiac_sign, '')

    context = {
        'horoscope_history': horoscope_history,
    }
    return render(request, 'horoscope/profile.html', context)


@csrf_exempt
def get_horoscope_api(request):
    """API endpoint для получения гороскопа"""
    if request.method == 'POST':
        try:
            # Проверяем авторизацию
            if not request.user.is_authenticated:
                return JsonResponse({
                    'success': False,
                    'error': 'Требуется авторизация'
                }, status=401)

            data = json.loads(request.body)
            zodiac_sign = data.get('zodiac_sign')
            period = data.get('period')

            if not zodiac_sign or not period:
                return JsonResponse({
                    'success': False,
                    'error': 'Не указан знак зодиака или период'
                })

            # Валидация
            valid_periods = ['today', 'tomorrow', 'week', 'month', 'year']
            valid_zodiacs = ['aries', 'taurus', 'gemini', 'cancer', 'leo', 'virgo',
                             'libra', 'scorpio', 'sagittarius', 'capricorn', 'aquarius', 'pisces']

            if period not in valid_periods or zodiac_sign not in valid_zodiacs:
                return JsonResponse({
                    'success': False,
                    'error': 'Неверные данные'
                })

            # Сохраняем запрос в базу
            horoscope_request = HoroscopeRequest.objects.create(
                user=request.user,
                zodiac_sign=zodiac_sign,
                period=period,
                ip_address=_get_client_ip(request)
            )

            # Получаем гороскоп от GPT
            result = horoscope_service.get_horoscope(zodiac_sign, period)

            return JsonResponse(result)

        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Неверный формат JSON'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Ошибка сервера: {str(e)}'
            }, status=500)

    return JsonResponse({'success': False, 'error': 'Метод не разрешен'}, status=405)


def _get_client_ip(request):
    """Получение IP адреса клиента"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR', '')