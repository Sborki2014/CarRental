// Базовый URL нашего бэкенда
const API_URL = "http://127.0.0.1:8000";

// Вспомогательная функция для получения заголовков с токеном
function getHeaders() {
    const token = localStorage.getItem("token");
    return {
        "Content-Type": "application/json",
        ...(token ? { "Authorization": `Bearer ${token}` } : {})
    };
}

// Получить список доступных машин
async function getCars() {
    const response = await fetch(`${API_URL}/cars/`);
    return response.json();
}

// Получить список стоянок (если понадобится)
async function getSpots() {
    const response = await fetch(`${API_URL}/spots/`);
    return response.json();
}

// Логин
async function login(email, password) {
    // FastAPI OAuth2 ожидает form-data, а не JSON
    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    const response = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formData
    });
    
    if (!response.ok) throw new Error("Неверный email или пароль");
    return response.json();
}

// Бронирование машины
async function bookCar(carId, startDate, endDate) {
    const response = await fetch(`${API_URL}/bookings/`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify({
            car_id: carId,
            start_date: startDate,
            end_date: endDate
        })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Ошибка бронирования");
    }
    return response.json();
}