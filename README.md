# Smart Weather Wardrobe

פרויקט הגשה בפייתון: עוזר לבוש חכם לפי מזג האוויר.

האפליקציה מקבלת שם עיר וסוג פעילות, מושכת מזג אוויר עדכני מ-Open-Meteo בעזרת
`requests`, שולחת את הנתונים לשרת מקומי בעזרת `socket`, ומציגה המלצת לבוש
בממשק גרפי שנבנה עם `tkinter`.

## למה נבחר הרעיון הזה?

מתוך הרעיונות בהנחיות נבחרה תוכנה חכמה שמתאימה פעולה/המלצה לפי תנאים חיצוניים.
זה רעיון מקצועי יחסית כי הוא משלב:

- API אמיתי של מזג אוויר.
- תקשורת Client/Server מקומית.
- ממשק משתמש גרפי.
- מנוע המלצות המחולק למחלקות ברורות.

## דרישות שמולאו

- יותר ממחלקה אחת: `WeatherClient`, `OutfitRecommender`, `RecommendationSocketServer`,
  `RecommendationSocketClient`, `WardrobeAssistantApp` ועוד.
- הקוד מחולק ליותר משני קבצים.
- שימוש ב-`requests`.
- שימוש ב-`socket`.
- שימוש ב-`tkinter`.
- קובץ zip של קוד המקור נוצר בשם `smart_weather_wardrobe.zip`.

## הרצה

```bash
cd smart_weather_wardrobe
python3 -m pip install -r requirements.txt
python3 run.py
```

יש להזין עיר באנגלית, למשל `Tel Aviv`, `Jerusalem`, `London` או `New York`.
