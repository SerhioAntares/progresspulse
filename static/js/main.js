// Этот файл описывает реакцию сайта на действия пользователя
document.addEventListener('DOMContentLoaded', function() {
    const burger = document.querySelector('.burger-btn');
    const menu = document.querySelector('.sidebar');
    const overlay = document.getElementById('overlay');
    
    if (burger && menu) {
        burger.addEventListener('click', function() {
            menu.classList.toggle('open');
            overlay.classList.toggle('hidden');
        });
    }
    
    if (overlay) {
        overlay.addEventListener('click', function() {
            menu.classList.remove('open');
            overlay.classList.add('hidden');
        });
    }
    
    // Закрытие при клике вне меню
    document.addEventListener('click', function(event) {
        if (menu && menu.classList.contains('open')) {
            if (!burger.contains(event.target) && !menu.contains(event.target)) {
                menu.classList.remove('open');
                overlay.classList.add('hidden');
            }
        }
    });
});

const imageNumbers = []; // создаём пустой список
for (let i = 1; i <= 36; i++) { // в цикле от 1 до 40 включительно
    imageNumbers.push(i); // добавляем цифру в список
}

function shuffleArray(array) { // создаём функцию перемешивания списка
    for (let i = array.length - 1; i > 0; i--) { // В цикле от длины списка -1 до 0
        const j = Math.floor(Math.random() * (i + 1)); // Получаем случайное число от 0 до длины списка
        [array[i], array[j]] = [array[j], array[i]]; // Меняем местами то число на котором остановились и случайное полученное строчкой выше
    }
    return array;  // Возвращаем список
}

function stringsFilling(inner, imageNumbers) { // Функция заполнения ленты изображениями
    const shuffled = shuffleArray([...imageNumbers]); // Переменной shuffled присваиваем перемешанную копию списка
    inner.innerHTML = ''; // Очищаем внутренний блок
    for (let copy = 0; copy < 5; copy++) { // В цикле от 0 до 5
        shuffled.forEach(num => { // Для каждого элемента в перемешанном списке
            const img = document.createElement('img'); // Создаём элемент img
            img.src = `/static/images/${num}.jpg`; // Устанавливаем путь
            img.alt = `Image ${num}`; // Альтернативный текст
            img.loading = 'lazy'; // Загрузка только перед тем как нужно показать
            inner.appendChild(img); // Добавляем картинку в конец ленты
        });
    }
}

function createImageStrip(containerId) { // Функция создания ленты с картинками
    const container = document.getElementById(containerId); // Ищем элемент по ID
    if (!container) return null; // Если не находим возвращаем null
    
    const stripInner = document.createElement('div'); // Создаём новый элемент div в памяти
    stripInner.className = 'strip-inner'; // Присваиваем ему класс strip-inner
    
    stringsFilling(stripInner, imageNumbers); // Вызываем функцию заполнения ленты изображениями
    
    container.appendChild(stripInner); // Добавляем ленту в контейнер
    return { container, stripInner }; // Возвращаем контейнер и ленту
}

const leftStrip = createImageStrip('left-strip'); // Присваиваем переменной результат выполнения функции создания ленты
const rightStrip = createImageStrip('right-strip'); // Присваиваем переменной результат выполнения функции создания ленты

let lastScrollY = 0; // Точка отсчёта скролла, изначально 0
let currentOffset = 0; // Накопленное смещение скролла в пикселях, изначально 0

function updateStrips() { // Функция смещения лент
    if (!leftStrip || !rightStrip) return; // Если ленты не загрузились, выходим из функции
    
    const scrollY = window.scrollY; // Получаем текущее смещение скролла от верха страницы в пикселях
    const delta = scrollY - lastScrollY; // Вычисляем изменение с прошлого вызова функции
    
    currentOffset += delta * 2; // Добавляем к накопленному смещению треть от изменения смещения, умножаем изменение на 2, чтоб ускорить скролл лент в 2 раза
    
    leftStrip.stripInner.style.transform = `translateY(${-currentOffset}px)`; // Проматываем левую ленту к накопленному смещению
    rightStrip.stripInner.style.transform = `translateY(${-currentOffset}px)`; // Проматываем правую ленту к накопленному смещению
    
    lastScrollY = scrollY; // Точке отсчёта скролла приравниваем текущее смещение скролла
    
    checkInfinite(leftStrip); // Вызываем функцию проверки бесконечности для левой ленты
    checkInfinite(rightStrip); // Для правой ленты
    
    requestAnimationFrame(updateStrips); // Просим браузер вызвать функцию updateStrips снова перед следующим кадром анимации (обычно 60 раз в секунду)
}

function checkInfinite(strip) { // Функция проверки бесконечности
    if (!strip) return; // Если лента не загрузилась выходим из функции
    
    const inner = strip.stripInner; // Выносим содержимое ленты в переменную содержимое
    const innerHeight = inner.scrollHeight; // Выносим высоту всей ленты в переменную высота содержимого
    const transform = inner.style.transform; // В переменную трансформ записываем строку с указанием количества пикселей смещения
    const match = transform.match(/translateY\(([-\d.]+)px\)/); // Ищем в переменной трансформ регулярное выражение и записываем в переменную match
    const currentY = match ? parseFloat(match[1]) : 0; //  Если нашлось то преобразуем в число, если нет, то 0
    
    if (Math.abs(currentY) > innerHeight / 3) { // Если прокрутили слишком далеко (абсолютное смещение больше трети всех картинок)
        inner.style.transform = 'translateY(0)'; // Ставим картинки обратно в начальное положение
        stringsFilling(inner, imageNumbers); // Вызываем функцию заполнения ленты изображениями
    }
}

updateStrips(); // Запускаем функцию смещения лент