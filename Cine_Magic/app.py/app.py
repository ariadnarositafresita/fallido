from flask import Flask, render_template, request, session, redirect, url_for
import json
from datetime import datetime
import qrcode
import io
import base64

app = Flask(__name__)
app.secret_key = 'Matthew_te_amo'

# Datos de películas con nombres e imágenes
movies_data = [
    {
        "id": 1,
        "title": "Tim Burton Collection",
        "genres": ["Fantasía", "Gótico"],
        "rating": "PG-13",
        "duration": "Varios",
        "description": "Una colección de las mejores películas del director Tim Burton.",
        "showtimes": ["14:00", "17:30", "21:00"],
        "price": 90.00,
        "image": "tim_burton.jpg"
    },
    {
        "id": 2,
        "title": "Juego de Gemelas",
        "genres": ["Comedia", "Familiar"],
        "rating": "PG",
        "duration": "2h 10m",
        "description": "Dos hermanas separadas al nacer se encuentran en un campamento de verano.",
        "showtimes": ["13:15", "16:45", "20:15"],
        "price": 75.00,
        "image": "juego_gemelas.jpg"
    },
    {
        "id": 3,
        "title": "Matilda",
        "genres": ["Familiar", "Fantasía"],
        "rating": "PG",
        "duration": "1h 38m",
        "description": "Una niña extraordinaria con poderes telequinéticos enfrenta a su cruel directora.",
        "showtimes": ["12:30", "15:45", "19:00"],
        "price": 75.00,
        "image": "matilda.jpg"
    },
    {
        "id": 4,
        "title": "El Niño con Pijama de Rayas",
        "genres": ["Drama", "Histórico"],
        "rating": "PG-13",
        "duration": "1h 34m",
        "description": "La amistad entre el hijo de un comandante nazi y un niño judío en un campo de concentración.",
        "showtimes": ["14:45", "18:15", "21:30"],
        "price": 75.00,
        "image": "nino_pijama_rayas.jpg"
    },
    {
        "id": 5,
        "title": "Scream Queens",
        "genres": ["Terror", "Comedia"],
        "rating": "R",
        "duration": "2h 15m",
        "description": "Una serie de asesinatos en una universidad donde las reinas del campus son el objetivo.",
        "showtimes": ["15:30", "19:00", "22:30"],
        "price": 75.00,
        "image": "scream_queens.jpg"
    },
    {
        "id": 6,
        "title": "Cruella",
        "genres": ["Comedia", "Drama"],
        "rating": "PG-13",
        "duration": "2h 14m",
        "description": "El origen de la villana Cruella de Vil en el Londres de los años 70.",
        "showtimes": ["13:00", "16:30", "20:00"],
        "price": 75.00,
        "image": "cruella.jpg"
    },
    {
        "id": 7,
        "title": "Mean Girls",
        "genres": ["Comedia"],
        "rating": "PG-13",
        "duration": "1h 37m",
        "description": "Una estudiante se enfrenta a las chicas más populares y crueles de su nueva escuela.",
        "showtimes": ["14:15", "17:45", "21:15"],
        "price": 75.00,
        "image": "mean_girls.jpg"
    },
    {
        "id": 8,
        "title": "La Razón de Estar Contigo",
        "genres": ["Drama", "Familiar"],
        "rating": "PG",
        "duration": "1h 40m",
        "description": "Un perro se reencarna varias veces para encontrar su propósito en la vida.",
        "showtimes": ["12:00", "15:15", "18:30"],
        "price": 75.00,
        "image": "razon_estar_contigo.jpg"
    },
    {
        "id": 9,
        "title": "Orgullo y Prejuicio",
        "genres": ["Romance", "Drama"],
        "rating": "PG",
        "duration": "2h 9m",
        "description": "La historia de Elizabeth Bennet y el señor Darcy en la Inglaterra del siglo XIX.",
        "showtimes": ["13:30", "17:00", "20:30"],
        "price": 75.00,
        "image": "orgullo_prejuicio.jpg"
    },
    {
        "id": 10,
        "title": "El Libro de la Vida",
        "genres": ["Animación", "Aventura"],
        "rating": "PG",
        "duration": "1h 35m",
        "description": "Un torero viaja a través de tres reinos fantásticos para demostrar su amor.",
        "showtimes": ["12:45", "16:00", "19:15"],
        "price": 75.00,
        "image": "libro_vida.jpg"
    },
    {
        "id": 11,
        "title": "The Spiderwick Chronicles",
        "genres": ["Familia", "Aventura"],
        "rating": "PG",
        "duration": "1h 36m",
        "description": "Arthur Spiderwick, un naturalista que descubrió un mundo oculto de criaturas mágicas en el bosque.",
        "showtimes": ["12:45", "16:00", "19:15"],
        "price": 75.00,
        "image": "The_Spiderwick_Chronicles.jpg"
    },
    {
        "id": 12,
        "title": "A todos los chicos de los que me enamore",
        "genres": ["Romance", "Comedia"],
        "rating": "PG",
        "duration": "1h 39m",
        "description": "Lara Jean escribe cartas secretas y reveladoras a sus cinco enamorados, pero nunca tuvo la intención de enviarlas.",
        "showtimes": ["12:45", "16:00", "19:15"],
        "price": 75.00,
        "image": "A_todos_chicos_me_enamore.jpg"
    },
]

