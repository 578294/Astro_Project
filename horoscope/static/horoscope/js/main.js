// horoscope/static/horoscope/js/main.js
// Данные знаков зодиака
const zodiacData = [
    { value: 'aries', name: 'Овен', emoji: '♈', dates: '21 марта - 19 апреля' },
    { value: 'taurus', name: 'Телец', emoji: '♉', dates: '20 апреля - 20 мая' },
    { value: 'gemini', name: 'Близнецы', emoji: '♊', dates: '21 мая - 20 июня' },
    { value: 'cancer', name: 'Рак', emoji: '♋', dates: '21 июня - 22 июля' },
    { value: 'leo', name: 'Лев', emoji: '♌', dates: '23 июля - 22 августа' },
    { value: 'virgo', name: 'Дева', emoji: '♍', dates: '23 августа - 22 сентября' },
    { value: 'libra', name: 'Весы', emoji: '♎', dates: '23 сентября - 22 октября' },
    { value: 'scorpio', name: 'Скорпион', emoji: '♏', dates: '23 октября - 21 ноября' },
    { value: 'sagittarius', name: 'Стрелец', emoji: '♐', dates: '22 ноября - 21 декабря' },
    { value: 'capricorn', name: 'Козерог', emoji: '♑', dates: '22 декабря - 19 января' },
    { value: 'aquarius', name: 'Водолей', emoji: '♒', dates: '20 января - 18 февраля' },
    { value: 'pisces', name: 'Рыбы', emoji: '♓', dates: '19 февраля - 20 марта' }
];

// Создание звездного фона
function createStars() {
    const starsContainer = document.getElementById('stars');
    const starCount = 100;

    for (let i = 0; i < starCount; i++) {
        const star = document.createElement('div');
        star.classList.add('star');

        const x = Math.random() * 100;
        const y = Math.random() * 100;
        const size = Math.random() * 3;
        const delay = Math.random() * 5;

        star.style.left = `${x}%`;
        star.style.top = `${y}%`;
        star.style.width = `${size}px`;
        star.style.height = `${size}px`;
        star.style.animationDelay = `${delay}s`;

        starsContainer.appendChild(star);
    }
}

// Форматирование даты
function formatDate(date) {
    const months = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
                   'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'];
    return `${date.getDate()} ${months[date.getMonth()]}`;
}

// Заполнение периодов
function populatePeriods() {
    const periodSelect = document.getElementById('period');
    const today = new Date();
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);

    const weekStart = new Date(today);
    const dayOfWeek = today.getDay();
    const diffToMonday = dayOfWeek === 0 ? -6 : 1 - dayOfWeek;
    weekStart.setDate(today.getDate() + diffToMonday);
    const weekEnd = new Date(weekStart);
    weekEnd.setDate(weekStart.getDate() + 6);

    const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
    const monthEnd = new Date(today.getFullYear(), today.getMonth() + 1, 0);

    const periods = {
        today: `Сегодня (${formatDate(today)})`,
        tomorrow: `Завтра (${formatDate(tomorrow)})`,
        week: `Неделя (${formatDate(weekStart)} - ${formatDate(weekEnd)})`,
        month: `Месяц (${formatDate(monthStart)} - ${formatDate(monthEnd)})`,
        year: `Год (${today.getFullYear()})`
    };

    periodSelect.innerHTML = '';
    for (const [key, value] of Object.entries(periods)) {
        const option = document.createElement('option');
        option.value = key;
        option.textContent = value;
        periodSelect.appendChild(option);
    }
}

// Показать/скрыть секцию
function showSection(sectionId) {
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(sectionId).classList.add('active');
}

// Парсинг гороскопа по категориям
function parseHoroscope(text) {
    const categories = {};
    const lines = text.split('\n');
    let currentCategory = '';
    let content = [];

    lines.forEach(line => {
        const trimmed = line.trim();
        if (trimmed && '🌟💖💼🌿📚💫🎯'.includes(trimmed[0])) {
            if (currentCategory && content.length > 0) {
                categories[currentCategory] = content.join('\n').trim();
            }
            currentCategory = trimmed;
            content = [];
        } else if (currentCategory && trimmed) {
            content.push(trimmed);
        }
    });

    if (currentCategory && content.length > 0) {
        categories[currentCategory] = content.join('\n').trim();
    }

    return categories;
}

// Показать категорию
function showCategory(categoryKey) {
    document.querySelectorAll('.category-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelectorAll('.category-content').forEach(content => {
        content.classList.remove('active');
    });

    const btn = document.querySelector(`[data-category="${categoryKey}"]`);
    const content = document.getElementById(`category-${categoryKey.replace(/[^\w]/g, '')}`);

    if (btn) btn.classList.add('active');
    if (content) content.classList.add('active');
}

// Отображение результатов
function displayResults(zodiacSign, period, horoscopeData) {
    const zodiac = zodiacData.find(z => z.value === zodiacSign);
    const categories = parseHoroscope(horoscopeData.horoscope);

    // Заголовок
    document.getElementById('result-zodiac-sign').textContent = `${zodiac.emoji} ${zodiac.name}`;
    document.getElementById('result-period').textContent =
        document.getElementById('period').options[document.getElementById('period').selectedIndex].text;

    // Навигация по категориям
    const navContainer = document.getElementById('categories-nav');
    navContainer.innerHTML = '';
    Object.keys(categories).forEach(category => {
        const btn = document.createElement('button');
        btn.className = 'category-btn';
        btn.setAttribute('data-category', category);
        btn.textContent = category;
        btn.onclick = () => showCategory(category);
        navContainer.appendChild(btn);
    });

    // Контент категорий
    const contentContainer = document.getElementById('categories-content');
    contentContainer.innerHTML = '';
    Object.entries(categories).forEach(([category, content]) => {
        const div = document.createElement('div');
        div.className = 'category-content';
        div.id = `category-${category.replace(/[^\w]/g, '')}`;
        div.innerHTML = `
            <div class="category-title">${category}</div>
            <div class="category-text">${content}</div>
        `;
        contentContainer.appendChild(div);
    });

    // Показать первую категорию
    const firstCategory = Object.keys(categories)[0];
    if (firstCategory) {
        showCategory(firstCategory);
    }

    showSection('results-section');
}

// Получение гороскопа через API
async function getHoroscope(zodiacSign, period) {
    try {
        const response = await fetch('/api/horoscope/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                zodiac_sign: zodiacSign,
                period: period
            })
        });

        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error fetching horoscope:', error);
        return {
            success: false,
            error: 'Ошибка соединения с сервером'
        };
    }
}

// Инициализация приложения
function initApp() {
    createStars();
    populatePeriods();

    // Получение гороскопа
    document.getElementById('get-horoscope').onclick = async () => {
        const zodiacSign = document.getElementById('zodiac-sign').value;
        const period = document.getElementById('period').value;

        if (!zodiacSign) {
            alert('Выберите знак зодиака');
            return;
        }

        showSection('loading-section');
        const result = await getHoroscope(zodiacSign, period);

        if (result.success) {
            displayResults(zodiacSign, period, result);
        } else {
            alert(result.error || 'Ошибка при получении гороскопа');
            showSection('main-form');
        }
    };
}

// Глобальные функции
window.showSection = showSection;