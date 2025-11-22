# main.py
import tkinter as tk
from tkinter import ttk
from illumination_calculator import IlluminationCalculator
from visualization import Visualization

class IlluminationApp:
    """
    Основной класс приложения, управляющий GUI и координирующий работу
    калькулятора освещенности и визуализации.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Расчет освещенности от точечного источника")
        # Словарь параметров (в мм!)
        self.params = {
            'W': tk.DoubleVar(value=1000),
            'H': tk.DoubleVar(value=1000),
            'Wres': tk.IntVar(value=400),
            'Hres': tk.IntVar(value=400),
            'xL': tk.DoubleVar(value=100),
            'yL': tk.DoubleVar(value=100),
            'zL': tk.DoubleVar(value=600),
            'I0': tk.DoubleVar(value=1000),
            'circle_x': tk.DoubleVar(value=0),
            'circle_y': tk.DoubleVar(value=0),
            'circle_r': tk.DoubleVar(value=300)
        }
        self.calculator = IlluminationCalculator()
        self.visualizer = Visualization()
        self.setup_ui()

    def setup_ui(self):
        """Создает элементы пользовательского интерфейса."""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        params_frame = ttk.LabelFrame(main_frame, text="Параметры расчета", padding="5")
        params_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)

        def add_param_row(label_text, var, from_, to_, is_int=False):
            row = params_frame.grid_size()[1]
            ttk.Label(params_frame, text=label_text).grid(row=row, column=0, sticky=tk.W, pady=2)

            slider = ttk.Scale(params_frame, from_=from_, to=to_, variable=var, orient='horizontal')
            slider.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(5, 0))

            entry = ttk.Entry(params_frame, textvariable=var, width=10)
            entry.grid(row=row, column=2, padx=(5, 0))

            def validate_entry(event=None):
                try:
                    val = float(var.get())
                    if is_int:
                        val = int(round(val))
                        var.set(val)
                    if val < from_:
                        var.set(from_)
                    elif val > to_:
                        var.set(to_)
                except (ValueError, tk.TclError):
                    var.set(from_)

            entry.bind("<Return>", validate_entry)
            entry.bind("<FocusOut>", validate_entry)

        add_param_row("Ширина области W [мм]:", self.params['W'], 100, 10000)
        add_param_row("Высота области H [мм]:", self.params['H'], 100, 10000)
        add_param_row("Разрешение X [пикс.]:", self.params['Wres'], 200, 800, is_int=True)
        add_param_row("Разрешение Y [пикс.]:", self.params['Hres'], 200, 800, is_int=True)
        add_param_row("X источника [мм]:", self.params['xL'], -10000, 10000)
        add_param_row("Y источника [мм]:", self.params['yL'], -10000, 10000)
        add_param_row("Z источника [мм]:", self.params['zL'], 100, 10000)
        add_param_row("Сила излучения I0 [Вт/ср]:", self.params['I0'], 0.01, 10000)

        # Поля для круга
        ttk.Label(params_frame, text="X центра круга [мм]:").grid(row=params_frame.grid_size()[1], column=0, sticky=tk.W, pady=2)
        ttk.Entry(params_frame, textvariable=self.params['circle_x']).grid(row=params_frame.grid_size()[1]-1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(params_frame, text="Y центра круга [мм]:").grid(row=params_frame.grid_size()[1], column=0, sticky=tk.W, pady=2)
        ttk.Entry(params_frame, textvariable=self.params['circle_y']).grid(row=params_frame.grid_size()[1]-1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(params_frame, text="Радиус круга [мм]:").grid(row=params_frame.grid_size()[1], column=0, sticky=tk.W, pady=2)
        radius_entry = ttk.Entry(params_frame, textvariable=self.params['circle_r'])
        radius_entry.grid(row=params_frame.grid_size()[1]-1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)

        def validate_radius(event=None):
            try:
                r = float(self.params['circle_r'].get())
                if r < 1:
                    self.params['circle_r'].set(1)
            except (ValueError, tk.TclError):
                self.params['circle_r'].set(1)
        radius_entry.bind("<Return>", validate_radius)
        radius_entry.bind("<FocusOut>", validate_radius)

        # Кнопка
        ttk.Button(params_frame, text="Рассчитать и визуализировать", command=self.calculate_and_visualize).grid(
            row=params_frame.grid_size()[1], column=0, columnspan=3, pady=10
        )

        # Фрейм визуализации
        viz_frame = ttk.Frame(main_frame)
        viz_frame.grid(row=0, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10)
        self.visualizer.setup_canvas(viz_frame)

        # Конфигурация растягивания
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        params_frame.columnconfigure(1, weight=1)

    def calculate_and_visualize(self):
        """Выполняет расчёт, визуализацию и вывод статистики."""
        try:
            params_values = {k: v.get() for k, v in self.params.items()}

            image_data, E, X, Y, circle_mask, params = self.calculator.calculate_illumination(**params_values)

            self.visualizer.visualize(image_data, E, X, Y, circle_mask, params)

            self.calculator.print_statistics(E, circle_mask, params, X, Y)

            self.visualizer.save_illumination_as_seen(image_data, X, Y, "illumination_final.png")

        except Exception as e:
            print(f"Ошибка: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    root = tk.Tk()
    app = IlluminationApp(root)
    root.mainloop()