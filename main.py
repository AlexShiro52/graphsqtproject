import sys
import numpy as np
import sympy as sp
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                             QWidget, QLineEdit, QPushButton, QLabel, QMessageBox)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

class CalculusApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Анализ функций: Построение графиков и Первообразные")
        self.setGeometry(100, 100, 900, 700)

        # Основной виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- Панель управления ---
        control_layout = QHBoxLayout()
        
        self.func_input = QLineEdit("x**2 - 4*x")
        self.func_input.setPlaceholderText("Введите функцию f(x), например: sin(x) или x**2")
        self.func_input.setToolTip("Используйте синтаксис Python: ** для степени, * для умножения.")
        
        self.calc_btn = QPushButton("Вычислить и построить")
        self.calc_btn.clicked.connect(self.plot_functions)

        control_layout.addWidget(QLabel("f(x) = "))
        control_layout.addWidget(self.func_input)
        control_layout.addWidget(self.calc_btn)
        
        main_layout.addLayout(control_layout)

        # --- Вывод результата (Формула первообразной) ---
        self.result_label = QLabel("F(x) = ...")
        self.result_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50; padding: 10px;")
        main_layout.addWidget(self.result_label)

        # --- Область графика (Matplotlib) ---
        self.figure, self.ax = plt.subplots(figsize=(8, 5))
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas)

        # Определяем символьную переменную 'x' для sympy
        self.x_sym = sp.Symbol('x')

        # Строим график по умолчанию при запуске
        self.plot_functions()

    def plot_functions(self):
        func_str = self.func_input.text()
        
        try:
            # 1. Парсим строку пользователя в математическое выражение
            f_expr = sp.sympify(func_str)
            
            # 2. Вычисляем первообразную (интеграл) аналитически
            F_expr = sp.integrate(f_expr, self.x_sym)
            
            # Обновляем текст на экране с полученной формулой
            self.result_label.setText(f"Первообразная F(x) = {F_expr} + C")

            # 3. Превращаем символьные выражения в быстрые функции NumPy для отрисовки
            f_num = sp.lambdify(self.x_sym, f_expr, "numpy")
            F_num = sp.lambdify(self.x_sym, F_expr, "numpy")

            # 4. Генерируем массив точек X для графика (от -10 до 10)
            x_vals = np.linspace(-10, 10, 400)
            
            # Вычисляем Y (защита от константных функций: если f(x)=5, np.ones_like делает массив пятерок)
            y_f = f_num(x_vals)
            if isinstance(y_f, (int, float)): 
                y_f = np.full_like(x_vals, y_f)
                
            y_F = F_num(x_vals)
            if isinstance(y_F, (int, float)):
                y_F = np.full_like(x_vals, y_F)

            # 5. Отрисовка графиков
            self.ax.clear()
            
            # График исходной функции f(x)
            self.ax.plot(x_vals, y_f, label=f"f(x) = {f_expr}", color="#e74c3c", linewidth=2)
            
            # График первообразной F(x)
            self.ax.plot(x_vals, y_F, label=f"F(x) = {F_expr}", color="#3498db", linewidth=2, linestyle="--")

            # Настройки осей и сетки
            self.ax.axhline(0, color='black', linewidth=1)
            self.ax.axvline(0, color='black', linewidth=1)
            self.ax.grid(True, linestyle=':', alpha=0.7)
            self.ax.legend(loc="upper left")
            self.ax.set_title("Сравнение функции и её первообразной")
            
            self.canvas.draw()

        except Exception as e:
            # Обработка ошибок (например, если введена бессмыслица)
            QMessageBox.critical(self, "Ошибка ввода", f"Не удалось распознать функцию.\nДетали: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CalculusApp()
    window.show()
    sys.exit(app.exec())
    