# Datos de salas con precios 
theaters_data = {
    "1": {
        "name": "Sala Premier",
        "rows": 5,
        "seats_per_row": 6,
        "features": ["4K", "Dolby Atmos", "Butacas VIP"],
        "price_addition": 100.00,
        "description": "Experiencia premium con butacas reclinables y servicio exclusivo"
    },
    "2": {
        "name": "Sala Estelar",
        "rows": 4,
        "seats_per_row": 5,
        "features": ["4K", "Sonido Surround", "Asientos cómodos"],
        "price_addition": 30.00,
        "description": "Calidad superior con sonido envolvente"
    },
    "3": {
        "name": "Sala Clásica",
        "rows": 4,
        "seats_per_row": 4,
        "features": ["2K", "Sonido Estéreo", "Precio económico"],
        "price_addition": 0.00,
        "description": "Experiencia clásica a precio accesible"
    }
}

# DATOS DE DULCERÍA 
dulceria_data = {
    "combos": [
        {
            "id": 1,
            "name": "Combo m&m's",
            "description": "Palomitas Jumbo + Refresco Jumbo + Nachos Clasicos Chicos + Chocolates M&M'S",
            "price": 249.00,
            "image": "https://encrypted-tbn1.gstatic.com/images?q=tbn:ANd9GcR7-YCKH4XBXrX-mORF79ThbuAm88gguKJyPPt0l5_V_QbktGDp"
        },
        {
            "id": 2,
            "name": "Combo Maxicombo",
            "description": "Palomitas Jumbos + 2 Refrescos Jumbo + Nachos Clasicos Chicos + Hot Dog Jumbo",
            "price": 355.00,
            "image": "https://encrypted-tbn2.gstatic.com/images?q=tbn:ANd9GcTxtgYoT4vpcH8-71dp7mq20y6HcNWWycSKS2X0f2ZaA6fJayDz"
        },
        {
            "id": 3,
            "name": "Combo Junior",
            "description": "Palomitas Junior + 2 Refrescos Medianos + SKWINKLES",
            "price": 212.00,
            "image": "https://blob.tusbuenasnoticias.com/images/2025/03/17/combo-junior-f117181e-focus-0-0-825-683.webp"
        },
        {
            "id": 4,
            "name": "Combo Clasico",
            "description": "Palomitas Jumbo + Refresco Jumbo + Hot Dog Jumbo",
            "price": 294.00,
            "image": "https://sanfernandocolima.mx/wp-content/uploads/sites/100/2021/06/cine05.jpg"
        },
        {
            "id": 5,
            "name": "Combo Cuates",
            "description": "Palomitas Jumbo + 2 Refrescos Jumbo",
            "price": 229.00,
            "image": "https://palomaynacho.com/wp-content/uploads/2025/10/Cinepolis-Combo-Lunes-1080x1080.jpg"
        },
        {
            "id": 6,
            "name": "Combo ICEE",
            "description": "Palomitas Jumbo + 2 ICEE Grandes + SKWINKLES",
            "price": 303.00,
            "image": "https://encrypted-tbn2.gstatic.com/images?q=tbn:ANd9GcRqGtFJIENswe9Mv7r2LUj33sARsMsPeStXrGRJwIjNMk3_n1U_"
        },
        {
            "id": 7,
            "name": "Combo Nachos en Pareja",
            "description": "Palomitas Jumbo + 2 Refrescos Jumbo + Nachos Clasicos Chicos",
            "price": 282.00,
            "image": "https://static.promodescuentos.com/threads/raw/Y2zwx/849354_1/re/1024x1024/qt/60/849354_1.jpg"
        },
        {
            "id": 8,
            "name": "Maxicombo m&m's",
            "description": "2 Palomitas Jumbo + 2 Refrescos Jumbo + Chocolates M&M'S MEGA",
            "price": 375.00,
            "image": "https://blob.tusbuenasnoticias.com/images/2025/06/18/venta-nocturna-de-cinepolis-promociones-en-combos-2025-3a914f0e-focus-0-0-418-336.webp"
        },
        {
            "id": 9,
            "name": "Maxicombo Micha Mix",
            "description": "Palomitas Jumbo + 2 Refrescos Jumbo + Nachos Clasicos Chicos + Hot Dog Jumbo + Micha Napolitano",
            "price": 434.00,
            "image": "https://blob.tusbuenasnoticias.com/images/2024/08/16/maxicombo-micha-mix-cinepolis-cuanto-cuesta-focus-0-0-825-730.webp"
        },
        {
            "id": 10,
            "name": "Maxicombo Familiar",
            "description": "2 Palomitas Jumbo + 3 Refrescos Jumbo + Chocolates M&M'S MEGA",
            "price": 429.00,
            "image": "https://foods-static-content.cinepolis.com/redesign/MX/menus/tradicional/MC_familiar_jumbo_promotional.png"
        },
    ],
    "snacks": [
        {
            "id": 11,
            "name": "Hot Dog Chico",
            "description": "Un Hot Dog delicioso",
            "price": 60.00,
            "image": "https://tb-static.uber.com/prod/image-proc/processed_images/c4b7bdbdeaea983b6e2f34f511db2c26/5954bcb006b10dbfd0bc160f6370faf3.jpeg"
        },
        {
            "id": 12,
            "name": "Hot Dog Grande",
            "description": "Un Hot Dog delicioso y aun mas grande",
            "price": 70.00,
            "image": "https://img0.didiglobal.com/static/soda_public/img_faf2a34a243a26b3da81d87424a775e9.png"
        },
        {
            "id": 13,
            "name": "Papas Fritas",
            "description": "Ya sean naturales o adobadas, para ti son las indicadas",
            "price": 60.00,
            "image": "https://media.licdn.com/dms/image/v2/D4E05AQFPf-Y3zj-38w/feedshare-thumbnail_720_1280/B4EZTMvNixHcBI-/0/1738601717574?e=2147483647&v=beta&t=VoQWbkDViJtP0dOKTYEnGgPdaNx7cRpi5r6IgrtILOQ"
        },
        {
            "id": 14,
            "name": "Nachos Clasicos Chicos",
            "description": "Nachos clásicos deliciosos",
            "price": 60.00,
            "image": "https://images.rappi.com.mx/products/1716584718668_1716584468747_1716584467568.jpeg"
        },
        {
            "id": 15,
            "name": "Nachos Clasicos Grandes",
            "description": "Nachos clásicos y mas grandes deliciosos",
            "price": 75.00,
            "image": "https://tb-static.uber.com/prod/image-proc/processed_images/55acb0aeb9b40a5ce86a9c836592dc51/5954bcb006b10dbfd0bc160f6370faf3.jpeg"
        },
        {
            "id": 16,
            "name": "Nachos Mix Chicos",
            "description": "Nachos Mix y mixtos, ÑOM!!",
            "price": 70.00,
            "image": "https://tb-static.uber.com/prod/image-proc/processed_images/9f65cfd4a2cd054caee905e4a97389ff/c67fc65e9b4e16a553eb7574fba090f1.jpeg"
        },
        {
            "id": 17,
            "name": "Micha Moeidisko",
            "description": "Un delicioso helado para ti",
            "price": 79.00,
            "image": "https://i5.walmartimages.com.mx/gr/images/product-images/img_large/00750630641348L.jpg?odnHeight=612&odnWidth=612&odnBg=FFFFFF&format=avif"
        },
        {
            "id": 18,
            "name": "Magnum",
            "description": "Cualquier paleta de tu sabor favorito a tu disposicion",
            "price": 53.00,
            "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQWyiO25K3NwRovaMZSvqdsMLn-4yd9Pb2F-cBcGaDLE_rMG00L"
        },
        {
            "id": 19,
            "name": "Cornetto",
            "description": "Delicioso Cono de Helado",
            "price": 42.00,
            "image": "https://i5.walmartimages.com.mx/gr/images/product-images/img_large/00750630641641L3.jpg?odnHeight=612&odnWidth=612&odnBg=FFFFFF"
        },
        {
            "id": 20,
            "name": "Mordisko Oreo",
            "description": "Un mordisko sabroso junto con el sabor de tus galletas favoritas",
            "price": 46.00,
            "image": "https://www.movil.farmaciasguadalajara.com/wcsstore/FGCAS/wcs/products/1364782_S_1280_F.jpg"
        },
        {
            "id": 21,
            "name": "Skitles",
            "description": "Quieres algo chicloso? Esto es para ti!!",
            "price": 41.00,
            "image": "https://images.sabroson.com.mx/insecure/fit/300/300/ce/0/plain/https://sabroson-assests.s3.us-west-2.amazonaws.com/af268c/prods/LbfymHusZOlAtlMytsDutYcMKrDgZLisGVaeYaKh.webp@webp"
        },
        {
            "id": 22,
            "name": "M&m's",
            "description": "Mhmm!! Deliciosos M&M'S",
            "price": 33.00,
            "image": "https://www.movil.farmaciasguadalajara.com/wcsstore/FGCAS/wcs/products/1432605_S_1280_F.jpg"
        },
        {
            "id": 23,
            "name": "ICEE",
            "description": "Algo fresco y delicioso",
            "price": 99.00,
            "image": "https://encrypted-tbn1.gstatic.com/images?q=tbn:ANd9GcRWh0w8W0O3bN1L6d2uugzLeSdo6Zfv_3cDjAyNFipp3zT54pzX"
        }
    ]
}

