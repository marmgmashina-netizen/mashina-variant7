import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QGridLayout, QComboBox, QGroupBox
)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt


class AgricultureCostCalculator(QWidget):
    def __init__(self):  # Исправлено: __init__ вместо init
        super().__init__()
        self.PLANNED_COST = 1200

        self.waste_percentages = {
            'овощи открытого грунта': 10.0,
            'картофель': 7.0,
            'овощи закрытого грунта': 5.0
        }

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Калькулятор себестоимости')
        self.setGeometry(100, 100, 500, 400)

        layout = QVBoxLayout()

        # Поля ввода
        grid_layout = QGridLayout()

        grid_layout.addWidget(QLabel("Тип культуры:"), 0, 0)
        self.crop_combo = QComboBox()
        self.crop_combo.addItems(['овощи открытого грунта', 'картофель', 'овощи закрытого грунта'])
        self.crop_combo.currentTextChanged.connect(self.update_waste)  # Добавлено подключение
        grid_layout.addWidget(self.crop_combo, 0, 1)

        grid_layout.addWidget(QLabel("Процент отходов (%):"), 1, 0)
        self.waste_label = QLabel("10.0")
        grid_layout.addWidget(self.waste_label, 1, 1)

        grid_layout.addWidget(QLabel("Площадь посева (га):"), 2, 0)
        self.area_input = QLineEdit()
        grid_layout.addWidget(self.area_input, 2, 1)

        grid_layout.addWidget(QLabel("Урожайность (ц/га):"), 3, 0)
        self.yield_input = QLineEdit()
        grid_layout.addWidget(self.yield_input, 3, 1)

        grid_layout.addWidget(QLabel("Затраты всего (тыс. руб.):"), 4, 0)
        self.cost_input = QLineEdit()
        grid_layout.addWidget(self.cost_input, 4, 1)

        layout.addLayout(grid_layout)

        # Кнопки
        buttons_layout = QVBoxLayout()

        self.calculate_btn = QPushButton("Рассчитать себестоимость 1 ц")
        self.calculate_btn.clicked.connect(self.calculate_cost)
        buttons_layout.addWidget(self.calculate_btn)

        self.chart_btn = QPushButton("Показать график сравнения")
        self.chart_btn.clicked.connect(self.show_cost_structure)
        buttons_layout.addWidget(self.chart_btn)

        layout.addLayout(buttons_layout)

        # Результаты
        results_group = QGroupBox("Результат")
        results_layout = QGridLayout()

        results_layout.addWidget(QLabel("Себестоимость 1 ц (тыс. руб.):"), 0, 0)
        self.cost_result = QLineEdit()
        self.cost_result.setReadOnly(True)
        results_layout.addWidget(self.cost_result, 0, 1)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        self.clear_btn = QPushButton("Очистить")
        self.clear_btn.clicked.connect(self.clear_all)
        layout.addWidget(self.clear_btn)

        self.setLayout(layout)

        # Инициализация процента отходов
        self.update_waste()  # Вызов после создания интерфейса

    def update_waste(self):
        """Обновление процента отходов при изменении культуры"""
        crop = self.crop_combo.currentText()
        waste = self.waste_percentages.get(crop, 0)
        self.waste_label.setText(f"{waste:.1f}")

    def calculate_cost(self):
        """Расчет производственной себестоимости 1 ц"""
        try:
            # Проверка на пустые поля
            if not all([self.area_input.text(), self.yield_input.text(), self.cost_input.text()]):
                return

            area = float(self.area_input.text().replace(',', '.'))
            yield_per_ha = float(self.yield_input.text().replace(',', '.'))
            total_cost = float(self.cost_input.text().replace(',', '.'))

            # Получаем процент отходов
            crop = self.crop_combo.currentText()
            waste_percent = self.waste_percentages.get(crop, 0)

            # Рассчитываем полезный урожай
            useful_yield = yield_per_ha * area * (1 - waste_percent / 100)

            if useful_yield <= 0:
                return

            # Рассчитываем себестоимость
            production_cost = total_cost / useful_yield
            production_cost = round(production_cost, 2)

            self.cost_result.setText(f"{production_cost:.2f}")

            # Сохраняем для графика
            self.calculated_cost = production_cost

        except ValueError:
            pass  # Игнорируем ошибки преобразования
        except Exception as e:
            print(f"Ошибка: {e}")

    def show_cost_structure(self):
        """Показ графика сравнения"""
        if not hasattr(self, 'calculated_cost'):
            return

        # Создаем график
        fig, ax = plt.subplots(figsize=(7, 5))

        costs = [self.calculated_cost, self.PLANNED_COST]
        labels = ['Фактическая', 'Плановая']

        bars = ax.bar(labels, costs, color=['blue', 'red'], alpha=0.7)
        ax.set_ylabel('Себестоимость (тыс. руб.)')
        ax.set_title('Сравнение себестоимостей')

        for bar, cost in zip(bars, costs):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{cost:.2f}',
                    ha='center', va='bottom')

        plt.show()

    def clear_all(self):
        """Очистка всех полей"""
        self.area_input.clear()
        self.yield_input.clear()
        self.cost_input.clear()
        self.cost_result.clear()
        if hasattr(self, 'calculated_cost'):
            delattr(self, 'calculated_cost')


def main():
    app = QApplication(sys.argv)
    window = AgricultureCostCalculator()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":  # Исправлено: __name__ вместо name
    main()