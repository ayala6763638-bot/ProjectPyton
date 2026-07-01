# Smart Weather Wardrobe

עוזר לבוש חכם לפי מזג האוויר.

האפליקציה מציגה ממשק גרפי שבו המשתמש מכניס עיר ובוחר פעילות. לאחר מכן היא:

1. מושכת נתוני מזג אוויר עדכניים דרך Open-Meteo בעזרת `requests`.
2. שולחת את הנתונים לשרת TCP מקומי בעזרת `socket`.
3. השרת מפעיל מנוע המלצות ומחזיר תשובת JSON.
4. הממשק הגרפי מציג בגדים, אביזרים ואזהרות רלוונטיות.

## מבנה הקבצים

```text
smart_weather_wardrobe/
├── README.md
├── requirements.txt
├── run.py
└── src/
    ├── __init__.py
    ├── gui.py
    ├── main.py
    ├── recommender.py
    ├── socket_service.py
    └── weather_client.py
```

## מחלקות מרכזיות

- `WeatherClient` - אחראית על חיפוש עיר ושליפת מזג אוויר.
- `WeatherData` - מייצגת נתוני מזג אוויר.
- `OutfitRecommender` - יוצרת המלצת לבוש לפי טמפרטורה, גשם, שלג, רוח ולחות.
- `RecommendationSocketServer` - שרת Socket מקומי שמחזיר המלצות.
- `RecommendationSocketClient` - לקוח Socket שמבקש המלצה מהשרת.
- `WardrobeAssistantApp` - ממשק משתמש גרפי מבוסס Tkinter.

## התקנה והרצה

```bash
python3 -m pip install -r requirements.txt
python3 run.py
```

## דוגמאות לשימוש

- עיר: `Tel Aviv`, פעילות: `Daily`
- עיר: `Jerusalem`, פעילות: `Work`
- עיר: `London`, פעילות: `Event`
- עיר: `New York`, פעילות: `Sport`

## הערות

- אין צורך במפתח API.
- נדרש חיבור אינטרנט כדי לקבל מזג אוויר עדכני.
- אם אין תצוגה גרפית בסביבה שבה מריצים את הקוד, יש להריץ את הפרויקט במחשב עם Desktop GUI.