# Función para calcular precio final
def calculate_final_price(movie_price, theater_id):
    theater = theaters_data.get(str(theater_id))
    if theater:
        return movie_price + theater['price_addition']
    return movie_price

# Función para generar letras de filas
def generate_row_labels(rows):
    return [chr(65 + i) for i in range(rows)]

# Función para generar QR - NOMBRE CORREGIDO
def generar_qr_base64(codigo, total, fecha):
    """Genera un código QR en base64 a partir de los datos de la compra"""
    try:
        # Crear contenido del QR
        contenido_qr = f"""CINEMAGIC DULCERÍA
Código: {codigo}
Total: ${total:.2f} MXN
Fecha: {fecha}
Gracias por tu compra!"""
        
        # Generar QR
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(contenido_qr)
        qr.make(fit=True)
        
        # Crear imagen
        img = qr.make_image(fill_color="#A60235", back_color="white")
        
        # Convertir a base64
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        qr_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        print(f"✅ QR generado exitosamente. Tamaño base64: {len(qr_base64)} caracteres")
        return qr_base64
        
    except Exception as e:
        print(f"❌ Error en generar_qr_base64: {e}")
        return None

# Inicializar reservas en sesión
def init_session():
    if 'reservations' not in session:
        session['reservations'] = {}
    if 'occupied_seats' not in session:
        session['occupied_seats'] = {}
    if 'carrito_dulceria' not in session:  # NUEVO - para dulcería
        session['carrito_dulceria'] = []
    if 'compras_dulceria' not in session:  # NUEVO - para dulcería
        session['compras_dulceria'] = {}

