import joblib
from sklearn.linear_model import LinearRegression
import numpy as np

X = np.array([[1], [2], [3]])
y = np.array([2, 4, 6])
model = LinearRegression().fit(X, y)

joblib.dump(model, "model/model.pkl")
print("Model trained and saved to model/model.pkl")