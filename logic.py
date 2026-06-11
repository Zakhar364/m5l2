import sqlite3
from config import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

# Класс для работы с БД пользователей и создания карт
class DB_Map():
    def __init__(self, database):
        self.database = database
    
    def create_user_table(self):
        """Создает таблицу для хранения городов пользователей."""
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.commit()

    def add_city(self,user_id, city_name ):
        """Добавляет город в список пользователя."""
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_data[0]))
                conn.commit()
                return 1
            return 0
            
    def select_cities(self, user_id):
        """Возвращает список городов пользователя."""
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))
            return [row[0] for row in cursor.fetchall()]

    def get_coordinates(self, city_name):
        """Получает координаты города."""
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('SELECT lat, lng FROM cities WHERE city = ?', (city_name,))
            return cursor.fetchone()

    def create_graph(self, path, cities):
        """Создает карту отметками городов."""
        if not cities: return False
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute(f'SELECT city, lat, lng FROM cities WHERE city IN ({",".join(["?"]*len(cities))})', cities)
            points = cursor.fetchall()
            
        if not points: return False

        plt.figure(figsize=(10, 6))
        ax = plt.axes(projection=ccrs.PlateCarree())
        ax.stock_img()
        ax.coastlines()
        for city, lat, lng in points:
            plt.plot(float(lng), float(lat), 'ro', transform=ccrs.PlateCarree())
            plt.text(float(lng) + 1, float(lat) + 1, city, transform=ccrs.PlateCarree())

        plt.savefig(path)
        plt.close()
        return True

if __name__=="__main__":
    m = DB_Map(DATABASE)
    m.create_user_table()