# RUTAS EXISTENTES 
@app.route('/')
def index():
    init_session()
    return render_template('index.html', movies=movies_data, theaters=theaters_data, calculate_final_price=calculate_final_price)

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    init_session()
    movie = next((m for m in movies_data if m['id'] == movie_id), None)
    if not movie:
        return "Película no encontrada", 404
    
    # Calcular precios para cada sala
    theater_prices = {}
    for theater_id, theater in theaters_data.items():
        theater_prices[theater_id] = calculate_final_price(movie['price'], theater_id)
    
    return render_template('movie_detail.html', 
                         movie=movie, 
                         theaters=theaters_data,
                         theater_prices=theater_prices,
                         calculate_final_price=calculate_final_price)

@app.route('/booking/<int:movie_id>/<int:theater_id>/<showtime>')
def booking(movie_id, theater_id, showtime):
    init_session()
    movie = next((m for m in movies_data if m['id'] == movie_id), None)
    theater = theaters_data.get(str(theater_id))
    
    if not movie or not theater:
        return "Datos no válidos", 404
    
    show_key = f"{movie_id}_{theater_id}_{showtime}"
    occupied = session['occupied_seats'].get(show_key, [])
    
    # Calcular precio final
    final_price = calculate_final_price(movie['price'], theater_id)
    
    # Generar las letras de las filas
    row_labels = generate_row_labels(theater['rows'])
    
    return render_template('booking.html', 
                         movie=movie, 
                         theater=theater, 
                         showtime=showtime,
                         occupied_seats=occupied,
                         theater_id=theater_id,
                         row_labels=row_labels,
                         final_price=final_price)

