const { useState, useEffect, useRef } = React;

// --- Компонент Карты ---
function MapView({ cars }) {
    const mapContainerRef = useRef(null);
    const mapInstance = useRef(null);
    const markersRef = useRef([]); // Массив для хранения маркеров, чтобы их можно было удалять

    useEffect(() => {
        // Инициализация карты (только один раз)
        if (!mapInstance.current) {
            mapInstance.current = new maplibregl.Map({
                container: mapContainerRef.current,
                style: 'https://tiles.openfreemap.org/styles/liberty', // Бесплатный стиль от OpenFreeMap
                center: [37.6173, 55.7558], // В MapLibre сначала долгота, потом широта
                zoom: 11
            });

            // Добавляем элементы управления (зум и вращение)
            mapInstance.current.addControl(new maplibregl.NavigationControl());
        }

        // Очищаем старые маркеры перед добавлением новых
        markersRef.current.forEach(marker => marker.remove());
        markersRef.current = [];

        // Добавляем маркеры для машин
        cars.forEach(car => {
            if (car.parking_spot) {
                const { lat, lng } = car.parking_spot;
                
                // Создаем DOM-элемент для маркера (в MapLibre маркеры могут быть HTML-элементами)
                const el = document.createElement('div');
                el.className = 'custom-marker';

                // Создаем всплывающее окно
                const popup = new maplibregl.Popup({ offset: 25 })
                    .setHTML(`<b>${car.brand} ${car.model}</b><br>${car.plate_number}<br>Цена: ${car.price_per_day} руб/день`);

                // Добавляем маркер на карту
                const marker = new maplibregl.Marker({ element: el })
                    .setLngLat([lng, lat])
                    .setPopup(popup)
                    .addTo(mapInstance.current);

                markersRef.current.push(marker);
            }
        });

    }, [cars]);

    // Важно: в MapLibre нужно задать высоту контейнера через CSS или атрибут style
    return <div ref={mapContainerRef} id="map" style={{ height: '500px', width: '100%', borderRadius: '16px' }}></div>;
}

// --- Скелетон загрузки ---
function SkeletonGrid() {
    return (
        <div className="cars-grid">
            {[1, 2, 3, 4].map(i => <div key={i} className="skeleton-card"></div>)}
        </div>
    );
}

