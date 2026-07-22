import sqlite3
import pandas as pd

def seed_database():
    conn = sqlite3.connect('airports.db')
    cursor = conn.cursor()

    # Create table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS airports (
        code TEXT PRIMARY KEY,
        name TEXT,
        city TEXT,
        country TEXT,
        latitude REAL,
        longitude REAL
    )
    ''')

    # Sample data
    data = [
        ('JFK', 'John F. Kennedy International Airport', 'New York', 'US', 40.6413, -73.7781),
        ('LAX', 'Los Angeles International Airport', 'Los Angeles', 'US', 33.9416, -118.4085),
        ('SFO', 'San Francisco International Airport', 'San Francisco', 'US', 37.6213, -122.3790),
        ('LHR', 'London Heathrow Airport', 'London', 'UK', 51.4700, -0.4543),
        ('CDG', 'Charles de Gaulle Airport', 'Paris', 'France', 49.0097, 2.5479),
        ('HND', 'Haneda Airport', 'Tokyo', 'Japan', 35.5494, 139.7798),
        ('NRT', 'Narita International Airport', 'Tokyo', 'Japan', 35.7767, 140.3929),
        ('FRA', 'Frankfurt Airport', 'Frankfurt', 'Germany', 50.0379, 8.5622),
        ('MUC', 'Munich Airport', 'Munich', 'Germany', 48.3537, 11.7861),
        ('DXB', 'Dubai International Airport', 'Dubai', 'UAE', 25.2528, 55.3644),
        ('SIN', 'Singapore Changi Airport', 'Singapore', 'Singapore', 1.3644, 103.9915),
        ('HKG', 'Hong Kong International Airport', 'Hong Kong', 'China', 22.3080, 113.9185),
        ('SYD', 'Sydney Airport', 'Sydney', 'Australia', -33.9461, 151.1772),
        ('YYZ', 'Toronto Pearson International Airport', 'Toronto', 'Canada', 43.6777, -79.6248),
        ('ORD', 'O\'Hare International Airport', 'Chicago', 'US', 41.9742, -87.9073),
        ('ATL', 'Hartsfield-Jackson Atlanta International Airport', 'Atlanta', 'US', 33.6407, -84.4277),
        ('PEK', 'Beijing Capital International Airport', 'Beijing', 'China', 40.0799, 116.6031),
        ('AMS', 'Amsterdam Airport Schiphol', 'Amsterdam', 'Netherlands', 52.3105, 4.7683),
        ('DEL', 'Indira Gandhi International Airport', 'Delhi', 'India', 28.5562, 77.1000),
        ('BOM', 'Chhatrapati Shivaji Maharaj International Airport', 'Mumbai', 'India', 19.0896, 72.8656),
        ('BER', 'Berlin Brandenburg Airport', 'Berlin', 'Germany', 52.3667, 13.5033),
        ('KIX', 'Kansai International Airport', 'Osaka', 'Japan', 34.4347, 135.2328),
        ('MAD', 'Adolfo Suárez Madrid–Barajas Airport', 'Madrid', 'Spain', 40.4719, -3.5626),
        ('FCO', 'Leonardo da Vinci–Fiumicino Airport', 'Rome', 'Italy', 41.8003, 12.2389),
        ('IST', 'Istanbul Airport', 'Istanbul', 'Turkey', 41.2753, 28.7519)
    ]

    cursor.executemany('''
    INSERT OR REPLACE INTO airports (code, name, city, country, latitude, longitude)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', data)

    conn.commit()
    conn.close()
    print("Database seeded successfully with 25 airports.")

if __name__ == "__main__":
    seed_database()