@app.route('/reserve_seats', methods=['POST'])
def reserve_seats():
    init_session()
    movie_id = request.form.get('movie_id')
    theater_id = request.form.get('theater_id')
    showtime = request.form.get('showtime')
    selected_seats = request.form.getlist('selected_seats')
    
    print(f"Reserva recibida: Película {movie_id}, Sala {theater_id}, Horario {showtime}")
    print(f"Asientos seleccionados: {selected_seats}")
    
    if not selected_seats:
        return "Debes seleccionar al menos un asiento", 400
    
    movie = next((m for m in movies_data if m['id'] == int(movie_id)), None)
    theater = theaters_data.get(theater_id)
    
    if not movie or not theater:
        return "Película o sala no encontrada", 404
    
    # Calcular precio final
    final_price = calculate_final_price(movie['price'], theater_id)
    total = len(selected_seats) * final_price
    
    # Crear reserva temporal
    reservation_id = f"RES{datetime.now().strftime('%Y%m%d%H%M%S')}"
    reservation = {
        'id': reservation_id,
        'movie_id': movie_id,
        'theater_id': theater_id,
        'showtime': showtime,
        'seats': selected_seats,
        'movie_title': movie['title'],
        'theater_name': theater['name'],
        'base_price': movie['price'],
        'theater_addition': theater['price_addition'],
        'final_price': final_price,
        'total': total,
        'status': 'pending'
    }
    
    session['temp_reservation'] = reservation
    session.modified = True
    
    return redirect(url_for('payment', reservation_id=reservation_id))

