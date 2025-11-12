# horoscope/utils.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
from openai import OpenAI
from django.conf import settings
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class GPT5HoroscopeService:
    def __init__(self):
        # Проверяем наличие ключа API
        if not getattr(settings, 'PROXYAPI_KEY', None):
            logger.error("PROXYAPI_KEY not found in settings")
            raise ValueError("API key not configured")

        self.client = OpenAI(
            api_key=settings.PROXYAPI_KEY,
            base_url=settings.PROXYAPI_BASE_URL,
        )
        self.model = "gpt-3.5-turbo"  # Используем доступную модель

        # Данные знаков зодиака
        self.zodiac_info = {
            'aries': {
                'name': 'Овен', 'emoji': '♈', 'element': 'Огонь', 'planet': 'Марс',
                'dates': '21 марта - 19 апреля', 'traits': ['энергичный', 'смелый', 'инициативный']
            },
            'taurus': {
                'name': 'Телец', 'emoji': '♉', 'element': 'Земля', 'planet': 'Венера',
                'dates': '20 апреля - 20 мая', 'traits': ['надежный', 'терпеливый', 'практичный']
            },
            'gemini': {
                'name': 'Близнецы', 'emoji': '♊', 'element': 'Воздух', 'planet': 'Меркурий',
                'dates': '21 мая - 20 июня', 'traits': ['общительный', 'любознательный', 'адаптивный']
            },
            'cancer': {
                'name': 'Рак', 'emoji': '♋', 'element': 'Вода', 'planet': 'Луна',
                'dates': '21 июня - 22 июля', 'traits': ['заботливый', 'интуитивный', 'эмоциональный']
            },
            'leo': {
                'name': 'Лев', 'emoji': '♌', 'element': 'Огонь', 'planet': 'Солнце',
                'dates': '23 июля - 22 августа', 'traits': ['щедрый', 'творческий', 'уверенный']
            },
            'virgo': {
                'name': 'Дева', 'emoji': '♍', 'element': 'Земля', 'planet': 'Меркурий',
                'dates': '23 августа - 22 сентября', 'traits': ['аналитичный', 'внимательный', 'практичный']
            },
            'libra': {
                'name': 'Весы', 'emoji': '♎', 'element': 'Воздух', 'planet': 'Венера',
                'dates': '23 сентября - 22 октября', 'traits': ['гармоничный', 'дипломатичный', 'эстетичный']
            },
            'scorpio': {
                'name': 'Скорпион', 'emoji': '♏', 'element': 'Вода', 'planet': 'Плутон',
                'dates': '23 октября - 21 ноября', 'traits': ['страстный', 'проницательный', 'решительный']
            },
            'sagittarius': {
                'name': 'Стрелец', 'emoji': '♐', 'element': 'Огонь', 'planet': 'Юпитер',
                'dates': '22 ноября - 21 декабря', 'traits': ['оптимистичный', 'авантюрный', 'философский']
            },
            'capricorn': {
                'name': 'Козерог', 'emoji': '♑', 'element': 'Земля', 'planet': 'Сатурн',
                'dates': '22 декабря - 19 января', 'traits': ['амбициозный', 'дисциплинированный', 'ответственный']
            },
            'aquarius': {
                'name': 'Водолей', 'emoji': '♒', 'element': 'Воздух', 'planet': 'Уран',
                'dates': '20 января - 18 февраля', 'traits': ['инновационный', 'гуманитарный', 'независимый']
            },
            'pisces': {
                'name': 'Рыбы', 'emoji': '♓', 'element': 'Вода', 'planet': 'Нептун',
                'dates': '19 февраля - 20 марта', 'traits': ['сочувствующий', 'творческий', 'интуитивный']
            }
        }

    def get_horoscope(self, sign, period):
        """Генерация полного гороскопа с помощью GPT с четким разделением на категории"""
        try:
            if sign not in self.zodiac_info:
                return self._get_fallback_horoscope(sign, period)

            zodiac_data = self.zodiac_info[sign]
            period_dates = self._get_period_dates(period)

            prompt = self._build_prompt(zodiac_data, period, period_dates)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7,
            )

            horoscope_text = response.choices[0].message.content.strip() if response.choices else ''

            if not horoscope_text:
                horoscope_text = self._get_fallback_horoscope_text(zodiac_data, period)

            return {
                'success': True,
                'horoscope': horoscope_text,
                'period_dates': period_dates
            }

        except Exception as e:
            logger.error(f"GPT horoscope generation failed: {str(e)}")
            return self._get_fallback_horoscope(sign, period)

    def _build_prompt(self, zodiac_data, period, period_dates):
        """Создание промпта для GPT с четким разделением категорий"""

        period_names = {
            'today': 'сегодня',
            'tomorrow': 'завтра',
            'week': 'на этой неделе',
            'month': 'в этом месяce',
            'year': 'в этом году'
        }

        period_name = period_names.get(period, 'сегодня')

        prompt = f"""
СОСТАВЬ ПОДРОБНЫЙ ГОРОСКОП ДЛЯ ЗНАКА {zodiac_data['name']} {zodiac_data['emoji']}
НА ПЕРИОД: {period_name} ({period_dates})

ИНФОРМАЦИЯ О ЗНАКЕ:
- Стихия: {zodiac_data['element']}
- Правящая планета: {zodiac_data['planet']}
- Основные черты: {', '.join(zodiac_data['traits'])}

ОБЯЗАТЕЛЬНАЯ СТРУКТУРА (соблюдай точно!):

🌟 ОБЩИЙ ПРОГНОЗ
[Опиши общую энергетику периода, основные тенденции и настроение для {zodiac_data['name']}. Будь конкретным и вдохновляющим.]

💖 ЛИЧНАЯ ЖИЗНЬ И ОТНОШЕНИЯ
[Расскажи о романтических отношениях, семейных делах и социальных связях. Дай практические советы для гармонизации отношений.]

💼 КАРЬЕРА И ФИНАНСЫ
[Опиши профессиональные возможности, финансовые перспективы и деловое сотрудничество. Дай конкретные рекомендации для карьерного роста.]

🌿 ЗДОРОВЬЕ И САМОЧУВСТВИЕ
[Расскажи об энергетическом уровне, возможных проблемах со здоровьем и дай рекомендации по образу жизни и профилактике.]

📚 ЛИЧНОСТНЫЙ РОСТ И ДУХОВНОСТЬ
[Опиши возможности для развития, внутренние инсайты и дай рекомендации для самосовершенствования и духовного роста.]

💫 АСТРОЛОГИЧЕСКИЕ АСПЕКТЫ
[Объясни астрологические влияния на знак {zodiac_data['name']} в этот период простым языком.]

🎯 ПРАКТИЧЕСКИЕ РЕКОМЕНДАЦИИ
[Дай конкретные, выполнимые советы для максимального использования возможностей периода.]

ВАЖНЫЕ ТРЕБОВАНИЯ:
1. Каждая категория ДОЛЖНА начинаться с новой строки с эмодзи и названия КАПСЛОКОМ
2. Между категориями НЕ должно быть пустых строк
3. Тон: профессиональный, позитивный, мотивирующий
4. Учитывай особенности знака {zodiac_data['name']}
5. Будь конкретным и давай практические рекомендации
6. Не используй markdown разметку, только чистый текст
"""

        return prompt

    def _get_system_prompt(self):
        """Системный промпт для GPT"""
        return f"""
Ты - высококвалифицированный астролог с 25-летним опытом работы. 
Твои гороскопы известны точностью, глубиной и практической пользой.

СЕГОДНЯШНЯЯ ДАТА: {datetime.now().strftime("%d.%m.%Y")}

КРИТИЧЕСКИ ВАЖНО:
- Строго соблюдай структуру категорий
- Каждая категория должна начинаться с эмодзи и названия КАПСЛОКОМ
- Не добавляй лишних пустых строк между категориями
- Будь конкретным и практичным в рекомендациях
- Сохраняй позитивный и поддерживающий тон
- Учитывай уникальные характеристики каждого знака зодиака

Твои гороскопы помогают людям лучше понимать себя и эффективнее использовать энергии космоса.
"""

    def _get_period_dates(self, period):
        """Генерация дат для периодов"""
        today = datetime.now()

        if period == 'today':
            return f"Сегодня ({self._format_date(today)})"
        elif period == 'tomorrow':
            tomorrow = today + timedelta(days=1)
            return f"Завтра ({self._format_date(tomorrow)})"
        elif period == 'week':
            start_week = today - timedelta(days=today.weekday())
            end_week = start_week + timedelta(days=6)
            return f"Неделя ({self._format_date(start_week)} - {self._format_date(end_week)})"
        elif period == 'month':
            month_start = today.replace(day=1)
            next_month = today.replace(day=28) + timedelta(days=4)
            month_end = next_month - timedelta(days=next_month.day)
            return f"Месяц ({self._format_date(month_start)} - {self._format_date(month_end)})"
        elif period == 'year':
            return f"Год ({today.year})"
        else:
            return f"Период {period}"

    def _format_date(self, date):
        """Форматирование даты"""
        months = [
            'января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
            'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'
        ]
        return f"{date.day} {months[date.month - 1]}"

    def _get_fallback_horoscope_text(self, zodiac_data, period):
        """Резервный текст гороскопа с правильной структурой"""
        return f"""🌟 ОБЩИЙ ПРОГНОЗ
Для {zodiac_data['name']} этот период обещает быть насыщенным и продуктивным. Используйте свою природную {zodiac_data['traits'][0]} для достижения целей.

💖 ЛИЧНАЯ ЖИЗНЬ И ОТНОШЕНИЯ
Прекрасное время для укрепления отношений. Проявляйте искренность и открытость в общении с близкими.

💼 КАРЬЕРА И ФИНАНСЫ
Благоприятный период для профессионального роста. Смело беритесь за новые проекты и проявляйте инициативу.

🌿 ЗДОРОВЬЕ И САМОЧУВСТВИЕ
Обратите внимание на баланс между работой и отдыхом. Рекомендуется умеренная физическая активность.

📚 ЛИЧНОСТНЫЙ РОСТ И ДУХОВНОСТЬ
Идеальное время для обучения и саморазвития. Откройтесь новым знаниям и впечатлениям.

💫 АСТРОЛОГИЧЕСКИЕ АСПЕКТЫ
Планета {zodiac_data['planet']} оказывает благоприятное влияние на знак {zodiac_data['name']} в этот период.

🎯 ПРАКТИЧЕСКИЕ РЕКОМЕНДАЦИИ
Составьте план действий и следуйте ему. Не бойтесь проявлять инициативу и доверяйте своей интуиции."""

    def _get_fallback_horoscope(self, sign, period):
        """Резервный гороскоп на случай ошибки"""
        zodiac_data = self.zodiac_info.get(sign, {
            'name': 'Неизвестный знак', 'traits': [''],
            'planet': 'Неизвестная планета'
        })

        return {
            'success': True,
            'horoscope': self._get_fallback_horoscope_text(zodiac_data, period),
            'period_dates': self._get_period_dates(period)
        }


# Создаем глобальный экземпляр сервиса
try:
    horoscope_service = GPT5HoroscopeService()
except Exception as e:
    logger.error(f"Failed to initialize horoscope service: {e}")
    horoscope_service = None