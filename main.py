import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

data = {
    'weight': [150, 170, 140, 30, 40, 35],
    'color_score': [8, 7, 8, 3, 2, 3],
    'fruit_name': ['Apple', 'Apple', 'Apple', 'Berry', 'Berry', 'Berry']
}

df = pd.DataFrame(data)

# Фильтрация (твоя логика верна)
apples = df[df['fruit_name'] == 'Apple']
berries = df[df['fruit_name'] == 'Berry'] # (Поправил опечатку berrys -> berries)
"""
# Отрисовка
# c='red' — стандартный способ задать цвет
# label='...' — подпись для легенды
plt.scatter(apples['weight'], apples['color_score'], c='red', label='Apple')
plt.scatter(berries['weight'], berries['color_score'], c='blue', label='Berry')

plt.xlabel('Вес (г)')
plt.ylabel('Цвет (баллы)')
plt.legend() # Показывает табличку с подписями
plt.grid(True)
plt.show()
"""
x = df[['weight', 'color_score']]
y = df['fruit_name']

X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)

model = KNeighborsClassifier(n_neighbors=1)

model.fit(X_train, y_train)

newTrain = [[100, 6]]
prediction = model.predict(newTrain)
#print(accuracy_score(y_test, prediction))
print(prediction)