// --- Компонент Профиля ---
function Profile({ token, setMessage }) {
    const [bookings, setBookings] = useState([]);
    const [loading, setLoading] = useState(true);

    const fetchBookings = () => {
        fetch("http://127.0.0.1:8000/bookings/my", { headers: { "Authorization": `Bearer ${token}` } })
            .then(res => res.json()).then(data => { setBookings(data); setLoading(false); })
            .catch(() => setLoading(false));
    };

    useEffect(() => { fetchBookings(); }, [token]);

    const cancelBooking = async (id) => {
        try {
            const res = await fetch(`http://127.0.0.1:8000/bookings/${id}`, {
                method: "DELETE", headers: { "Authorization": `Bearer ${token}` }
            });
            if (res.ok) {
                setMessage("Бронь отменена");
                fetchBookings();
            }
        } catch (e) { setMessage("Ошибка отмены"); }
    };

    if (loading) return <p>Загрузка...</p>;

    return (
        <div className="table-container">
            <h2 style={{ marginBottom: '20px', color: 'var(--primary-blue)' }}>Мои бронирования</h2>
            {bookings.length === 0 ? <p>У вас пока нет броней.</p> : (
                <table>
                    <thead><tr><th>Машина</th><th>Даты</th><th>Статус</th><th>Действие</th></tr></thead>
                    <tbody>
                        {bookings.map(b => (
                            <tr key={b.id}>
                                <td style={{ fontWeight: '600' }}>{b.car?.brand} {b.car?.model}</td>
                                <td>{b.start_date} — {b.end_date}</td>
                                <td>
                                    <span style={{ 
                                        padding: '5px 10px', borderRadius: '20px', fontSize: '13px', fontWeight: '600',
                                        background: b.status === 'active' ? '#e8f5e9' : '#f5f5f5',
                                        color: b.status === 'active' ? '#2e7d32' : '#757575'
                                    }}>
                                        {b.status === 'active' ? 'Активна' : 'Отменена'}
                                    </span>
                                </td>
                                <td>
                                    {b.status === 'active' && (
                                        <button className="btn btn-danger" style={{ padding: '8px 15px' }} onClick={() => cancelBooking(b.id)}>Отменить</button>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}

// --- Компонент Админки ---
function AdminPanel({ token, setMessage, refreshCars }) {
    const [users, setUsers] = useState([]);
    const [cars, setCars] = useState([]);
    const [newCar, setNewCar] = useState({ brand: "", model: "", plate_number: "", price_per_day: 0, parking_spot_id: 1 });

    const fetchAdminData = () => {
        fetch("http://127.0.0.1:8000/users/", { headers: { "Authorization": `Bearer ${token}` } })
            .then(res => res.json()).then(data => setUsers(data));
        fetch("http://127.0.0.1:8000/cars/?status=").then(res => res.json()).then(data => setCars(data));
    };

    useEffect(() => { fetchAdminData(); }, [token]);

    const handleAddCar = async (e) => {
        e.preventDefault();
        try {
            const res = await fetch("http://127.0.0.1:8000/cars/", {
                method: "POST",
                headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}` },
                body: JSON.stringify(newCar)
            });
            if (res.ok) {
                setMessage("Машина добавлена!");
                fetchAdminData();
                refreshCars();
            } else { setMessage("Ошибка добавления"); }
        } catch (e) { setMessage("Ошибка добавления"); }
    };

    return (
        <div>
            <div className="table-container">
                <h2 style={{ marginBottom: '20px', color: 'var(--primary-blue)' }}>Панель администратора</h2>
                <h3 style={{ fontSize: '18px', marginBottom: '15px' }}>Пользователи ({users.length})</h3>
                <table>
                    <thead><tr><th>ID</th><th>Email</th><th>Роль ID</th></tr></thead>
                    <tbody>{users.map(u => <tr key={u.id}><td>{u.id}</td><td>{u.email}</td><td>{u.role_id}</td></tr>)}</tbody>
                </table>
            </div>

            <div className="table-container">
                <h3 style={{ fontSize: '18px', marginBottom: '15px' }}>Добавить машину</h3>
                <form onSubmit={handleAddCar} style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
                    <input placeholder="Бренд" onChange={e => setNewCar({...newCar, brand: e.target.value})} required style={{ padding: '12px', borderRadius: '10px', border: '2px solid #eee', flex: '1 1 150px' }}/>
                    <input placeholder="Модель" onChange={e => setNewCar({...newCar, model: e.target.value})} required style={{ padding: '12px', borderRadius: '10px', border: '2px solid #eee', flex: '1 1 150px' }}/>
                    <input placeholder="Номер" onChange={e => setNewCar({...newCar, plate_number: e.target.value})} required style={{ padding: '12px', borderRadius: '10px', border: '2px solid #eee', flex: '1 1 100px' }}/>
                    <input type="number" placeholder="Цена" onChange={e => setNewCar({...newCar, price_per_day: parseFloat(e.target.value)})} required style={{ padding: '12px', borderRadius: '10px', border: '2px solid #eee', flex: '1 1 100px' }}/>
                    <select onChange={e => setNewCar({...newCar, parking_spot_id: parseInt(e.target.value)})} style={{ padding: '12px', borderRadius: '10px', border: '2px solid #eee', flex: '1 1 150px' }}>
                        <option value="1">Кремль</option>
                        <option value="2">Парк Горького</option>
                        <option value="3">МГУ</option>
                    </select>
                    <button type="submit" className="btn btn-success" style={{ flex: '1 1 100px' }}>Добавить</button>
                </form>
            </div>

            <div className="table-container">
                <h3 style={{ fontSize: '18px', marginBottom: '15px' }}>Все машины ({cars.length})</h3>
                <table>
                    <thead><tr><th>ID</th><th>Машина</th><th>Статус</th></tr></thead>
                    <tbody>{cars.map(c => <tr key={c.id}><td>{c.id}</td><td style={{ fontWeight: '600' }}>{c.brand} {c.model}</td><td>{c.status}</td></tr>)}</tbody>
                </table>
            </div>
        </div>
    );
}

// --- Компонент Формы Входа в Шапке ---
function HeaderAuth({ email, setEmail, password, setPassword, isRegistering, setIsRegistering, handleLogin, handleRegister, token, handleLogout }) {
    const target = document.getElementById('header-auth');
    if (!target) return null;

    return ReactDOM.createPortal(
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
            {!token ? (
                <form onSubmit={isRegistering ? handleRegister : handleLogin} style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                    <input 
                        type="email" 
                        placeholder="Email" 
                        value={email} 
                        onChange={e => setEmail(e.target.value)} 
                        required 
                        style={{ padding: '8px 12px', borderRadius: '8px', border: 'none', fontSize: '14px', outline: 'none' }}
                    />
                    <input 
                        type="password" 
                        placeholder="Пароль" 
                        value={password} 
                        onChange={e => setPassword(e.target.value)} 
                        required 
                        style={{ padding: '8px 12px', borderRadius: '8px', border: 'none', fontSize: '14px', outline: 'none' }}
                    />
                    <button type="submit" className="btn btn-success" style={{ padding: '8px 15px', fontSize: '14px' }}>
                        {isRegistering ? "Регистрация" : "Войти"}
                    </button>
                    <span 
                        style={{ color: 'white', cursor: 'pointer', fontSize: '14px', opacity: 0.8, textDecoration: 'underline' }}
                        onClick={() => setIsRegistering(!isRegistering)}
                    >
                        {isRegistering ? "Вход" : "Регистрация"}
                    </span>
                </form>
            ) : (
                <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
                    <button className="btn btn-danger" onClick={handleLogout} style={{ padding: '8px 15px', fontSize: '14px' }}>Выйти</button>
                </div>
            )}
        </div>,
        target
    );
}

// --- Главный компонент ---
function App() {
    const [cars, setCars] = useState([]);
    const [loading, setLoading] = useState(true);
    const [token, setToken] = useState(localStorage.getItem("token"));
    const [view, setView] = useState("map");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [message, setMessage] = useState("");
    const [isAdmin, setIsAdmin] = useState(false);
    const [isRegistering, setIsRegistering] = useState(false);

    const [bookingCar, setBookingCar] = useState(null);
    const [startDate, setStartDate] = useState("");
    const [endDate, setEndDate] = useState("");
    const [busyDates, setBusyDates] = useState([]);
    const [bookingError, setBookingError] = useState("");

    const startPickerRef = useRef(null);
    const endPickerRef = useRef(null);

    const todayStr = new Date().toISOString().split('T')[0];
    const maxDate = new Date();
    maxDate.setFullYear(maxDate.getFullYear() + 1);
    const maxDateStr = maxDate.toISOString().split('T')[0];

    const loadCars = () => {
        getCars().then(data => { setCars(data); setLoading(false); }).catch(() => setLoading(false));
    };

    useEffect(() => {
        loadCars();
        if (token) {
            try {
                const payload = JSON.parse(atob(token.split('.')[1]));
                setIsAdmin(payload.role === "admin");
            } catch (e) {}
        }
    }, [token]);

    useEffect(() => {
        if (bookingCar) {
            fetch(`http://127.0.0.1:8000/bookings/car/${bookingCar.id}/busy-dates`)
                .then(res => res.json())
                .then(data => {
                    setBusyDates(data);
                    const disabledDates = [];
                    data.forEach(range => {
                        let current = new Date(range.start_date);
                        const end = new Date(range.end_date);
                        while (current <= end) {
                            disabledDates.push(current.toISOString().split('T')[0]);
                            current.setDate(current.getDate() + 1);
                        }
                    });
                    
                    if (startPickerRef.current && endPickerRef.current) {
                        startPickerRef.current.set('disable', disabledDates);
                        endPickerRef.current.set('disable', disabledDates);
                    }
                })
                .catch(console.error);
        } else {
            setBusyDates([]);
            setStartDate("");
            setEndDate("");
            setBookingError("");
        }
    }, [bookingCar]);

    useEffect(() => {
        if (bookingCar) {
            const commonConfig = {
                locale: "ru",
                dateFormat: "Y-m-d",
                minDate: todayStr,
                maxDate: maxDateStr,
                disable: busyDates.length > 0 ? busyDates.map(range => {
                    const dates = [];
                    let current = new Date(range.start_date);
                    const end = new Date(range.end_date);
                    while (current <= end) {
                        dates.push(new Date(current));
                        current.setDate(current.getDate() + 1);
                    }
                    return dates;
                }).flat() : []
            };

            if (startPickerRef.current) startPickerRef.current.destroy();
            if (endPickerRef.current) endPickerRef.current.destroy();

            startPickerRef.current = flatpickr("#start-date-picker", {
                ...commonConfig,
                onChange: (selectedDates, dateStr) => setStartDate(dateStr)
            });

            endPickerRef.current = flatpickr("#end-date-picker", {
                ...commonConfig,
                minDate: startDate || todayStr,
                onChange: (selectedDates, dateStr) => setEndDate(dateStr)
            });
        }
    }, [bookingCar, busyDates]);

    const handleLogin = async (e) => {
        e.preventDefault();
        try {
            const data = await login(email, password);
            localStorage.setItem("token", data.access_token);
            setToken(data.access_token);
            setMessage("Вы успешно вошли!");
        } catch (error) { setMessage(error.message); }
    };

    const handleRegister = async (e) => {
        e.preventDefault();
        try {
            const res = await fetch("http://127.0.0.1:8000/auth/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password })
            });
            if (res.ok) {
                setMessage("Регистрация успешна! Теперь войдите.");
                setIsRegistering(false);
            } else {
                const err = await res.json();
                setMessage(err.detail || "Ошибка регистрации");
            }
        } catch (error) { setMessage("Ошибка сети"); }
    };

    const handleLogout = () => {
        localStorage.removeItem("token");
        setToken(null);
        setIsAdmin(false);
        setView("map");
    };

    const handleBookSubmit = async (e) => {
        e.preventDefault();
        setBookingError("");
        try {
            await bookCar(bookingCar.id, startDate, endDate);
            setMessage(`Машина ${bookingCar.brand} успешно забронирована!`);
            setBookingCar(null);
            loadCars();
        } catch (error) { 
            setBookingError(error.message); 
        }
    };

    return (
        <div>
            {/* Рендерим форму входа в шапку */}
            <HeaderAuth 
                email={email} setEmail={setEmail} 
                password={password} setPassword={setPassword} 
                isRegistering={isRegistering} setIsRegistering={setIsRegistering}
                handleLogin={handleLogin} handleRegister={handleRegister}
                token={token} handleLogout={handleLogout}
            />

            {message && <div className="message">{message}</div>}

            {token && (
                <div className="nav-tabs">
                    <button className={`btn ${view === 'map' ? 'active' : ''}`} onClick={() => setView("map")}>Карта</button>
                    <button className={`btn ${view === 'profile' ? 'active' : ''}`} onClick={() => setView("profile")}>Профиль</button>
                    {isAdmin && <button className={`btn ${view === 'admin' ? 'active' : ''}`} onClick={() => setView("admin")}>Админка</button>}
                </div>
            )}

            {view === 'map' && (
                <div>
                    <MapView cars={cars} />
                    <h2 style={{ marginTop: '30px', color: 'var(--primary-blue)', fontSize: '28px' }}>Доступные автомобили</h2>
                    {loading ? <SkeletonGrid /> : (
                        <div className="cars-grid">
                            {cars.map(car => (
                                <div key={car.id} className="car-card">
                                    <h3>{car.brand} {car.model}</h3>
                                    <div className="plate">{car.plate_number}</div>
                                    <div className="price">{car.price_per_day} ₽ <span>/ день</span></div>
                                    {token ? (
                                        <button className="btn btn-success" onClick={() => setBookingCar(car)}>Забронировать</button>
                                    ) : (
                                        <p style={{ color: '#888', fontSize: '14px', textAlign: 'center' }}>Войдите, чтобы забронировать</p>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}
            
            {view === 'profile' && <Profile token={token} setMessage={setMessage} />}
            {view === 'admin' && isAdmin && <AdminPanel token={token} setMessage={setMessage} refreshCars={loadCars} />}

            {bookingCar && (
                <div className="modal-overlay">
                    <div className="modal-content">
                        <h3>Бронирование</h3>
                        <p style={{ textAlign: 'center', marginBottom: '20px', color: 'var(--text-gray)' }}>{bookingCar.brand} {bookingCar.model}</p>
                        
                        <form onSubmit={handleBookSubmit}>
                            <label>Дата начала:</label>
                            <input type="text" id="start-date-picker" placeholder="Выберите дату" required style={{ marginBottom: '15px', width: '100%', padding: '12px', border: '2px solid #eee', borderRadius: '10px' }} />
                            
                            <label>Дата окончания:</label>
                            <input type="text" id="end-date-picker" placeholder="Выберите дату" required style={{ marginBottom: '15px', width: '100%', padding: '12px', border: '2px solid #eee', borderRadius: '10px' }} />

                            {bookingError && <div style={{ color: '#e74c3c', fontSize: '14px', marginBottom: '15px', fontWeight: '600', textAlign: 'center' }}>{bookingError}</div>}

                            <div style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
                                <button type="submit" className="btn btn-success" style={{ flex: 1 }}>Подтвердить</button>
                                <button type="button" className="btn btn-danger" style={{ flex: 1 }} onClick={() => setBookingCar(null)}>Отмена</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);