@app.route('/payment/<reservation_id>')
def payment(reservation_id):
    init_session()
    reservation = session.get('temp_reservation')
    
    if not reservation or reservation['id'] != reservation_id:
        return "Reserva no encontrada", 404
    
    return render_template('payment.html', reservation=reservation)

@app.route('/process_payment', methods=['POST'])
def process_payment():
    init_session()
    reservation = session.get('temp_reservation')
    
    if not reservation:
        return "Reserva no encontrada", 404
    
    # Simular procesamiento de pago
    card_number = request.form.get('card_number')
    card_holder = request.form.get('card_holder')
    expiry_date = request.form.get('expiry_date')
    cvv = request.form.get('cvv')
    
    # Validaciones básicas
    if not all([card_number, card_holder, expiry_date, cvv]):
        return "Todos los campos son requeridos", 400
    
    # Confirmar reserva
    show_key = f"{reservation['movie_id']}_{reservation['theater_id']}_{reservation['showtime']}"
    
    if show_key not in session['occupied_seats']:
        session['occupied_seats'][show_key] = []
    
    session['occupied_seats'][show_key].extend(reservation['seats'])
    
    # Guardar reserva confirmada
    if reservation['id'] not in session['reservations']:
        session['reservations'][reservation['id']] = reservation
    
    reservation['status'] = 'confirmed'
    reservation['payment_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Limpiar reserva temporal
    session.pop('temp_reservation', None)
    session.modified = True
    
    return redirect(url_for('confirmation', reservation_id=reservation['id']))

@app.route('/confirmation/<reservation_id>')
def confirmation(reservation_id):
    init_session()
    reservation = session['reservations'].get(reservation_id)
    
    if not reservation:
        return "Reserva no encontrada", 404
    
    return render_template('confirmation.html', reservation=reservation)

@app.route('/my_tickets')
def my_tickets():
    init_session()
    reservations = session.get('reservations', {})
    return render_template('my_tickets.html', reservations=reservations.values())

@app.route('/genres')
def genres():
    init_session()
    genres = {}
    for movie in movies_data:
        for genre in movie['genres']:
            if genre not in genres:
                genres[genre] = []
            genres[genre].append(movie)
    
    return render_template('genres.html', genres=genres, theaters=theaters_data, calculate_final_price=calculate_final_price)

@app.route('/ratings')
def ratings():
    init_session()
    ratings = {}
    for movie in movies_data:
        rating = movie['rating']
        if rating not in ratings:
            ratings[rating] = []
        ratings[rating].append(movie)
    
    return render_template('ratings.html', ratings=ratings, theaters=theaters_data, calculate_final_price=calculate_final_price)

# RUTAS NUEVAS PARA DULCERÍA 
@app.route('/dulceria')
def dulceria():
    init_session()
    return render_template('dulceria.html', 
                         combos=dulceria_data['combos'],
                         snacks=dulceria_data['snacks'])

@app.route('/agregar_carrito_dulceria', methods=['POST'])
def agregar_carrito_dulceria():
    init_session()
    item_id = int(request.form.get('item_id'))
    quantity = int(request.form.get('quantity', 1))
    
    # Buscar el item en combos o snacks
    item = None
    for combo in dulceria_data['combos']:
        if combo['id'] == item_id:
            item = combo
            break
    
    if not item:
        for snack in dulceria_data['snacks']:
            if snack['id'] == item_id:
                item = snack
                break
    
    if not item:
        return "Item no encontrado", 404
    
    # Verificar si ya está en el carrito
    carrito = session.get('carrito_dulceria', [])
    for carrito_item in carrito:
        if carrito_item['id'] == item_id:
            carrito_item['quantity'] += quantity
            carrito_item['subtotal'] = carrito_item['price'] * carrito_item['quantity']
            session.modified = True
            return redirect(url_for('carrito_dulceria'))
    
    # Agregar nuevo item al carrito
    carrito_item = {
        'id': item['id'],
        'name': item['name'],
        'description': item['description'],
        'price': item['price'],
        'quantity': quantity,
        'subtotal': item['price'] * quantity,
        'image': item['image']
    }
    
    session['carrito_dulceria'].append(carrito_item)
    session.modified = True
    
    return redirect(url_for('carrito_dulceria'))

@app.route('/carrito_dulceria')
def carrito_dulceria():
    init_session()
    carrito = session.get('carrito_dulceria', [])
    total = sum(item['subtotal'] for item in carrito)
    
    return render_template('carrito_dulceria.html', carrito=carrito, total=total)

@app.route('/eliminar_item_dulceria/<int:item_id>')
def eliminar_item_dulceria(item_id):
    init_session()
    session['carrito_dulceria'] = [item for item in session['carrito_dulceria'] if item['id'] != item_id]
    session.modified = True
    
    return redirect(url_for('carrito_dulceria'))

@app.route('/actualizar_cantidad_dulceria', methods=['POST'])
def actualizar_cantidad_dulceria():
    init_session()
    item_id = int(request.form.get('item_id'))
    quantity = int(request.form.get('quantity'))
    
    if quantity <= 0:
        return redirect(url_for('eliminar_item_dulceria', item_id=item_id))
    
    for item in session['carrito_dulceria']:
        if item['id'] == item_id:
            item['quantity'] = quantity
            item['subtotal'] = item['price'] * quantity
            break
    
    session.modified = True
    return redirect(url_for('carrito_dulceria'))

@app.route('/pago_dulceria')
def pago_dulceria():
    init_session()
    carrito = session.get('carrito_dulceria', [])
    if not carrito:
        return redirect(url_for('dulceria'))
    
    total = sum(item['subtotal'] for item in carrito)
    
    return render_template('pago_dulceria.html', carrito=carrito, total=total)

@app.route('/procesar_pago_dulceria', methods=['POST'])
def procesar_pago_dulceria():
    init_session()
    carrito = session.get('carrito_dulceria', [])
    
    if not carrito:
        print("❌ Carrito vacío al procesar pago")
        return redirect(url_for('carrito_dulceria'))
    
    # Simular procesamiento de pago
    card_number = request.form.get('card_number')
    card_holder = request.form.get('card_holder')
    expiry_date = request.form.get('expiry_date')
    cvv = request.form.get('cvv')
    
    if not all([card_number, card_holder, expiry_date, cvv]):
        return "Todos los campos son requeridos", 400
    
    # Generar código único
    codigo = f"DUL{datetime.now().strftime('%Y%m%d%H%M%S')}"
    print(f"✅ Código generado: {codigo}")
    
    # Guardar compra - Asegurarse de que los items tienen el formato correcto
    items_formateados = []
    for item in carrito:
        items_formateados.append({
            'id': item.get('id'),
            'name': item.get('name'),
            'description': item.get('description'),
            'price': float(item.get('price', 0)),
            'quantity': int(item.get('quantity', 1)),
            'subtotal': float(item.get('subtotal', 0))
        })
    
    total_compra = sum(item['subtotal'] for item in items_formateados)
    fecha_compra = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # GENERAR QR - LLAMADA CORRECTA A LA FUNCIÓN
    qr_base64 = generar_qr_base64(codigo, total_compra, fecha_compra)
    
    compra = {
        'codigo': codigo,
        'items': items_formateados,
        'total': total_compra,
        'fecha': fecha_compra,
        'status': 'confirmado',
        'qr_base64': qr_base64  # VARIABLE CORRECTA
    }
    
    print(f"✅ Compra creada. Tiene QR: {qr_base64 is not None}")
    
    # Inicializar diccionario de compras si no existe
    if 'compras_dulceria' not in session:
        session['compras_dulceria'] = {}
    
    session['compras_dulceria'][codigo] = compra
    session['carrito_dulceria'] = []  # Vaciar carrito
    session.modified = True
    
    print(f"✅ Compra guardada en sesión. Código: {codigo}")
    
    # Redirigir a confirmación con el código
    return redirect(url_for('confirmacion_dulceria', codigo=codigo))

@app.route('/confirmacion_dulceria/<codigo>')
def confirmacion_dulceria(codigo):
    init_session()
    print(f"🔍 Buscando compra con código: {codigo}")
    
    # Verificar que existe el diccionario de compras
    if 'compras_dulceria' not in session:
        print("❌ No hay diccionario 'compras_dulceria' en la sesión")
        return redirect(url_for('dulceria'))
    
    compras = session.get('compras_dulceria', {})
    print(f"🔍 Compras en sesión: {list(compras.keys())}")
    
    compra = compras.get(codigo)
    
    if not compra:
        print(f"❌ Compra no encontrada para código: {codigo}")
        # Intentar mostrar cualquier compra disponible
        if compras:
            ultimo_codigo = list(compras.keys())[-1]
            compra = compras[ultimo_codigo]
            print(f"⚠️ Mostrando última compra disponible: {ultimo_codigo}")
        else:
            return redirect(url_for('dulceria'))
    
    # VERIFICAR SI TIENE QR
    tiene_qr = 'qr_base64' in compra and compra['qr_base64'] is not None
    print(f"✅ Enviando compra a template. Tiene QR: {tiene_qr}")
    
    return render_template('confirmacion_dulceria.html', compra=compra)

@app.route('/mis_compras_dulceria')
def mis_compras_dulceria():
    init_session()
    compras = session.get('compras_dulceria', {})
    
    print(f"=== DEBUG: Compras en sesión ===")
    print(f"Número de compras: {len(compras)}")
    
    # Convertir a lista y asegurar que cada compra tenga el formato correcto
    compras_lista = []
    
    for codigo, compra in compras.items():
        print(f"\nProcesando compra: {codigo}")
        print(f"  Tipo de compra: {type(compra)}")
        
        # Asegurar que la compra es un diccionario
        if not isinstance(compra, dict):
            print(f"  ⚠️ Compra no es diccionario, creando uno nuevo")
            compra = {'codigo': codigo, 'items': [], 'total': 0, 'status': 'error'}
        
        if 'items' in compra:
            items_value = compra['items']
            print(f"  Valor de 'items': {items_value}")
            print(f"  Tipo de 'items': {type(items_value)}")
            
            if callable(items_value):
                print(f"  ⚠️ 'items' es una función, corrigiendo...")
                compra['items'] = []
                
            elif not isinstance(items_value, list):
                print(f"  ⚠️ 'items' no es lista, intentando convertir...")
                try:
                    # Intentar convertir a lista si es posible
                    compra['items'] = list(items_value)
                except:
                    print(f"  ❌ No se pudo convertir 'items' a lista")
                    compra['items'] = []
        else:
            print(f"  ⚠️ Compra no tiene campo 'items', agregando lista vacía")
            compra['items'] = []
        
        #  otros campos importantes
        if 'codigo' not in compra:
            compra['codigo'] = codigo
        if 'total' not in compra:
            compra['total'] = 0
        if 'status' not in compra:
            compra['status'] = 'confirmado'
        if 'fecha' not in compra:
            compra['fecha'] = 'Fecha desconocida'
        
        compras_lista.append(compra)
        print(f"  ✅ Compra procesada: {codigo}")
    
    print(f"\n=== Fin DEBUG ===")
    
    return render_template('mis_compras_dulceria.html', compras=compras_lista)

# Ruta temporal para limpiar compras mal formadas (opcional)
@app.route('/limpiar_compras_dulceria')
def limpiar_compras_dulceria():
    """Ruta temporal para limpiar compras mal formadas"""
    session['compras_dulceria'] = {}
    session.modified = True
    print("✅ Compras de dulcería limpiadas")
    return redirect(url_for('mis_compras_dulceria'))

if __name__ == '__main__':
    app.run(debug=True)